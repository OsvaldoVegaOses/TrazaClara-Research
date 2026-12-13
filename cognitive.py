from dataclasses import dataclass
from typing import Protocol

from evidence import mapping, options
from operations import AGENT_OPERATIONS, CATALOG, Operations
from provider import GuardedProvider
from research import ADVANCES, KINDS, ORIGINAL, RELATIONS, Problem, notes, required

OUTCOMES = {"advance", "no_substantive_change", "insufficient_evidence",
            "needs_another_operation", "insufficient_categories"}


@dataclass(frozen=True)
class ProviderResult:
    output: dict
    usage: dict | None = None
    cost: float | None = None
    response: dict | None = None
    raw_usage: dict | None = None
    observation: dict | None = None


class CognitiveAdapter(Protocol):
    mode: str
    provider: str
    model: str

    def execute(self, request: dict, context: list[dict]) -> ProviderResult | dict:
        """Return a structured proposal without modifying the research state."""
        ...


class CognitiveEngine:
    """Construye y valida operaciones. El orquestador conserva los permisos y estados."""

    def __init__(self, research, adapter: CognitiveAdapter | GuardedProvider):
        self.research = research
        self.adapter = adapter

    def request(self, db, project, actor, data):
        r = self.research
        subject = r.references(db, project, [data.get("subject")])[0]
        choices = {"reflection": "OP01", "question": "OP01", "concept": "OP05", "fragment": "OP05"}
        code = data.get("operation", choices.get(subject["kind"]))
        if code is None:
            return None, subject
        code = options([code], {"OP01", "OP05"})[0]
        agent = required(data.get("agent", "analyst"))
        if code not in AGENT_OPERATIONS.get(agent, set()):
            raise Problem("El agente no puede ejecutar esa operación.", 403)
        if code not in Operations(r).enabled(db, project):
            raise Problem("El perfil metodológico no habilita la operación.", 409)
        refs = [subject, *r.references(db, project, data.get("inputs", []))]
        context = list({(ref["id"], ref["version"]): ref for ref in refs}.values())
        if len(context) > 12:
            raise Problem("La operación admite hasta doce versiones autorizadas.")
        charter = r.latest(db, "charters", project)
        policy = charter[-1] if charter else None
        if policy and code not in policy["policy"].get("operations", {"OP01", "OP05"}):
            raise Problem("La constitución vigente no autoriza la operación cognitiva.", 403)
        restrictions = [policy["scope"], policy["ethics"], policy["methodology"], *policy["restrictions"]] if policy else []
        objective = required(data.get("objective"))
        framework = notes(data.get("framework", []))
        request = dict(project=project, operation=code, operation_version=CATALOG[code]["version"],
                       agent=agent, objective=objective, context=context, framework=framework,
                       restrictions=restrictions, tools=[], budget=dict(max_characters=12000, max_cost=0),
                       charter_version=policy["version"] if policy else None, authorized_by=actor)
        if isinstance(self.adapter, GuardedProvider):
            scope = getattr(self.adapter.transport, "scope", None)
            if scope:
                request = scope(r, db, request, policy)
        self.context(db, request)
        return request, subject

    def context(self, db, request):
        records = []
        total = len(request["objective"]) + sum(map(len, request["framework"] + request["restrictions"]))
        for ref in request["context"]:
            obj = self.research.get(db, "objects", request["project"], ref["id"], ref["version"])
            if (obj.get("documentary") and ref.get("provenance") == "external_verified"
                    and self.research.provenance(db, request["project"], obj) != "external_verified"):
                raise Problem("La procedencia documental requiere revisión antes de utilizar este contexto.", 409)
            total += len(obj["text"])
            records.append(dict(ref=ref, text=obj["text"]))
        if total > request["budget"]["max_characters"]:
            raise Problem("El contexto excede el presupuesto de caracteres.")
        return records

    def execute(self, request, context, reservation=None):
        if isinstance(self.adapter, GuardedProvider) and (reservation or {}).get("external"):
            return self.adapter.execute_authorized(request, context, reservation["external"], reservation["run_id"])
        if self.adapter.mode != "simulation":
            raise Problem("La ejecución TCE real requiere una configuración de presupuesto autorizada.", 403)
        return self.adapter.execute(request, context)

    def validate_operation(self, db, request, raw):
        result = self.validate_output(db, request["project"], raw, request["context"])
        data = mapping(raw)
        if data.get("operation") != request["operation"]:
            raise Problem("La salida no corresponde a la operación reservada.")
        expected = "AV01" if request["operation"] == "OP01" else "AV02"
        events = result["proposed_knowledge_events"]
        if "outcome" in data:
            outcome = mapping(data["outcome"])
            state = options([outcome.get("state")], OUTCOMES)[0]
            refs = self.output_references(db, request["project"], outcome.get("refs"), request["context"])
            if not refs:
                raise Problem("El resultado requiere referencias pertinentes de la solicitud.")
            result["outcome"] = dict(state=state, refs=refs, justification=required(outcome.get("justification")),
                                     limitations=notes(outcome.get("limitations")),
                                     consequences=required(outcome.get("consequences")))
        elif events:
            first = events[0]
            state = "advance"
            result["outcome"] = dict(state=state, refs=first["refs"], justification=first["argument"],
                                     limitations=first["limitations"],
                                     consequences="Someter la transformación propuesta a revisión humana.")
        else:
            raise Problem("Registre un resultado explícito para la operación.")
        if (state == "advance") != bool(events) or any(expected not in event["types"] or not event["refs"] for event in events):
            raise Problem("Los avances deben corresponder a la operación y tener referencias. Los otros resultados carecen de eventos.")
        result["alternatives"] = notes(data.get("alternatives", []))
        return result

    def output_references(self, db, project, items, context):
        refs = self.research.references(db, project, items)
        allowed = {(ref["id"], ref["version"]) for ref in context}
        if any((ref["id"], ref["version"]) not in allowed for ref in refs):
            raise Problem("Una referencia del agente queda fuera de su contexto autorizado.")
        return refs

    def validate_output(self, db, project, raw, context):
        data = mapping(raw)
        if data.get("requires_human_review") is not True:
            raise Problem("La salida del agente requiere revisión humana.")

        def references(items):
            return self.output_references(db, project, items, context)

        def entries(key):
            items = data.get(key)
            if not isinstance(items, list) or len(items) > 5:
                raise Problem("Propuestas fuera del contrato.")
            return [mapping(item) for item in items]

        objects = [
            dict(kind=options([item.get("kind")], KINDS - ORIGINAL)[0], text=required(item.get("text")),
                 refs=references(item.get("refs", [])), limitations=notes(item.get("limitations", [])))
            for item in entries("proposed_objects")
        ]
        relationships = []
        for item in entries("proposed_relationships"):
            left, right = references([item.get("left"), item.get("right")])
            relationships.append(dict(
                kind=options([item.get("kind")], RELATIONS)[0], left=left, right=right,
                justification=required(item.get("justification")), limitations=notes(item.get("limitations", []))))
        events = [
            dict(title=required(item.get("title")), transformation=required(item.get("transformation")),
                 kind=options([item.get("kind", "memo")], KINDS - ORIGINAL)[0],
                 types=options(item.get("types", []), ADVANCES, needed=True),
                 argument=required(item.get("argument")), refs=references(item.get("refs", [])),
                 counterevidence=references(item.get("counterevidence", [])),
                 limitations=notes(item.get("limitations", [])))
            for item in entries("proposed_knowledge_events")
        ]
        return dict(source_refs=references(data.get("source_refs")), proposed_objects=objects,
                    proposed_relationships=relationships, proposed_knowledge_events=events,
                    counterevidence=references(data.get("counterevidence")), uncertainties=notes(data.get("uncertainties")),
                    limitations=notes(data.get("limitations")), requires_human_review=True,
                    recommended_next_actions=notes(data.get("recommended_next_actions")))
