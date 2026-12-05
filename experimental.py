"""LRC-001-A: frozen OP01 profiles and an isolated execution ledger."""
import json
import os
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path

from cognitive import CognitiveEngine
from openai_transport import (COST_LIMIT, INPUT_LIMIT, MODEL, MODEL_VERSION, OUTPUT_LIMIT,
                              PROJECT, PROVIDER, OpenAIResponses, versioned)
from provider import (ExperimentBinding, Grant, GuardedProvider, digest, encode,
                      external_lease, receipt, reservation)
from research import Problem, required

EXPERIMENT = "LRC-001-A"
PROTOCOL_VERSION = "0.2"
TOTAL_LIMIT = 600_000
ARCHIVE = Path(__file__).resolve().parent / "docs" / "experiments" / EXPERIMENT
MANIFEST_DIGEST = "95d44a7f000cbc671261091963d0738c62870b1ddc206d6d82d1a118e7a5c947"


class FrozenProfiles:
    def __init__(self):
        self.manifest = json.loads((ARCHIVE / "experimento.json").read_bytes())
        if digest(encode(self.manifest)) != MANIFEST_DIGEST:
            raise ValueError("El manifiesto experimental difiere del preregistro v2.")
        self.bodies = {}
        for condition in self.manifest["conditions"]:
            body = (ARCHIVE / condition["preview"]).read_bytes()
            if digest(body) != condition["sha256"]:
                raise ValueError("La carga experimental difiere de su huella preregistrada.")
            self.bodies[condition["id"]] = body
        self.slots = {slot["slot"]: slot for slot in self.manifest["planned_repetitions"]}
        self.fixed = self.manifest["fixed"]

    def binding(self, slot):
        if slot not in self.slots:
            raise Problem("Repetición fuera del preregistro.", 404)
        return ExperimentBinding(EXPERIMENT, PROTOCOL_VERSION, self.slots[slot]["condition"], slot,
                                 self.fixed["operation"]["version"], self.fixed["model_version"])

    def request_data(self):
        passages = self.fixed["ordered_passages"]
        return dict(subject=self.fixed["question"], inputs=[versioned(item) for item in passages],
                    objective=self.fixed["objective"], operation=self.fixed["operation"]["code"])

    def common_material(self):
        return json.loads(json.loads(self.bodies["A"])["input"])

    def instruction(self, condition):
        return json.loads(self.bodies[condition])["instructions"]


def matches_schema(value, schema, definitions):
    """Check the object, array and scalar vocabulary of the frozen OP01 schema."""
    if "$ref" in schema:
        return matches_schema(value, definitions[schema["$ref"].split("/")[-1]], definitions)
    kind = schema["type"]
    if type(value) is not {"object": dict, "array": list, "string": str,
                          "integer": int, "boolean": bool}[kind]:
        return False
    if "enum" in schema and value not in schema["enum"]:
        return False
    if kind == "object":
        fields = schema["properties"]
        return fields.keys() == value.keys() and all(
            matches_schema(value[key], field, definitions) for key, field in fields.items())
    if kind == "array":
        return all(matches_schema(item, schema["items"], definitions) for item in value)
    return True


def active_until(value):
    expires = datetime.fromisoformat(value)
    return expires.tzinfo is not None and expires > datetime.now(timezone.utc)


@dataclass(frozen=True)
class ExperimentBudget:
    owner: str
    approval_reference: str
    tariff_reference: str
    expires: str
    aggregate_micros: int

    def validate(self, actor):
        if (actor != self.owner or not required(self.approval_reference) or not required(self.tariff_reference)
                or type(self.aggregate_micros) is not int or not 0 < self.aggregate_micros <= TOTAL_LIMIT
                or not active_until(self.expires)):
            raise Problem("El piloto requiere un presupuesto y tarifa vigentes aprobados por su responsable.", 403)


@dataclass(frozen=True)
class InputCheck:
    tokens: int
    method: str
    version: str
    evidence_reference: str
    expires: str


class ExperimentalResponses(OpenAIResponses):
    """Select only the two reviewed bodies, through the existing Azure transport."""

    execution_scope = "experimental"

    def __init__(self, profiles, tariff, checks, *, open_request=None):
        super().__init__(tariff, open_request=open_request)
        self.profiles = profiles
        self.checks = dict(checks)
        self.schema = json.loads(profiles.bodies["A"])["text"]["format"]["schema"]

    def prepare(self, request, context):
        binding = request.get("experiment") or {}
        expected = self.profiles.binding(binding.get("repetition"))
        expected_documents = [dict(id=item["document_id"], version=item["document_version"])
                              for item in self.profiles.fixed["ordered_passages"]]
        actual_documents = [item["document"] for item in request["input_inventory"]["selected"]]
        if (binding != asdict(expected) or actual_documents != expected_documents
                or request["charter_version"] != self.profiles.manifest["source"]["cycle"]["charter_version"]
                or super().prepare(request, context) != self.profiles.bodies["A"]):
            raise Problem("El contexto efectivo difiere del perfil experimental congelado.", 403)
        return self.profiles.bodies[expected.condition]

    def count_input(self, body):
        check = self.checks.get(digest(body))
        if (not check or not active_until(check.expires)
                or check.method not in {"deployment_validation", "compatible_tokenizer_bound"}
                or (check.method == "compatible_tokenizer_bound" and self.execution_origin == "external_provider")
                or not required(check.version) or not required(check.evidence_reference)
                or type(check.tokens) is not int or not 0 < check.tokens <= INPUT_LIMIT):
            raise Problem("La carga experimental carece de una verificación previa de tokens vigente.", 403)
        return check.tokens

    @staticmethod
    def validate_grant(grant):
        OpenAIResponses.validate_grant(grant)
        if not grant.experiment or grant.max_input_tokens != INPUT_LIMIT:
            raise Problem("La autorización no conserva los límites y el ámbito del piloto.", 403)

    def parse(self, data, request_id):
        result = super().parse(data, request_id)
        response = result.response
        if (response["state"] == "structured_output"
                and response["model"] != f"{MODEL}-{MODEL_VERSION}"):
            return replace(result, response=dict(response, state="model_version_unverified"))
        return result

    def valid_output_shape(self, output):
        return matches_schema(output, self.schema, self.schema["$defs"])


class ExperimentalExecution:
    """Reuses versioned tasks, runs and exclusive reservations in a private ledger."""

    def __init__(self, research, adapter=None, budget=None):
        self.r = research
        self.adapter = adapter
        self.budget = budget
        self.profiles = adapter.transport.profiles if adapter else FrozenProfiles()
        self.cognitive = CognitiveEngine(research, adapter)
        self.origin = adapter.execution_origin if adapter else "external_provider"
        self.ledger = f"{PROJECT}:{EXPERIMENT}:{PROTOCOL_VERSION}:{self.origin}"

    def check_project(self, db, project, actor, action):
        if project != PROJECT:
            raise Problem("Experimento inexistente en este proyecto.", 404)
        return self.r.access(db, project, actor, action)

    def status(self, db, project, actor):
        self.check_project(db, project, actor, "govern")
        saved = {row["id"]: row for row in self.r.latest(db, "tasks", self.ledger)}
        return dict(experiment=EXPERIMENT, protocol_version=PROTOCOL_VERSION, execution_origin=self.origin,
                    configuration_loaded=self.adapter is not None,
                    readiness="per_repetition_authorization_required" if self.adapter else "NO-GO",
                    policy=dict(currency="USD", max_repetition_micros=COST_LIMIT,
                                max_aggregate_micros=TOTAL_LIMIT, automatic_retries=0),
                    repetitions=[saved.get(slot, planned) for slot, planned in self.profiles.slots.items()])

    def authorization(self, db, actor, slot, grant):
        if not self.adapter or not self.budget:
            raise Problem("LRC-001-A está en NO-GO. Falta configuración humana del piloto.", 403)
        self.budget.validate(actor)
        request, _ = self.cognitive.request(db, PROJECT, actor, self.profiles.request_data())
        request["experiment"] = asdict(self.profiles.binding(slot))
        context = self.cognitive.context(db, request)
        approval = self.adapter.authorize(request, context, grant)
        if approval["digest"] != self.profiles.slots[slot]["request_sha256"]:
            raise Problem("La huella no corresponde a la repetición preregistrada.", 403)
        if datetime.fromisoformat(approval["expires"]) > datetime.fromisoformat(self.budget.expires):
            raise Problem("El permiso no puede extender la vigencia del presupuesto experimental.", 403)
        check = self.adapter.transport.checks[approval["digest"]]
        return request, context, dict(approval, input_check=asdict(check), budget=asdict(self.budget))

    def authorize(self, db, project, actor, slot, data):
        self.check_project(db, project, actor, "govern")
        if set(data) != {"grant"}:
            raise Problem("Seleccione únicamente el identificador del permiso de una repetición.")
        grant = required(data["grant"])
        rows = self.r.latest(db, "tasks", self.ledger)
        previous = next((row for row in rows if row["id"] == slot), None)
        if previous and previous["state"] != "authorized":
            raise Problem("La repetición ya utilizó su oportunidad de ejecución.", 409)
        if any(row["state"] in {"interrupted", "review_required"} for row in rows):
            raise Problem("El piloto está detenido para revisión humana.", 409)
        request, _, approval = self.authorization(db, actor, slot, grant)
        if previous and previous["approval"] == approval:
            return previous
        return self.r.put(db, "tasks", self.ledger, actor, dict(
            state="authorized", experiment=request["experiment"], request_sha256=approval["digest"],
            approval=approval, debit_micros=0, attempts=0), slot, previous["version"] + 1 if previous else 1)

    def run(self, project, actor, slot):
        with self.r.transaction() as db:
            self.check_project(db, project, actor, "govern")
            task, request, context = self.reserve(db, actor, slot)
        if request is None:
            return task
        attempt = task["reservation"]
        try:
            result = self.cognitive.execute(request, context, attempt)
        except Exception:
            result = None
        with self.r.transaction() as db:
            return self.finish(db, actor, slot, attempt["run_id"], result)

    def reserve(self, db, actor, slot):
        self.profiles.binding(slot)
        rows = {row["id"]: row for row in self.r.latest(db, "tasks", self.ledger)}
        task = rows.get(slot)
        if not task:
            raise Problem("La repetición requiere autorización propia antes de reservarse.", 403)
        now = datetime.now(timezone.utc)
        if task["state"] == "reserved" and datetime.fromisoformat(task["reservation"]["expires"]) <= now:
            task.update(state="interrupted", technical_state="lease_expired", review_state="pending")
            task = self.r.put(db, "tasks", self.ledger, actor, task, slot, task["version"] + 1)
        if task["state"] != "authorized":
            return task, None, None
        index = list(self.profiles.slots).index(slot)
        predecessors = list(self.profiles.slots)[:index]
        if any(rows.get(previous, {}).get("state") != "completed" for previous in predecessors):
            raise Problem("El orden preregistrado o una interrupción impide reservar esta repetición.", 409)
        if self.origin == "external_provider" and not os.environ.get("OPENAI_API_KEY"):
            raise Problem("La credencial del proveedor no está disponible en el entorno local.", 403)
        request, context, approval = self.authorization(db, actor, slot, task["approval"]["id"])
        if approval != task["approval"]:
            raise Problem("La autorización cambió. Se requiere confirmación humana antes de reservar.", 409)
        prior = [row for row in rows.values() if row.get("reservation")]
        if any(row["approval"]["id"] == approval["id"] for row in prior):
            raise Problem("El permiso de un solo uso ya se reservó.", 409)
        ceiling = approval["ceiling_micros"]
        if sum(row["debit_micros"] for row in prior) + ceiling > self.budget.aggregate_micros:
            raise Problem("La reserva supera el presupuesto experimental aprobado.", 409)
        external = {key: value for key, value in approval.items() if key not in {"budget", "input_check"}}
        task.update(state="reserved", attempts=1, debit_micros=ceiling,
                    reservation=reservation(now, external_lease(self.adapter), external=external,
                                            execution_origin=self.origin, execution_scope="experimental",
                                            context=request["context"]))
        return self.r.put(db, "tasks", self.ledger, actor, task, slot, task["version"] + 1), request, context

    def finish(self, db, actor, slot, run_id, result):
        task = self.r.get(db, "tasks", self.ledger, slot)
        if task["reservation"]["run_id"] != run_id:
            return task
        if (task["state"] == "reserved"
                and not active_until(task["reservation"]["expires"])):
            task.update(state="interrupted", technical_state="lease_expired", review_state="pending")
            task = self.r.put(db, "tasks", self.ledger, actor, task, slot, task["version"] + 1)
        if task["state"] == "interrupted" and task.get("technical_state") == "lease_expired":
            # A late receipt can reconcile the record without reopening the slot.
            if not task.get("late_metering") and result is not None:
                task["late_metering"] = self.metering(result, task)
                task["late_output"] = self.output_record(result)
                task["debit_micros"] = max(task["debit_micros"], task["late_metering"]["cost_micros"] or 0)
                return self.r.put(db, "tasks", self.ledger, actor, task, slot, task["version"] + 1)
            return task
        if task["state"] != "reserved":
            return task
        metering = self.metering(result, task)
        response = metering["response"] or {}
        technical = response.get("state", "provider_error")
        record = self.output_record(result)
        outcome = None
        if technical == "structured_output":
            if not metering["accepted"]:
                technical = "unverified_or_over_budget"
            elif record is None:
                technical = "invalid_output"
            else:
                try:
                    outcome = self.cognitive.validate_operation(db, dict(
                        project=PROJECT, operation="OP01", context=task["reservation"]["context"]), record["output"])
                except Problem:
                    technical = "invalid_output"
        if record is not None:
            saved = self.r.put(db, "runs", self.ledger, actor, dict(
                **record, experiment=task["experiment"], execution_origin=self.origin, run_id=run_id,
                execution_scope="experimental",
                request_sha256=task["request_sha256"], metering=metering,
                validated=outcome is not None, outcome=outcome["outcome"]["state"] if outcome else None), slot)
            task["result_sha256"] = saved["output_sha256"]
        cost = metering["cost_micros"]
        task.update(state=("completed" if outcome else "interrupted" if technical in {
                        "uncertain_delivery", "provider_error"} else "review_required"),
                    technical_state=technical, review_state="pending", metering=metering,
                    cognitive_outcome=outcome["outcome"]["state"] if outcome else None,
                    debit_micros=cost if outcome else max(task["debit_micros"], cost or 0))
        return self.r.put(db, "tasks", self.ledger, actor, task, slot, task["version"] + 1)

    def output_record(self, result):
        if result is not None and self.adapter.transport.valid_output_shape(result.output):
            return dict(output=result.output, output_sha256=digest(encode(result.output)))
        return None

    @staticmethod
    def metering(result, task):
        return dict(receipt(result, task["reservation"]["external"]),
                    provider_usage=getattr(result, "raw_usage", None))

    def result(self, db, project, actor, slot):
        self.check_project(db, project, actor, "govern")
        self.profiles.binding(slot)
        return self.r.get(db, "runs", self.ledger, slot)


def load_execution_config(path):
    """Read a local approval file. HTTP clients supply only a slot and a grant ID."""
    try:
        data = json.loads(Path(path).read_bytes())
        if set(data) != {"budget", "tariff", "input_checks", "grants"}:
            raise ValueError
        profiles = FrozenProfiles()
        budget = ExperimentBudget(**data["budget"])
        budget.validate(budget.owner)
        checks = {key: InputCheck(**item) for key, item in data["input_checks"].items()}
        if set(checks) != {digest(body) for body in profiles.bodies.values()}:
            raise ValueError
        transport = ExperimentalResponses(profiles, data["tariff"], checks)
        for body in profiles.bodies.values():
            transport.count_input(body)
        transport.quote_micros(INPUT_LIMIT, OUTPUT_LIMIT, "USD")
        grants = []
        for item in data["grants"]:
            fields = dict(item)
            binding = ExperimentBinding(**fields.pop("experiment"))
            grant = Grant(**fields, experiment=binding)
            if (binding != profiles.binding(binding.repetition) or grant.owner != budget.owner
                    or grant.context_digest != profiles.slots[binding.repetition]["request_sha256"]
                    or (grant.project, grant.provider, grant.model, grant.operation, grant.charter_version)
                    != (PROJECT, PROVIDER, MODEL, "OP01", profiles.manifest["source"]["cycle"]["charter_version"])
                    or not active_until(grant.expires)
                    or datetime.fromisoformat(grant.expires) > datetime.fromisoformat(budget.expires)):
                raise ValueError
            transport.validate_grant(grant)
            grants.append(grant)
        return GuardedProvider(PROVIDER, MODEL, transport, grants), budget
    except (OSError, ValueError, AttributeError, ArithmeticError, KeyError, TypeError, Problem):
        raise ValueError("Configuración local LRC-001-A inválida o incompleta.") from None
