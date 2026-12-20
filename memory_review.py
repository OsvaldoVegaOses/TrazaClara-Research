"""Human readings of the archived OP01 example, separate from operation reviews."""
import json
import re
from difflib import SequenceMatcher
from unicodedata import normalize
from datetime import date, datetime
from hashlib import sha256
from pathlib import Path

from research import Problem, now, required

DOCS = Path(__file__).resolve().parent / "docs"
OUTPUT = "TCE-CAL-001-OP01.json"
REQUEST = "experiments/LRC-001-A/condicion-a.json"
OUTPUT_HASH = "99d78383c627098f1ae0614b259c0bf406d26e021a3c3e24d36e09cc9e756f6a"
REQUEST_HASH = "ce018c7071c5bff1e06414fc2dc4fcaee2eead98f57f9dca3529fdb0c3b14638"
RUN = "8956a158ced84898bb208dd91acba83b"
SENT = datetime.fromisoformat("2026-12-05T13:32:46.344941+00:00")
SENTENCE = ("Una transferencia previsible podría reducir la incertidumbre material "
            "y facilitar compromisos a más largo plazo.")
PATHWAYS = ("material", "psychosocial")
FUNCTIONS = ("conceptual", "empirical", "counterevidence", "dependency", "gap")
REASONS = ("new_evidence", "rereading", "discussion")


def verified_json(filename, digest):
    try:
        content = (DOCS / filename).read_bytes()
    except OSError as exc:
        raise Problem(f"No se pudo consultar el archivo de OP01 {filename}.", 503) from exc
    if sha256(content).hexdigest() != digest:
        raise Problem(f"La huella de {filename} difiere de la archivada para OP01.", 409)
    return json.loads(content)


def archive():
    output = verified_json(OUTPUT, OUTPUT_HASH)
    envelope = verified_json(REQUEST, REQUEST_HASH)
    request = json.loads(envelope["input"])
    hypothesis = output["proposed_objects"][2]
    excerpt = hypothesis["text"][0:112]
    if hypothesis["kind"] != "hypothesis" or excerpt != SENTENCE:
        raise Problem("El intervalo de OP01 ya no identifica la oración prevista.", 409)
    anchor = dict(run_id=RUN, file=OUTPUT, sha256=OUTPUT_HASH, pointer="/proposed_objects/2/text",
                  start=0, end=112, text=excerpt, sent_at=SENT.isoformat(), request_sha256=REQUEST_HASH)
    return dict(anchor=anchor, hypothesis=hypothesis, request=request, instructions=envelope['instructions'])


def pointer(row):
    return dict(id=row["id"], version=row["version"])


def normalized(text):
    return " ".join(normalize("NFC", text).casefold().split())


def overlap(text, records):
    """Locate literal matches. Spans refer to the original Unicode strings."""
    needle = normalized(text)
    passages = [row for row in records if row.get("doi")]
    for row in passages:
        if needle and needle in normalized(row["text"]):
            return dict(kind="contained", matches=[dict(sent=pointer(row), start=0, end=len(text))])
    tokens = list(re.finditer(r"\w+", text))
    words = [normalized(token.group()) for token in tokens]
    matches = []
    for row in passages:
        sent = re.findall(r"\w+", row["text"])
        matcher = SequenceMatcher(None, words, [normalized(word) for word in sent], autojunk=False)
        # Avoid flagging ordinary connectors as additional context.
        for i, _, size in matcher.get_matching_blocks():
            if size >= 3 or (size >= 2 and sum(map(len, words[i:i + size])) >= 16):
                matches.append(dict(sent=pointer(row), start=tokens[i].start(), end=tokens[i + size - 1].end()))
    if matches:
        return dict(kind="partial", matches=matches)


def candidate(r, db, project, item, records):
    """The selector and save validation share this decision for each exact version."""
    ref = pointer(item)
    info = item.get("documentary")
    status = r.documentary_status(db, project, item) if info else {}
    author = status.get("text_origin")
    kind = item["kind"]
    publication = (kind == "fragment" and author == "publication" and bool(info.get("consulted_by"))
                   and bool(status["source"]))
    if publication:
        doc = r.get(db, "documents", project, info["document"], info["version"])
        publication = doc.get("origin") != "simulation"
    own = author == "researcher_summary" or (kind in ("memo", "reflection") and item["provenance"] == "internal")
    match = overlap(item["text"], records)
    origins = []
    if ref not in [pointer(row) for row in records]:
        if match and match["kind"] == "contained":
            origins.append("rereading")
        else:
            if datetime.fromisoformat(item["date"]) < SENT:
                origins.append("prior")
            if own:
                origins.append("interpretation")
            if kind == "source" or publication:
                origins.append("later")
            if publication:
                source = r.get(db, "objects", project, doc["source"]["id"], doc["source"]["version"])
                doi = doc.get("doi") or source.get("bibliography", {}).get("doi")
                if doi and any(doi.casefold() == row.get("doi", "").casefold() for row in records):
                    origins.append("same_publication")
    empirical = bool(publication and not r.has_simulation(db, project, [item]))
    return dict(**ref, origins=origins, text_origin=author or ("internal" if own else kind),
                locator=info.get("locator") if info else None, overlap=match, publication=empirical)


def prepare_pair(r, db, project, actor, data):
    r.access(db, project, actor, "govern")
    context = packet(r, db, project, actor, choices=False)
    if context["reviews"] or context.get("pair"):
        raise Problem("La práctica se configura antes de la primera lectura.", 409)
    readers = data.get("readers")
    if not isinstance(readers, list) or len(readers) != 2 or readers[0] == readers[1]:
        raise Problem("Seleccione dos personas diferentes.")
    for reader in readers:
        if reader not in context["eligible"]:
            raise Problem("Seleccione dos personas con permiso de revisión.")
    # This marker contains no review content. Object versions are append-only.
    cutoff = db.execute("SELECT coalesce(max(seq),0) FROM objects WHERE project=?", (project,)).fetchone()[0]
    return r.audit(db, project, actor, "memory.paired", run_id=RUN, readers=readers, cutoff=cutoff)


def packet(r, db, project, actor, *, choices=True):
    reviews = [row for row in r.rows(db, "memory_reviews", project) if row["anchor"]["run_id"] == RUN]
    pair = next((row for row in r.rows(db, "activity", project)
                 if row["kind"] == "memory.paired" and row["run_id"] == RUN), None)
    pending = pair and not set(pair["readers"]).issubset(row["actor"] for row in reviews)
    if pending:
        reviews = [row for row in reviews if row["actor"] == actor]
    result = dict(archive(), actor=actor, reviews=reviews)
    if pair:
        result["pair"] = dict(id=pair["id"], pending=pending, participant=actor in pair["readers"],
                              cutoff=pair["cutoff"])
    elif not reviews and r.access(db, project, actor) == "owner":
        result["eligible"] = [row[0] for row in db.execute(
            "SELECT actor FROM members WHERE project=? AND role IN ('owner','reviewer') ORDER BY actor", (project,))]
    if choices:
        records = result["request"]["records"]
        objects = db.execute("SELECT body FROM objects WHERE project=? AND seq<=? ORDER BY seq",
                             (project, pair["cutoff"] if pending else 2**63 - 1))
        result["candidates"] = [candidate(r, db, project, json.loads(body), records) for body, in objects]
    return result


def checked_ref(ref):
    if (not isinstance(ref, dict) or type(ref.get("version")) is not int
            or not 0 < ref["version"] < 2**63):
        raise Problem("Seleccione un antecedente con su versión.")
    return dict(id=required(ref.get("id")), version=ref["version"])


def project_citation(r, db, project, option, entry):
    result = dict(ref=r.references(db, project, [pointer(option)])[0], text_origin=option["text_origin"],
                  publication=option["publication"], locator=option["locator"], overlap=option["overlap"])
    if option["overlap"] and option["overlap"]["kind"] == "partial":
        if not entry.get("added_context"):
            raise Problem("Indique qué agrega el contexto que no se incluyó en el envío.")
        result["added_context"] = required(entry["added_context"])
    return result


def reference(r, db, project, records, entry, identified):
    origin, ref = entry.get("origin"), entry.get("ref")
    if origin == "missing" and entry["function"] == "gap" and ref is None:
        return dict(ref=None)
    if origin == "instructions" and ref is None:
        return dict(ref=None, pointer="/instructions", request_sha256=REQUEST_HASH, text_origin="instructions")
    ref = checked_ref(ref)
    transmitted = next((row for row in records if pointer(row) == ref), None)
    if origin == "request":
        if not transmitted:
            raise Problem("Esta versión no figura en la solicitud archivada.")
        return dict(ref=ref, text_origin="publication" if transmitted.get("doi") else "question",
                    locator=transmitted.get("locator"), publication=bool(transmitted.get("doi")))
    if transmitted:
        raise Problem("Seleccione esta versión desde la solicitud enviada.")
    item = r.get(db, "objects", project, ref["id"], ref["version"])
    option = candidate(r, db, project, item, records)
    if origin not in option["origins"]:
        if "rereading" in option["origins"]:
            raise Problem("El texto ya se envió. Seleccione Relectura de material enviado.")
        if "interpretation" in option["origins"]:
            raise Problem("Para una lectura propia use Interpretación propia posterior.")
        raise Problem("Revise la procedencia y la versión del antecedente.")
    if origin in ("later", "interpretation", "rereading") and identified < SENT.date():
        raise Problem("La lectura posterior requiere una fecha desde la ejecución de OP01.")
    return project_citation(r, db, project, option, entry)


def empirical_support(r, db, project, records, support):
    if not isinstance(support, dict):
        raise Problem("Enlace el pasaje de publicación que sustenta la observación empírica.")
    ref = checked_ref(support.get("ref"))
    if support.get("origin") == "request":
        sent = next((row for row in records if pointer(row) == ref and row.get("doi")), None)
        if sent:
            return dict(origin="request", ref=ref, locator=sent["locator"])
    elif support.get("origin") == "project":
        row = r.get(db, "objects", project, ref["id"], ref["version"])
        option = candidate(r, db, project, row, records)
        if option["publication"]:
            return dict(origin="project", **project_citation(r, db, project, option, support))
    raise Problem("El respaldo debe enlazar un pasaje de publicación consultado, sin simulación.")


def pathway(r, db, project, records, data, previous):
    if not isinstance(data, dict):
        raise Problem("Registre ambas vías por separado.")
    entries = data.get("grounds")
    if not isinstance(entries, list) or not 1 <= len(entries) <= 100:
        raise Problem("Indique al menos un antecedente o vacío por vía.")
    grounds = []
    for entry in entries:
        if not isinstance(entry, dict) or entry.get("function") not in FUNCTIONS:
            raise Problem("Indique la función de cada antecedente.")
        try:
            identified = date.fromisoformat(required(entry.get("identified")))
        except ValueError as exc:
            raise Problem("Revise la fecha de identificación.") from exc
        if identified > datetime.fromisoformat(now()).date():
            raise Problem("La identificación no puede estar en el futuro.")
        evidence = reference(r, db, project, records, entry, identified)
        if entry["function"] == "empirical" and not evidence.get("publication"):
            evidence["support"] = empirical_support(r, db, project, records, entry.get("support"))
        grounds.append(dict(**evidence, origin=entry["origin"], function=entry["function"],
                            identified=identified.isoformat(), explanation=required(entry.get("explanation"))))
    reasons = data.get("revision_reasons", [])
    if not isinstance(reasons, list) or any(reason not in REASONS for reason in reasons) or (reasons and not previous):
        raise Problem("Revise los motivos de la revisión.")
    return dict(grounds=grounds, previous_judgment=previous["judgment"] if previous else None,
                revision_reasons=list(dict.fromkeys(reasons)),
                judgment=required(data.get("judgment")), objection=required(data.get("objection")),
                reason=required(data.get("reason")), next_action=required(data.get("next_action")))


def first_reading(db, project, pair, paths, data):
    seconds = data.get("elapsed_seconds")
    if type(seconds) is not int or seconds <= 0:
        raise Problem("Registre el tiempo empleado en segundos.")
    cited = False
    for path in paths.values():
        for entry in path["grounds"]:
            cited |= entry["origin"] != "missing"
            for citation in (entry, entry.get("support")):
                if not citation or citation["origin"] in ("request", "instructions", "missing"):
                    continue
                ref = citation["ref"]
                if not db.execute("SELECT 1 FROM objects WHERE project=? AND id=? AND version=? AND seq<=?",
                                  (project, ref["id"], ref["version"], pair["cutoff"])).fetchone():
                    raise Problem("El registro no pertenece al conjunto inicial de la práctica.")
    if not cited:
        raise Problem("Incluya al menos una cita en la primera lectura.")
    return dict(elapsed_seconds=seconds, pair_id=pair["id"])


def save(r, db, project, actor, data):
    context = packet(r, db, project, actor, choices=False)
    previous = next((row for row in reversed(context["reviews"]) if row["actor"] == actor), None)
    pair = context.get("pair")
    pending = pair and pair["pending"]
    if pending:
        if not pair["participant"]:
            raise Problem("La primera lectura está reservada a la pareja seleccionada.", 403)
        if previous or data.get("pair_id") != pair["id"]:
            raise Problem("Actualice la práctica. Cada participante registra una sola lectura inicial.", 409)
    version = previous["version"] if previous else 0
    if type(data.get("version")) is not int or data["version"] != version:
        raise Problem("Tu ficha cambió. Revisa la última versión antes de volver a guardar.", 409)
    if data.get("sha256") != context["anchor"]["sha256"]:
        raise Problem("La lectura corresponde a otra salida. Vuelve a consultar OP01.", 409)
    paths = {key: pathway(r, db, project, context["request"]["records"], data.get(key),
                          previous[key] if previous else None) for key in PATHWAYS}
    practice = first_reading(db, project, pair, paths, data) if pending else {}
    review = r.put(db, "memory_reviews", project, actor,
                   dict(anchor=context["anchor"], interpretation=required(data.get("interpretation")), **paths, **practice),
                   previous["id"] if previous else None, version + 1)
    r.audit(db, project, actor, "memory.reviewed", review=review["id"], review_version=review["version"])
    return review
