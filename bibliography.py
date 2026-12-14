import json
import re
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from research import Problem, required

CATALOGS = {
    "crossref": "https://api.crossref.org/works",
    "openalex": "https://api.openalex.org/works",
}


def crossref_record(item):
    return dict(external_id=item.get("DOI"), doi=item.get("DOI"), title=(item.get("title") or [""])[0],
                authors=[" ".join(filter(None, (a.get("given"), a.get("family")))) for a in item.get("author", [])],
                year=(item.get("published", {}).get("date-parts") or [[None]])[0][0], url=item.get("URL"),
                access_level="metadata", abstract_available=bool(item.get("abstract")))


def openalex_record(item):
    doi = item.get("doi")
    return dict(external_id=item.get("id"), doi=doi.removeprefix("https://doi.org/") if doi else None,
                title=item.get("display_name"), authors=[a["author"].get("display_name") for a in item.get("authorships", [])],
                year=item.get("publication_year"), url=doi or item.get("id"),
                access_level="metadata", abstract_available=bool(item.get("abstract_inverted_index")))


def fetch_catalog(provider, query):
    if provider == "crossref":
        parameters = {"query.bibliographic": query, "rows": 5}
    else:
        parameters = {"search": query, "per_page": 5,
                      "select": "id,doi,display_name,publication_year,authorships,abstract_inverted_index"}
    url = CATALOGS[provider] + "?" + urlencode(parameters)
    with urlopen(Request(url, headers={"Accept": "application/json", "User-Agent": "TrazaClaraResearch/1.0"}),
                 timeout=12) as response:
        payload = response.read(2_000_001)
        if len(payload) > 2_000_000:
            raise ValueError("La respuesta excede el límite permitido.")
        data = json.loads(payload)
    if provider == "crossref":
        return [crossref_record(item) for item in data["message"]["items"]]
    return [openalex_record(item) for item in data["results"]]


class Bibliography:
    def __init__(self, research, fetch=fetch_catalog):
        self.r = research
        self.fetch = fetch
        self.mode = "real" if fetch is fetch_catalog else "simulation"

    @staticmethod
    def local_metadata(title, data, embedded):
        entered = required(data["authors"]) if data.get("authors") else ""
        authors = [author.strip() for author in entered.splitlines() if author.strip()]
        if not authors and embedded.get("author"):
            authors = [str(embedded["author"]).strip()[:500]]
        year = data.get("year")
        if year and (not isinstance(year, str) or not re.fullmatch(r"[0-9]{4}", year) or year == "0000"):
            raise Problem("Indique el año bibliográfico con cuatro dígitos.")
        doi = data.get("doi")
        if doi:
            doi = required(doi).casefold().removeprefix("https://doi.org/").removeprefix("doi:").strip()
            if not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
                raise Problem("El DOI indicado no tiene un formato válido.")
        return dict(title=title, authors=authors, year=int(year) if year else None,
                    doi=doi or None, catalog="local", mode="local", access_level="metadata")

    def local_source(self, db, project, actor, metadata):
        """Register an unverified citation from local, human-selected material."""
        return self.r.object(db, project, actor, dict(
            kind="source", text=metadata["title"],
            limitations=["Ficha local. Verificación bibliográfica y uso epistemológico pendientes."],
            classification=dict(natures=["bibliographic"]),
            bibliography=metadata),
            catalog_metadata=True)

    def search(self, project, actor, data):
        r = self.r
        provider, query = required(data.get("provider")), required(data.get("query"))
        if provider not in CATALOGS or len(query) > 300 or data.get("public_query") is not True:
            raise Problem("Seleccione un catálogo y confirme una consulta pública de hasta 300 caracteres.")
        with r.transaction() as db:
            r.access(db, project, actor, "search")
            charter = r.latest(db, "charters", project)
            if charter and provider not in charter[-1]["policy"]["catalogs"]:
                raise Problem("La constitución vigente no permite consultar este catálogo.", 403)
            cycle = None
            if data.get("cycle"):
                cycle = r.get(db, "cycles", project, required(data["cycle"]))
                if (cycle["state"] != "awaiting_review" or cycle["selected"]["kind"] != "bibliography"
                        or not charter or cycle["snapshot"]["charter"] != charter[-1]["version"]):
                    raise Problem("El ciclo no tiene una búsqueda vigente seleccionada.", 409)
            attempt = r.put(db, "bibliography", project, actor, dict(
                state="running", query=query, provider=provider, endpoint=CATALOGS[provider],
                cycle=cycle["id"] if cycle else None, results=[], registrations=[], mode=self.mode,
                expires=(datetime.now(timezone.utc) + timedelta(minutes=2)).isoformat()))
            if cycle:
                cycle = r.put(db, "cycles", project, actor, dict(cycle, state="searching", search=attempt["id"]),
                              cycle["id"], cycle["version"] + 1)
        error = None
        try:
            items = self.fetch(provider, query)
        except HTTPError as exc:
            items, error = [], f"http_{exc.code}"
        except (URLError, TimeoutError, ValueError, TypeError, KeyError, IndexError):
            items, error = [], "catalog_unavailable_or_invalid"
        with r.transaction() as db:
            r.access(db, project, actor, "search")
            current = r.get(db, "bibliography", project, attempt["id"])
            if current["state"] != "running":
                return current
            result = r.put(db, "bibliography", project, actor, dict(
                attempt, state="failed" if error else "completed", error=error, results=items),
                attempt["id"], attempt["version"] + 1)
            r.audit(db, project, actor, "bibliography.search_recorded", search=result["id"],
                    provider=provider, mode=self.mode, count=len(items), error=error)
            if cycle:
                latest = r.get(db, "cycles", project, cycle["id"])
                if latest["state"] == "searching" and latest.get("search") == result["id"]:
                    r.put(db, "cycles", project, actor, dict(
                        latest, state="awaiting_sources" if items else "abstained", search=result["id"],
                        reason="Resultados de catálogo pendientes de selección." if items else
                        "La consulta no produjo insumos utilizables."), latest["id"], latest["version"] + 1)
            return result

    def register(self, db, project, actor, data):
        r = self.r
        r.access(db, project, actor, "contribute")
        search = r.get(db, "bibliography", project, required(data.get("search")))
        index = data.get("index")
        if search["state"] != "completed" or type(index) is not int or not 0 <= index < len(search["results"]):
            raise Problem("Seleccione un resultado de una búsqueda completada.")
        item = search["results"][index]
        registrations = search.get("registrations", [])
        registered = next((entry for entry in registrations if entry["index"] == index), None)
        if registered:
            source = registered["source"]
            return r.get(db, "objects", project, source["id"], source["version"])
        doi = (item.get("doi") or "").casefold()
        mode = search.get("mode")
        sources = [row for row in r.latest(db, "objects", project)
                   if row.get("bibliography") and row["bibliography"].get("mode") == mode]
        source = None
        for previous in sources:
            metadata = previous["bibliography"]
            if (doi and doi == (metadata.get("doi") or "").casefold()) or (
                metadata["catalog"] == search["provider"] and metadata["external_id"]
                and metadata["external_id"] == item.get("external_id")
            ):
                source = previous
                break
        if source is None:
            title = required(item.get("title"))
            source = r.object(db, project, actor, dict(
                kind="source", text=f"{title}\n{item.get('url') or ''}",
                limitations=["Ficha de catálogo. La lectura de pasajes sigue pendiente."],
                classification=dict(natures=["bibliographic"]),
                bibliography=dict(item, search=search["id"], search_version=search["version"],
                                  catalog=search["provider"], mode=mode)), catalog_metadata=True)
        registrations = [*registrations, dict(index=index, source=dict(id=source["id"], version=source["version"]))]
        r.put(db, "bibliography", project, actor, dict(search, registrations=registrations),
              search["id"], search["version"] + 1)
        r.audit(db, project, actor, "bibliography.source_registered", search=search["id"], source=source["id"])
        return source
