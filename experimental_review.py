"""Partially blinded human evaluation of frozen LRC-001-A results."""
import secrets

from experimental import EXPERIMENT, PROTOCOL_VERSION
from provider import digest, encode
from research import Problem, new_id, required

CRITERIA = (
    "Fidelidad documental", "Pertinencia sociológica", "Novedad relativa",
    "Conservación de divergencias", "Omisiones observables", "Fundamentación",
)


def literal_unit(output, unit):
    if not isinstance(unit, dict) or set(unit) != {"field", "start", "end", "text"}:
        raise Problem("Identifique el texto literal, su campo y su rango.")
    field = required(unit["field"])
    start, end, text = unit["start"], unit["end"], unit["text"]
    if (not field.startswith("/") or type(start) is not int or type(end) is not int
            or not isinstance(text, str) or not 0 <= start < end):
        raise Problem("La ubicación de la unidad es inválida.")
    value = output
    try:
        for segment in field.split("/")[1:]:
            segment = segment.replace("~1", "/").replace("~0", "~")
            if isinstance(value, list) and segment.isascii() and segment.isdigit() and len(segment) <= 6:
                value = value[int(segment)]
            elif isinstance(value, dict):
                value = value[segment]
            else:
                raise KeyError(segment)
    except (KeyError, IndexError):
        raise Problem("El campo de la unidad no existe en la salida.") from None
    if not isinstance(value, str) or end > len(value) or value[start:end] != text:
        raise Problem("El texto literal no coincide con el rango indicado.")
    return unit


def evaluate_criteria(data, output):
    if not isinstance(data, dict) or set(data) != set(CRITERIA):
        raise Problem("Evalúe por separado los seis criterios de la matriz v0.2.")
    result = {}
    for name in CRITERIA:
        item = data[name]
        if not isinstance(item, dict) or set(item) != {"value", "units", "justification"}:
            raise Problem("Cada criterio requiere valor, justificación y unidades citadas.")
        value, units = item["value"], item["units"]
        if (not (value == "NE" or type(value) is int and value in {0, 1, 2})
                or not isinstance(units, list) or len(units) > 100):
            raise Problem("Use 0, 1, 2 o NE y registre las unidades que fundamentan el juicio.")
        result[name] = dict(value=value, justification=required(item["justification"]),
                            units=[literal_unit(output, unit) for unit in units])
    return result


class ExperimentalReview:
    def __init__(self, execution):
        self.execution = execution
        self.r = execution.r
        self.custody = execution.ledger + ":custody"
        self.reviews = execution.ledger + ":reviews"

    def packet(self, db, project, actor):
        self.execution.check_project(db, project, actor, "review")
        return self.r.get(db, "activity", self.reviews, "packet")["content"]

    def prepare(self, db, project, actor):
        self.execution.check_project(db, project, actor, "govern")
        existing = self.r.latest(db, "activity", self.reviews)
        packet = next((row["content"] for row in existing if row["id"] == "packet"), None)
        if packet:
            return packet
        tasks = self.r.latest(db, "tasks", self.execution.ledger)
        finished = sum(row["state"] == "completed" for row in tasks)
        stopped = any(row["state"] in {"interrupted", "review_required"} for row in tasks)
        if finished != len(self.execution.profiles.slots) and not stopped:
            raise Problem("El paquete requiere un piloto terminado o detenido.", 409)
        results = [row for row in self.r.latest(db, "runs", self.execution.ledger)
                   if row["validated"] and row["execution_origin"] == self.execution.origin]
        if not results:
            raise Problem("El piloto carece de resultados válidos para evaluación.", 409)
        aliases = [new_id() for _ in results]
        if len(set(aliases)) != len(aliases):
            raise Problem("No se pudo generar una correspondencia única de alias.", 409)
        mapping = {
            alias: dict(condition=row["experiment"]["condition"], repetition=row["id"],
                        execution_id=row["run_id"], output_sha256=row["output_sha256"])
            for alias, row in zip(aliases, results, strict=True)
        }
        presented = [dict(alias=alias, output=row["output"]) for alias, row in zip(aliases, results, strict=True)]
        execution_order = list(presented)
        secrets.SystemRandom().shuffle(presented)
        if len(presented) > 1 and presented == execution_order:
            presented = presented[1:] + presented[:1]
        packet = dict(experiment=EXPERIMENT, protocol_version=PROTOCOL_VERSION, matrix_version="0.2",
                      masking="partial", execution_origin=self.execution.origin,
                      common=self.execution.profiles.common_material(), results=presented)
        self.r.put(db, "activity", self.custody, actor, dict(mapping=mapping, revealed=False), "mapping")
        self.r.put(db, "activity", self.reviews, actor, dict(content=packet), "packet")
        return packet

    def submit(self, db, project, actor, alias, data):
        if self.execution.check_project(db, project, actor, "review") != "reviewer":
            raise Problem("La evaluación ciega requiere una identidad distinta de la custodia.", 403)
        packet = self.packet(db, project, actor)
        result = next((item["output"] for item in packet["results"] if item["alias"] == alias), None)
        if result is None:
            raise Problem("Alias ajeno al paquete de evaluación.", 404)
        custody = self.r.get(db, "activity", self.custody, "mapping")
        ident = digest(encode([alias, actor]))
        history = [row for row in self.r.rows(db, "decisions", self.reviews) if row["id"] == ident]
        current = history[-1] if history else None
        criteria = evaluate_criteria(data.get("criteria"), result)
        record = dict(alias=alias, matrix_version="0.2", criteria=criteria)
        if current is None:
            if custody["revealed"]:
                raise Problem("La primera evaluación debe quedar registrada antes de revelar.", 409)
            if set(data) != {"criteria", "condition_guess", "guess_confidence", "guess_justification"}:
                raise Problem("Registre conjetura, confianza y justificación antes de revelar.")
            if data["condition_guess"] not in ("A", "B", "undetermined"):
                raise Problem("Conjetura inválida.")
            if data["guess_confidence"] not in ("alta", "media", "baja", "no_determinable"):
                raise Problem("Confianza en la conjetura inválida.")
            record.update(stage="blinded", condition_guess=data["condition_guess"],
                          guess_confidence=data["guess_confidence"],
                          guess_justification=required(data["guess_justification"]))
        else:
            if not custody["revealed"] or data.get("previous_version") != current["version"]:
                raise Problem("La rectificación requiere revelación y la versión vigente.", 409)
            if set(data) != {"criteria", "previous_version", "reason", "instructive_provenance"}:
                raise Problem("Registre la razón de la rectificación y la procedencia instructiva.")
            record.update(stage="rectification", previous_version=current["version"],
                          reason=required(data["reason"]),
                          instructive_provenance=required(data["instructive_provenance"]))
        return self.r.put(db, "decisions", self.reviews, actor, record, ident, len(history) + 1)

    def evaluations(self, db, project, actor):
        self.execution.check_project(db, project, actor, "review")
        return [row for row in self.r.rows(db, "decisions", self.reviews) if row["actor"] == actor]

    def reveal(self, db, project, actor, data):
        self.execution.check_project(db, project, actor, "govern")
        custody = self.r.get(db, "activity", self.custody, "mapping")
        if custody["revealed"]:
            return custody
        reason = required(data.get("reason"))
        by_reviewer = {}
        for row in self.r.rows(db, "decisions", self.reviews):
            if row["stage"] == "blinded":
                by_reviewer.setdefault(row["actor"], set()).add(row["alias"])
        if not any(set(custody["mapping"]) == aliases for aliases in by_reviewer.values()):
            raise Problem("Falta una evaluación ciega completa antes de revelar la correspondencia.", 409)
        return self.r.put(db, "activity", self.custody, actor, dict(
            mapping=custody["mapping"], revealed=True, reason=reason), "mapping", custody["version"] + 1)

    def conditions(self, db, project, actor):
        self.execution.check_project(db, project, actor, "review")
        custody = self.r.get(db, "activity", self.custody, "mapping")
        if not custody["revealed"]:
            raise Problem("La correspondencia permanece bajo custodia.", 403)
        mapping = {alias: item["condition"] for alias, item in custody["mapping"].items()}
        instructions = {key: self.execution.profiles.instruction(key) for key in set(mapping.values())}
        return dict(conditions=mapping, instructions=instructions)
