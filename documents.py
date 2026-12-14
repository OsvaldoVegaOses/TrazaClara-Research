"""Versioned documentary captures and human-confirmed passages."""
import re
from pathlib import Path
from unicodedata import normalize as unicode_normalize
from hashlib import sha256
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree

from evidence import options
from bibliography import Bibliography
from document_repository import DocumentRepository, MAX_FILE_BYTES, extract, file_format
from research import Problem, required


REPOSITORY = "https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/"
LEVELS = {"abstract", "full_text"}
TEXT_ORIGINS = {"publication", "researcher_summary", "unclassified"}


class DirectRepository(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def normalize(text):
    return " ".join(text.split())

def identity_words(text):
    return re.findall(r"\w+", unicode_normalize("NFKC", text or "").casefold())


def match_publication(source, work, identifier):
    known = source.get("bibliography", {})
    if known.get("doi"):
        if known["doi"].casefold() != (work.get("doi") or "").casefold():
            raise Problem("El DOI del documento y el DOI de la ficha difieren.", 409)
        return "doi"
    if not known:
        if identifier in re.findall(r"\bPMC[1-9][0-9]{0,11}\b", source["text"].upper()):
            return "registered_pmcid"
        raise Problem("Identifique el PMCID en el registro de la fuente antes de recuperar su texto.", 409)
    title = identity_words(known.get("title"))
    if not title or title != identity_words(work.get("title")):
        raise Problem("El título de la publicación no coincide con la ficha sin DOI.", 409)
    listed = {words[-1] for author in known.get("authors", []) if (words := identity_words(author))}
    received = {words[-1] for author in work.get("authors", []) if (words := identity_words(author))}
    if listed and received:
        if listed & received:
            return "title_author"
        raise Problem("La autoría del documento y la ficha sin DOI no coincide.", 409)
    if known.get("year") and known["year"] in work.get("years", []):
        return "title_year"
    raise Problem("La ficha sin DOI requiere corroboración de autoría o año.", 409)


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
    authors = [normalize("".join(name.itertext()))
               for name in meta.findall("./{*}contrib-group/{*}contrib[@contrib-type='author']/{*}name/{*}surname")]
    years = [int(node.text) for node in meta.findall("./{*}pub-date/{*}year")
             if node.text and re.fullmatch(r"[0-9]{4}", node.text.strip())]
    return dict(text=text, url=url, doi=ids.get("doi"), license=license_url,
                title=normalize("".join(title.itertext())) if title is not None else None,
                authors=authors, years=years,
                publication_version=ids.get("pmcid-ver"), original_sha256=sha256(payload).hexdigest())


class Documents:
    def __init__(self, research, fetch=fetch_open_work, *, data_dir=None, shared_inbox=False):
        self.r = research
        self.fetch = fetch
        self.repository = DocumentRepository(data_dir if data_dir is not None else Path(research.path).parent / "data")
        self.shared_inbox = shared_inbox

    def source(self, db, project, value):
        source = self.r.references(db, project, [value])[0]
        if source["kind"] != "source" or source["simulation"]:
            raise Problem("Seleccione una fuente no simulada de este proyecto.")
        return source

    def capture(self, db, project, actor, source, data):
        r = self.r
        digest = sha256(data["text"].encode()).hexdigest()
        manual_fields = ("locator", "rights", "text_origin", "text_author") if data["origin"] == "human_import" else ()
        previous = next((item for item in r.latest(db, "documents", project)
                         if (item["source"], item["level"], item["sha256"], item["origin"]) ==
                         (source, data["level"], digest, data["origin"])
                         and all(item.get(field) == data.get(field) for field in manual_fields)), None)
        if previous:
            return dict(previous, duplicate=True) if manual_fields else previous
        return self.record_capture(db, project, actor, source, data, digest)

    def record_capture(self, db, project, actor, source, data, digest):
        r = self.r
        item = r.put(db, "documents", project, actor, dict(data, source=source, sha256=digest, state="captured"))
        r.audit(db, project, actor, "document.captured", document=item["id"], source=source,
                origin=data["origin"], level=data["level"])
        return item

    def manual(self, db, project, actor, data):
        r = self.r
        r.access(db, project, actor, "contribute")
        level = options([data.get("level")], LEVELS)[0]
        text_origin = options([data.get("text_origin", "unclassified")], TEXT_ORIGINS)[0]
        content = dict(
            origin="human_import", level=level, text=required(data.get("text")),
            locator=required(data.get("locator")), rights=required(data.get("rights")), text_origin=text_origin,
            **({"text_author": actor} if text_origin == "researcher_summary" else {}))
        source = data.get("source")
        if "source_title" in data:
            if source is not None:
                raise Problem("Seleccione una fuente existente o indique el título de una nueva.")
            source = r.object(db, project, actor, dict(kind="source", text=data["source_title"]))
        return self.capture(db, project, actor, self.source(db, project, source), content)

    def inbox(self, db, project, actor):
        self.r.access(db, project, actor, "contribute")
        return self.repository.inbox(project, self.shared_inbox)

    def import_inbox(self, project, actor, data):
        with self.r.transaction(write=False) as db:
            self.r.access(db, project, actor, "contribute")
        name = data.get("filename")
        content = self.repository.read_inbox(project, self.shared_inbox, name)
        return self.import_file(project, actor, name, content, data, "inbox")

    def import_file(self, project, actor, name, raw, data, received_via="upload"):
        r = self.r
        with r.transaction(write=False) as db:
            r.access(db, project, actor, "contribute")
        format_name = file_format(name)
        if not raw:
            raise Problem("El archivo está vacío.")
        if len(raw) > MAX_FILE_BYTES:
            raise Problem("El archivo supera el límite de 25 MiB.", 413)
        digest = sha256(raw).hexdigest()
        level = options([data.get("level", "full_text")], LEVELS)[0]
        text_origin = options([data.get("text_origin", "unclassified")], TEXT_ORIGINS)[0]
        rights = required(data.get("rights"))
        locator = required(data.get("locator") or name)
        extractor, metadata, locations = extract(format_name, raw)
        source_ref = data.get("source")
        bibliography = Bibliography(r)
        requested = dict(level=level, rights=rights, locator=locator, format=format_name, text_origin=text_origin)
        if text_origin == "researcher_summary":
            requested["text_author"] = actor
        if source_ref is None:
            title = required(data.get("title") or str(metadata.get("title") or "").strip()[:500] or Path(name).stem)
            local_metadata = bibliography.local_metadata(title, data, metadata)
        with r.transaction() as db:
            r.access(db, project, actor, "contribute")
            source = self.source(db, project, source_ref) if source_ref is not None else None
            captures = [item for item in r.latest(db, "documents", project)
                        if item["origin"] == "local_file" and item["original_sha256"] == digest]
            reusable_source = None
            for item in captures:
                pointer = item["source"]
                if source is not None:
                    if (pointer["id"], pointer["version"]) != (source["id"], source["version"]):
                        continue
                else:
                    citation = r.get(db, "objects", project, pointer["id"], pointer["version"])
                    if (citation.get("bibliography") != local_metadata or citation["provenance"] != "external_pending"
                            or r.has_simulation(db, project, [citation])):
                        continue
                    reusable_source = pointer
                comparable = dict(item, text_origin=item.get("text_origin", "unclassified"))
                if all(comparable.get(field) == value for field, value in requested.items()):
                    self.original(item)
                    self.repository.locations(item["extracted_sha256"])
                    return dict(item, duplicate=True)
            if source is None:
                source = self.source(db, project, reusable_source or bibliography.local_source(db, project, actor, local_metadata))
            citation = r.get(db, "objects", project, source["id"], source["version"])
            title = citation.get("bibliography", {}).get("title") or citation["text"]
            original, extracted = self.repository.preserve(raw, locations)
            text = self.extracted_text(locations)
            return self.record_capture(db, project, actor, source, dict(
                title=title, origin="local_file", filename=name, size=len(raw), received_via=received_via,
                extractor=extractor, original_sha256=original, extracted_sha256=extracted,
                location_count=len(locations), extraction_status="extracted" if text else "unavailable",
                **requested,
            ), sha256(text.encode("utf-8")).hexdigest())

    @staticmethod
    def extracted_text(locations):
        return "\n\n".join(item["text"] for item in locations if item["text"])

    def read(self, db, project, ident, version=None):
        capture = self.r.get(db, "documents", project, ident, version)
        if capture["origin"] != "local_file":
            return capture
        locations = self.repository.locations(capture["extracted_sha256"])
        return dict(capture, text=self.extracted_text(locations), locations=locations)

    def original(self, capture):
        if capture["origin"] != "local_file":
            raise Problem("Este documento carece de un original en el repositorio local.", 404)
        return self.repository.read("originales", capture["original_sha256"], MAX_FILE_BYTES)

    def retrieve(self, project, actor, data):
        r = self.r
        identifier = required(data.get("identifier")).upper()
        if not re.fullmatch(r"PMC[1-9][0-9]{0,11}", identifier) or data.get("public_identifier") is not True:
            raise Problem("Confirme el envío de un identificador público PMCID.")
        with r.transaction(write=False) as db:
            r.access(db, project, actor, "search")
            source = self.source(db, project, data.get("source"))
            record = r.get(db, "objects", project, source["id"], source["version"])
        try:
            work = self.fetch(identifier)
        except HTTPError as exc:
            raise Problem(f"El repositorio no entregó el documento (HTTP {exc.code}).", 502) from None
        except (OSError, ValueError, ElementTree.ParseError):
            raise Problem("El repositorio no entregó un texto abierto utilizable.", 502) from None
        origin = "pubmed_central" if self.fetch is fetch_open_work else "simulation"
        if origin == "pubmed_central" or record.get("bibliography", {}).get("doi"):
            identity = match_publication(record, work, identifier)
        else:
            identity = "simulated_fixture"
        with r.transaction() as db:
            r.access(db, project, actor, "search")
            return self.capture(db, project, actor, source,
                                dict(work, origin=origin, level="full_text", locator=identifier,
                                     identity=identity, text_origin="publication"))

    def passage(self, db, project, actor, data):
        r = self.r
        r.access(db, project, actor, "contribute")
        version = data.get("version")
        if type(version) is not int or version < 1 or data.get("consulted") is not True:
            raise Problem("Confirme la consulta del documento y especifique su versión.")
        document = self.read(db, project, required(data.get("document")), version)
        if document["origin"] == "simulation":
            raise Problem("Un documento simulado no acredita una consulta.")
        excerpt = required(data.get("excerpt"))
        if document["origin"] == "local_file":
            section = next((part for part in document["locations"] if part["id"] == data.get("location")), None)
            if section is None:
                raise Problem("Seleccione una página o un localizador de esta versión.")
            text, locator = section["text"], section["label"]
        else:
            section = None
            text, locator = document["text"], required(data.get("locator"))
        if normalize(excerpt) not in normalize(text):
            raise Problem("El pasaje no se encuentra en la versión del documento.")
        subjects = r.references(db, project, data.get("subjects", []))
        if any(ref["kind"] != "question" for ref in subjects):
            raise Problem("Vincule únicamente preguntas de investigación.")
        paraphrase = required(data["paraphrase"]) if data.get("paraphrase") else None
        source = self.source(db, project, document["source"])
        source_record = r.get(db, "objects", project, source["id"], source["version"])
        text_origin = document.get("text_origin", "publication" if document["origin"] == "pubmed_central" else "unclassified")
        fragment = r.object(db, project, actor, dict(
            kind="fragment", text=excerpt, refs=[source, *subjects],
            classification=dict(level="analytical_interpretation" if text_origin == "researcher_summary" else "research_record",
                                natures=["documentary"])),
            documentary=dict(document=document["id"], version=document["version"], level=document["level"],
                             locator=locator, paraphrase=paraphrase, consulted_by=actor, literal_match=True,
                             origin=document["origin"], text_origin=text_origin, text_author=document.get("text_author"),
                             source_verified=source["provenance"] == "external_verified" and bool(source_record.get("verification")),
                             **({"location": section["id"]} if section else {})))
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
