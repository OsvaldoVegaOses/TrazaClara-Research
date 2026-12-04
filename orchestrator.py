from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json

from adaptive import Adaptive
from cognitive import CognitiveEngine, ProviderResult
from research import Problem, new_id, required
from operations import AGENT_OPERATIONS, Operations

AGENTS = {
    "librarian": ("source", "Identificar datos bibliográficos faltantes."),
    "analyst": ("reflection", "Delimitar una pregunta a partir de la reflexión."),
    "methodologist": ("hypothesis", "Precisar las condiciones de contraste."),
    "contradictor": ("controversy", "Examinar hipótesis alternativas y contraevidencias."),
    "auditor": ("claim", "Comprobar la trazabilidad de las referencias."),
}


class Simulation:
    mode = "simulation"
    provider = "local"
    model = "simulated-v1"

    def propose(self, agent, subject, refs):
        return dict(source_refs=refs, proposed_objects=[], proposed_relationships=[],
                    proposed_knowledge_events=[dict(
                        title="Propuesta simulada", types=["AV07"], kind="memo",
                        transformation=AGENTS[agent][1], argument="Operación ilustrativa.",
                        refs=refs, limitations=["Simulación sin evidencia empírica."])],
                    counterevidence=[], uncertainties=["Suficiencia de las referencias por revisar."],
                    limitations=["Simulación"], recommended_next_actions=["Revisar la propuesta."],
                    requires_human_review=True)


    def execute(self, request, context):
        refs = [item["ref"] for item in context]
        output = self.propose(request["agent"], context[0], refs)
        code = request["operation"]
        proposal = output["proposed_knowledge_events"][0]
        if code == "OP01":
            proposal.update(title="Problematización simulada", types=["AV01"],
                            transformation="Examinar las condiciones en que cambia el fenómeno planteado.",
                            argument="La plantilla ilustra una pregunta alternativa que requiere contraste.")
        else:
            proposal.update(title="Conceptualización simulada", types=["AV02"], kind="concept",
                            transformation="Distinguir la definición, sus dimensiones y las condiciones de aplicación.",
                            argument="La plantilla presenta una estructura conceptual pendiente de fundamentación.")
        return dict(output, operation=code, alternatives=["Mantener la formulación original hasta contrastarla."])


class ResearchOrchestrator:
    max_attempts = 3
    lease = timedelta(minutes=2)

    def __init__(self, research, adapter=None):
        self.research = research
        self.adapter = adapter or Simulation()
        self.cognitive = CognitiveEngine(research, self.adapter)
        self.adaptive = Adaptive(research)
        self.mode = self.adapter.mode
        if self.mode not in {"simulation", "real"}:
            raise ValueError("Indique el modo efectivo del adaptador.")
        self.provider = required(self.adapter.provider)
        self.model = required(self.adapter.model)

    def recommend_operation(self, db, project, actor, data, *, complexity=False):
        if complexity:
            from complexity import plan

            return plan(self.research, db, project, actor, data)
        return Operations(self.research).recommend(db, project, actor, data)

    def on_object_registered(self, db, project, actor, subject):
        if any(kind == subject["kind"] for kind, _ in AGENTS.values()):
            return self.enqueue(db, project, actor, subject)
        return None

    def select_cognitive(self, db, project, actor, data, *, cycle=None):
        r = self.research
        r.access(db, project, actor, "execute")
        if self.mode != "simulation":
            raise Problem("La conexión TCE real exige autorización de proveedor, modelo, contexto y presupuesto.", 403)
        request, subject = self.cognitive.request(db, project, actor, data)
        if request is None:
            r.audit(db, project, actor, "cognitive.abstained", subject=subject["id"])
            return dict(state="abstained", reason="El objeto carece de una operación TCE habilitada.")
        signature = dict(request, cycle=cycle) if cycle else request
        identity = sha256(json.dumps(signature, sort_keys=True).encode()).hexdigest()
        ident = f"tce-{identity}"
        for previous in r.latest(db, "tasks", project):
            if previous["id"] == ident:
                return previous
        return r.put(db, "tasks", project, actor, dict(
            subject=subject["id"], subject_version=subject["version"], agent=request["agent"],
            state="queued", attempts=0, request=request, cycle=cycle), ident)

    def assist_triangulation(self, db, project, actor, ident, version):
        r = self.research
        case = r.get(db, "triangulations", project, ident)
        if case["state"] != "approved" or case["version"] != version:
            raise Problem("Seleccione un caso autorizado y su versión vigente.", 409)
        run_id = f"triangulation-{ident}-{version}"
        try:
            return r.get(db, "runs", project, run_id)
        except Problem:
            pass
        roles = {
            "methodologist": {"criteria": case["criteria"], "purpose": case["purpose"]},
            "integrator": {field: sorted({entry[field] for entry in case["inputs"]})
                           for field in ("method", "scale", "unit")},
            "contradictor": {"review_prompts": [
                "¿Qué interpretaciones alternativas serían compatibles con cada insumo?",
                "¿Qué diferencias se podrían explicar por la escala o unidad?"]},
            "auditor": {"source_groups": case["source_groups"], "limitations": case["limitations"]},
        }
        result = r.put(db, "runs", project, "agent:integrator", dict(
            run_id=run_id, agent_id="integrator", task_id=None, project_id=project, mode="simulation",
            provider="local", model="simulated-v1", instruction_version=1, contract_version=1, cost=0,
            source_refs=[entry["ref"] for entry in case["inputs"]], proposed_objects=[],
            proposed_relationships=[], proposed_knowledge_events=[], counterevidence=[],
            uncertainties=["Pertinencia, comparabilidad y resultados científicos pendientes de decisión humana."],
            limitations=["Asistencia simulada basada en metadatos."],
            recommended_next_actions=["Revisar divergencias y dependencias antes de registrar resultados."],
            requires_human_review=True, case=ident, case_version=version, roles=roles), run_id)
        r.audit(db, project, actor, "triangulation.assistance_simulated", case=ident, run=run_id)
        return result

    def simulate_operation(self, db, project, actor, data):
        r = self.research
        operations = Operations(r)
        code = required(data.get("operation"))
        agent = required(data.get("agent"))
        if code not in {"OP01", "OP17"} or code not in AGENT_OPERATIONS.get(agent, set()):
            raise Problem("El agente no dispone de simulación para esta operación.", 403)
        refs = r.references(db, project, data.get("inputs", []))
        if not refs:
            raise Problem("Seleccione insumos.")
        if code == "OP01" and not any(ref["kind"] == "question" for ref in refs):
            raise Problem("Seleccione la pregunta original.")
        question = next((ref for ref in refs if ref["kind"] == "question"), None)
        details = {
            "OP01": dict(naturalized_categories=[], boundaries="Delimitación pendiente de revisión.",
                         omissions=[], alternative_questions=["¿En qué contextos varía el fenómeno?"],
                         methodological_consequences=["Examinar condiciones de comparación."]),
            "OP17": dict(definitions="Revisar definiciones operativas.", scope="Delimitar alcance.",
                         interpretive_adequacy="Comprobar fidelidad al registro.", grounding="Revisar fundamentos.",
                         counterexamples=[], alternatives=["Explorar una interpretación alternativa."],
                         source_dependencies=[], generalization_risk="Identificar límites de transferencia.",
                         normative_distinction="Examinar los criterios evaluativos por separado."),
        }[code]
        if code == "OP01":
            details["original_question"] = r.get(db, "objects", project, question["id"], question["version"])["text"]
        run_id = new_id()
        agent_actor = f"agent:{agent}"
        operation = operations.create(db, project, agent_actor, dict(
            data, technique="Plantilla determinista de demostración", mode="exploratory"), agent_run=run_id)
        started = operations.transition(db, project, agent_actor, operation["id"],
                                        dict(action="start", version=1, reason="Simulación local."), agent_run=run_id)
        completed = operations.transition(db, project, agent_actor, operation["id"], dict(
            action="complete", version=started["version"], reason="Resultado de plantilla.",
            output=dict(summary="Ejercicio simulado de operación", justification="Registrar criterios para revisión.",
                        limitations=["Simulación sin resultados empíricos."], details=details)), agent_run=run_id)
        r.put(db, "runs", project, agent_actor, dict(
            run_id=run_id, agent_id=agent, task_id=None, project_id=project, mode="simulation",
            provider="local", model="simulated-v1", instruction_version=1, contract_version=1, cost=0, source_refs=refs,
            proposed_objects=[], proposed_relationships=[], proposed_knowledge_events=[], counterevidence=[],
            uncertainties=["Interpretación y pertinencia por revisar."],
            limitations=["Simulación sin resultados empíricos."], recommended_next_actions=["Revisar la operación."],
            requires_human_review=True, operation=completed["id"], requested_by=actor), run_id)
        return completed

    def enqueue(self, db, project, actor, subject):
        r = self.research
        agent = next((key for key, (kind, _) in AGENTS.items() if subject["kind"] == kind), None)
        ident = f'{subject["id"]}-{subject["version"]}'
        try:
            return r.get(db, "tasks", project, ident)
        except Problem:
            pass
        duplicate = any(item["id"] != subject["id"] and item["kind"] == subject["kind"]
                        and item["text"] == subject["text"] for item in r.latest(db, "objects", project))
        reason = "unsupported_kind" if not agent else "exact_duplicate" if duplicate else "eligible_for_review"
        state = "abstained" if not agent or duplicate else "queued"
        task = r.put(db, "tasks", project, actor, dict(
            subject=subject["id"], subject_version=subject["version"], agent=agent,
            state=state, reason=reason, attempts=0, dependency=None), ident)
        r.audit(db, project, actor, "orchestrator." + state, task=ident, reason=reason)
        return task

    def run(self, project, actor, ident, create_event):
        r = self.research
        with r.transaction() as db:
            r.access(db, project, actor, "execute")
            task, subject = self.reserve(db, project, actor, ident, create_event)
            request = task.get("request") if subject is not None else None
            context = self.cognitive.context(db, request) if request else None
        if subject is None:
            return task
        reservation = task["reservation"]
        try:
            raw = (self.cognitive.execute(request, context) if request else
                   self.adapter.propose(task["agent"], subject, reservation["context"]))
        except Exception:
            raw, error = None, "provider_error"
        else:
            error = None
        with r.transaction() as db:
            r.access(db, project, actor, "execute")
            return self.finish(db, project, actor, ident, reservation["run_id"], raw, error)

    def reserve(self, db, project, actor, ident, create_event):
        r = self.research
        task = r.get(db, "tasks", project, ident)
        if task["state"] == "completed":
            return r.get(db, "runs", project, ident), None
        now = datetime.now(timezone.utc)
        if task["state"] == "running":
            previous = task["reservation"]
            if datetime.fromisoformat(previous["expires"]) > now:
                return task, None
            r.audit(db, project, actor, "agent.interrupted", task=ident, run=previous["run_id"])
            if previous["mode"] == "real" or task["attempts"] >= self.max_attempts:
                task["state"] = "review_required" if previous["mode"] == "real" else "failed"
                task["error"] = "lease_expired"
                updated = r.put(db, "tasks", project, actor, task, ident, task["version"] + 1)
                self.adaptive.record_task(db, project, actor, updated, None)
                return updated, None
        elif task["state"] not in {"queued", "retry"}:
            return task, None
        if not self.current_authorization(db, project, task):
            task.update(state="review_required", error="authorization_changed")
            r.audit(db, project, actor, "agent.authorization_changed", task=ident)
            updated = r.put(db, "tasks", project, actor, task, ident, task["version"] + 1)
            self.adaptive.record_task(db, project, actor, updated, None)
            return updated, None
        previous = task.get("reservation")
        if previous:
            if (previous["mode"], previous["provider"], previous["model"]) != (self.mode, self.provider, self.model):
                raise Problem("Recupere esta tarea con el adaptador que inició la ejecución.", 409)
            create_event = previous["create_event"]
        subject = r.get(db, "objects", project, task["subject"], task["subject_version"])
        task.update(state="running", attempts=task["attempts"] + 1, error=None, reservation=dict(
            run_id=new_id(), expires=(now + self.lease).isoformat(), create_event=bool(task.get("cycle")) or create_event,
            provider=self.provider, model=self.model, mode=self.mode, contract_version=1,
            context=task["request"]["context"] if task.get("request") else r.references(db, project, [subject])))
        r.audit(db, project, actor, "agent.reserved", task=ident, run=task["reservation"]["run_id"])
        return r.put(db, "tasks", project, actor, task, ident, task["version"] + 1), subject

    def current_authorization(self, db, project, task):
        request = task.get("request")
        if not request:
            return True
        if self.mode != "simulation":
            return False
        if "charter_version" not in request:
            return True
        charters = self.research.latest(db, "charters", project)
        version = charters[-1]["version"] if charters else None
        try:
            self.research.access(db, project, request["authorized_by"], "execute")
        except Problem:
            return False
        return (request["charter_version"] == version
                and request["operation"] in Operations(self.research).enabled(db, project))

    def finish(self, db, project, actor, ident, run_id, raw, error):
        r = self.research
        task = r.get(db, "tasks", project, ident)
        if task["state"] == "completed":
            return r.get(db, "runs", project, ident)
        reservation = task.get("reservation", {})
        if task["state"] != "running" or reservation.get("run_id") != run_id:
            return task
        if not self.current_authorization(db, project, task):
            task.update(state="review_required", error="authorization_changed")
            r.audit(db, project, actor, "agent.authorization_changed", task=ident)
            updated = r.put(db, "tasks", project, actor, task, ident, task["version"] + 1)
            self.adaptive.record_task(db, project, actor, updated, None)
            return updated
        agent = task["agent"]
        run = None
        db.execute("SAVEPOINT agent_result")
        try:
            if error:
                raise Problem("El proveedor no devolvió un resultado.")
            result = raw if isinstance(raw, ProviderResult) else ProviderResult(raw)
            usage, cost = result.usage, result.cost
            if usage is not None and (not isinstance(usage, dict) or any(
                key not in {"input_tokens", "output_tokens", "total_tokens"} or type(value) is not int or value < 0
                for key, value in usage.items()
            )):
                raise Problem("Consumo del proveedor inválido.")
            if cost is not None and (type(cost) not in {int, float} or not 0 <= cost < float("inf")):
                raise Problem("Costo del proveedor inválido.")
            request = task.get("request")
            output = (self.cognitive.validate_operation(db, request, result.output) if request else
                      self.cognitive.validate_output(db, project, result.output, reservation["context"]))
            events = []
            if reservation["create_event"]:
                for proposal in output["proposed_knowledge_events"]:
                    event = r.event(db, project, f"agent:{agent}", dict(
                        proposal, origin=reservation["mode"], operation=run_id))
                    events.append(event["id"])
            run = r.put(db, "runs", project, f"agent:{agent}", dict(
                **output, run_id=run_id, agent_id=agent, task_id=ident, project_id=project,
                mode=reservation["mode"], provider=reservation["provider"], model=reservation["model"],
                contract_version=reservation["contract_version"], context=reservation["context"],
                operation=request["operation"] if request else None,
                operation_version=request["operation_version"] if request else None,
                instruction_version=1, usage=usage, cost=0 if reservation["mode"] == "simulation" else cost,
                cycle=task.get("cycle"), events=events), ident)
        except Problem:
            db.execute("ROLLBACK TO agent_result")
            task["state"] = ("review_required" if reservation["mode"] == "real" else
                             "failed" if task["attempts"] >= self.max_attempts else "retry")
            task["error"] = error or "invalid_output"
            r.audit(db, project, actor, "agent.failed", task=ident, run=run_id,
                    attempt=task["attempts"], error=task["error"])
        else:
            task["state"] = "completed"
            r.audit(db, project, actor, "agent.completed", task=ident, run=run_id)
        db.execute("RELEASE agent_result")
        updated = r.put(db, "tasks", project, actor, task, ident, task["version"] + 1)
        self.adaptive.record_task(db, project, actor, updated, run)
        return run if run else updated
