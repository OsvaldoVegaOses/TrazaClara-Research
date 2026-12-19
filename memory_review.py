"""Human readings of the archived OP01 example, separate from operation reviews."""
import json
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
    request = json.loads(verified_json(REQUEST, REQUEST_HASH)["input"])
    hypothesis = output["proposed_objects"][2]
    excerpt = hypothesis["text"][0:112]
    if hypothesis["kind"] != "hypothesis" or excerpt != SENTENCE:
        raise Problem("El intervalo de OP01 ya no identifica la oración prevista.", 409)
    anchor = dict(run_id=RUN, file=OUTPUT, sha256=OUTPUT_HASH, pointer="/proposed_objects/2/text",
                  start=0, end=112, text=excerpt, sent_at=SENT.isoformat(), request_sha256=REQUEST_HASH)
    return dict(anchor=anchor, hypothesis=hypothesis, request=request)


def packet(r, db, project, actor):
    reviews = [row for row in r.rows(db, "memory_reviews", project) if row["anchor"]["run_id"] == RUN]
    return dict(archive(), actor=actor, reviews=reviews)


def reference(r, db, project, records, entry, identified):
    origin, ref = entry.get("origin"), entry.get("ref")
    if origin == "missing" and entry["function"] == "gap" and ref is None:
        return None
    if (not isinstance(ref, dict) or type(ref.get("version")) is not int
            or not 0 < ref["version"] < 2**63):
        raise Problem("Seleccione un antecedente con su versión.")
    ident, version = required(ref.get("id")), ref["version"]
    transmitted = next((row for row in records if (row["id"], row["version"]) == (ident, version)), None)
    if origin == "request":
        if not transmitted:
            raise Problem("Esta versión no figura en la solicitud archivada.")
        return dict(id=ident, version=version)
    if origin not in ("prior", "same_publication", "later") or transmitted:
        raise Problem("Revise el origen del antecedente y su versión.")
    item = r.get(db, "objects", project, ident, version)
    if origin == "prior" and datetime.fromisoformat(item["date"]) >= SENT:
        raise Problem("Esta versión se registró después del envío de OP01.")
    if origin == "same_publication":
        info = item.get("documentary")
        if not info or r.documentary_status(db, project, item)["text_origin"] != "publication":
            raise Problem("Seleccione un pasaje de una de las publicaciones enviadas.")
        doc = r.get(db, "documents", project, info["document"], info["version"])
        source = r.get(db, "objects", project, doc["source"]["id"], doc["source"]["version"])
        doi = doc.get("doi") or source.get("bibliography", {}).get("doi")
        if not doi or not any(doi.casefold() == row.get("doi", "").casefold() for row in records):
            raise Problem("Se requiere otro pasaje con el DOI de una publicación enviada.")
        if any(" ".join(item["text"].split()) == " ".join(row["text"].split()) for row in records):
            raise Problem("El pasaje ya figura en la solicitud enviada.")
    if origin == "later":
        if item["kind"] not in ("source", "fragment"):
            raise Problem("Seleccione una fuente o un pasaje para la literatura posterior.")
        if identified < SENT.date():
            raise Problem("La literatura posterior requiere una fecha desde la ejecución de OP01.")
    return r.references(db, project, [ref])[0]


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
        ref = reference(r, db, project, records, entry, identified)
        grounds.append(dict(origin=entry["origin"], ref=ref, function=entry["function"],
                            identified=identified.isoformat(), explanation=required(entry.get("explanation"))))
    return dict(grounds=grounds, previous_judgment=previous["judgment"] if previous else None,
                judgment=required(data.get("judgment")), objection=required(data.get("objection")),
                reason=required(data.get("reason")), next_action=required(data.get("next_action")))


def save(r, db, project, actor, data):
    context = packet(r, db, project, actor)
    previous = next((row for row in reversed(context["reviews"]) if row["actor"] == actor), None)
    version = previous["version"] if previous else 0
    if type(data.get("version")) is not int or data["version"] != version:
        raise Problem("Tu ficha cambió. Revisa la última versión antes de volver a guardar.", 409)
    if data.get("sha256") != context["anchor"]["sha256"]:
        raise Problem("La lectura corresponde a otra salida. Vuelve a consultar OP01.", 409)
    paths = {key: pathway(r, db, project, context["request"]["records"], data.get(key),
                          previous[key] if previous else None) for key in PATHWAYS}
    review = r.put(db, "memory_reviews", project, actor,
                   dict(anchor=context["anchor"], interpretation=required(data.get("interpretation")), **paths),
                   previous["id"] if previous else None, version + 1)
    r.audit(db, project, actor, "memory.reviewed", review=review["id"], review_version=review["version"])
    return review
