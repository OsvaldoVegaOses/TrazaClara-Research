"""Versioned documentary captures and human-confirmed passages."""
import re
from hashlib import sha256
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree

from evidence import options
from research import Problem, required


REPOSITORY = "https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/"
LEVELS = {"abstract", "full_text"}


class DirectRepository(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def normalize(text):
    return " ".join(text.split())


def fetch_open_work(identifier):
    query = urlencode(dict(verb="GetRecord", identifier=f"oai:pubmedcentral.nih.gov:{identifier.removeprefix('PMC')}",
                           metadataPrefix="pmc"))
    url = f"{REPOSITORY}?{query}"
    request = Request(url, headers={"Accept": "application/xml", "User-Agent": "TrazaClaraResearch/1.0"})
    with build_opener(DirectRepository()).open(request, timeout=12) as response:
        payload = response.read(2_000_001)
    if len(payload) > 2_000_000 or b"<!entity" in payload.lower():
        raise ValueError("Formato o tamaño de publicación inválido.")
    root = ElementTree.fromstring(payload)
    work = root.find("./{*}GetRecord/{*}record/{*}metadata/{*}article")
    if work is None:
        raise ValueError("El repositorio no entregó una publicación reutilizable.")
    meta = work.find("./{*}front/{*}article-meta")
    body = work.find("./{*}body")
    if meta is None or body is None:
        raise ValueError("La publicación carece de cuerpo o ficha editorial.")
    license_url = next((value for license_node in meta.findall(".//{*}license") for node in license_node.iter()
                        for value in [*node.attrib.values(), (node.text or "").strip()]
                        if re.fullmatch(r"https?://creativecommons\.org/(?:licenses|publicdomain)/[\w./-]+/?", value)), None)
    if not license_url:
        raise ValueError("La licencia abierta no está identificada.")
    ids = {node.get("pub-id-type"): normalize("".join(node.itertext())) for node in meta.findall("{*}article-id")}
    if ids.get("pmc", "").removeprefix("PMC") != identifier.removeprefix("PMC") and ids.get("pmcid") != identifier:
        raise ValueError("La publicación recibida no corresponde al identificador solicitado.")
    text = "\n\n".join(normalize("".join(element.itertext())) for element in body)
    if not text.strip() or len(text) > 200_000:
        raise ValueError("El cuerpo está vacío o supera el límite del documento.")
    title = meta.find("./{*}title-group/{*}article-title")
    return dict(text=text, url=url, doi=ids.get("doi"), license=license_url,
                title=normalize("".join(title.itertext())) if title is not None else None,
                publication_version=ids.get("pmcid-ver"), original_sha256=sha256(payload).hexdigest())


class Documents:
    def __init__(self, research, fetch=fetch_open_work):
        self.r = research
        self.fetch = fetch

    def source(self, db, project, value):
        source = self.r.references(db, project, [value])[0]
        if source["kind"] != "source" or source["simulation"]:
            raise Problem("Seleccione una fuente no simulada de este proyecto.")
        return source

    def capture(self, db, project, actor, source, data):
        r = self.r
        digest = sha256(data["text"].encode()).hexdigest()
        previous = next((item for item in r.latest(db, "documents", project)
                         if (item["source"], item["level"], item["sha256"], item["origin"]) ==
                         (source, data["level"], digest, data["origin"])), None)
        if previous:
            return previous
        item = r.put(db, "documents", project, actor, dict(data, source=source, sha256=digest, state="captured"))
        r.audit(db, project, actor, "document.captured", document=item["id"], source=source,
                origin=data["origin"], level=data["level"])
        return item

    def manual(self, db, project, actor, data):
        r = self.r
        r.access(db, project, actor, "contribute")
        level = options([data.get("level")], LEVELS)[0]
        source = self.source(db, project, data.get("source"))
        return self.capture(db, project, actor, source, dict(
            origin="human_import", level=level, text=required(data.get("text")),
            locator=required(data.get("locator")), rights=required(data.get("rights"))))

    def retrieve(self, project, actor, data):
        r = self.r
        identifier = required(data.get("identifier")).upper()
        if not re.fullmatch(r"PMC[1-9][0-9]{0,11}", identifier) or data.get("public_identifier") is not True:
            raise Problem("Confirme el envío de un identificador público PMCID.")
        with r.transaction(write=False) as db:
            r.access(db, project, actor, "search")
            source = self.source(db, project, data.get("source"))
            known = r.get(db, "objects", project, source["id"], source["version"]).get("bibliography", {})
        try:
            work = self.fetch(identifier)
        except HTTPError as exc:
            raise Problem(f"El repositorio no entregó el documento (HTTP {exc.code}).", 502) from None
        except (OSError, ValueError, ElementTree.ParseError):
            raise Problem("El repositorio no entregó un texto abierto utilizable.", 502) from None
        if known.get("doi") and known["doi"].casefold() != (work.get("doi") or "").casefold():
            raise Problem("El DOI del documento y el DOI de la ficha difieren.", 409)
        origin = "pubmed_central" if self.fetch is fetch_open_work else "simulation"
        with r.transaction() as db:
            r.access(db, project, actor, "search")
            return self.capture(db, project, actor, source,
                                dict(work, origin=origin, level="full_text", locator=identifier))

    def passage(self, db, project, actor, data):
        r = self.r
        r.access(db, project, actor, "contribute")
        version = data.get("version")
        if type(version) is not int or version < 1 or data.get("consulted") is not True:
            raise Problem("Confirme la consulta del documento y especifique su versión.")
        document = r.get(db, "documents", project, required(data.get("document")), version)
        if document["origin"] == "simulation":
            raise Problem("Un documento simulado no acredita una consulta.")
        excerpt = required(data.get("excerpt"))
        if normalize(excerpt) not in normalize(document["text"]):
            raise Problem("El pasaje no se encuentra en la versión del documento.")
        subjects = r.references(db, project, data.get("subjects", []))
        if any(ref["kind"] != "question" for ref in subjects):
            raise Problem("Vincule únicamente preguntas de investigación.")
        locator = required(data.get("locator"))
        paraphrase = required(data["paraphrase"]) if data.get("paraphrase") else None
        fragment = r.object(db, project, actor, dict(
            kind="fragment", text=excerpt, refs=[document["source"], *subjects],
            classification=dict(level="research_record", natures=["documentary"])),
            documentary=dict(document=document["id"], version=document["version"], level=document["level"],
                             locator=locator, paraphrase=paraphrase, consulted_by=actor))
        r.audit(db, project, actor, "document.passage_consulted", document=document["id"], fragment=fragment["id"],
                level=document["level"])
        return fragment

    def interpretation(self, db, project, actor, data):
        r = self.r
        r.access(db, project, actor, "contribute")
        ref = r.references(db, project, [data.get("passage")])[0]
        passage = r.get(db, "objects", project, ref["id"], ref["version"])
        if not passage.get("documentary"):
            raise Problem("Seleccione un pasaje documental consultado.")
        return r.object(db, project, actor, dict(
            kind="memo", text=required(data.get("text")), refs=[ref],
            classification=dict(level="analytical_interpretation", natures=["documentary"])))
