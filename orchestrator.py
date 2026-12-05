from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json

from adaptive import Adaptive
from cognitive import CognitiveEngine, ProviderResult
import planning
from provider import CALIBRATION_SCOPE, GuardedProvider, digest, external_lease, payload, receipt, reservation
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
        return dict(output, operation=code, alternatives=["Mantener la formulación original hasta contrastarla."],
                    outcome=dict(state="advance", justification=proposal["argument"], refs=refs,
                                 limitations=proposal["limitations"], consequences="Revisar el alcance de la propuesta."))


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
        self.execution_origin = ("simulation" if self.mode == "simulation" else
                                 getattr(self.adapter, "execution_origin", "transport_test"))
        self.provider = required(self.adapter.provider)
        self.model = required(self.adapter.model)
        if isinstance(self.adapter, GuardedProvider):
            self.lease = max(self.lease, external_lease(self.adapter))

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
        if self.mode != "simulation" and not isinstance(self.adapter, GuardedProvider):
            raise Problem("La conexión TCE real exige autorización de proveedor, modelo, contexto y presupuesto.", 403)
        request, subject = self.cognitive.request(db, project, actor, data)
        if request is None:
            r.audit(db, project, actor, "cognitive.abstained", subject=subject["id"])
            return dict(state="abstained", reason="El objeto carece de una operación TCE habilitada.")
        if getattr(getattr(self.adapter, "transport", None), "execution_scope", None) == CALIBRATION_SCOPE:
            request["calibration"] = dict(cycle=cycle, plan_version=data.get("plan_version"))
        signature = dict(request, cycle=cycle, plan=data.get("plan_version")) if cycle else request
        grant = None
        if self.mode == "real":
            grant = required(data.get("grant")) if data.get("grant") else None
            r.access(db, project, actor, "govern")
            context = self.cognitive.context(db, request)
            authorized = self.adapter.authorize(request, context, grant)
            signature = dict(signature, grant=grant)
        identity = sha256(json.dumps(signature, sort_keys=True).encode()).hexdigest()
        ident = f"tce-{identity}"
        for previous in r.latest(db, "tasks", project):
            if previous["id"] == ident:
                return previous
        if grant:
            self.check_money(db, project, cycle, authorized)
        self.check_task_budget(db, project)
        return r.put(db, "tasks", project, actor, dict(
            subject=subject["id"], subject_version=subject["version"], agent=request["agent"],
            state="queued", attempts=0, request=request, cycle=cycle, plan_version=data.get("plan_version"),
            grant=grant), ident)

    def preview(self, db, project, actor, data):
        self.research.access(db, project, actor, "execute")
        if isinstance(self.adapter, GuardedProvider):
            self.research.access(db, project, actor, "govern")
        request, _ = self.cognitive.request(db, project, actor, data)
        if request is None:
            raise Problem("La operación carece de contexto autorizado.", 409)
        context = self.cognitive.context(db, request)
        if isinstance(self.adapter, GuardedProvider):
            return dict(self.adapter.preview(request, context), inventory=request.get("input_inventory"))
        body = payload(request, context)
        return dict(digest=digest(body), payload=json.loads(body), authorization_required=True)

    def check_money(self, db, project, cycle, authorization):
        r = self.research
        charters = r.latest(db, "charters", project)
        budget = charters[-1]["policy"].get("real_budget") if charters else None
        if not budget or authorization["currency"] != budget["currency"]:
            raise Problem("La constitución requiere un presupuesto monetario aprobado para esta moneda.", 403)
        spent, cycle_spent = 0, 0
        for task in r.latest(db, "tasks", project):
            used = (task.get("reservation") or {}).get("external")
            if not used:
                continue
            if used["id"] == authorization["id"]:
                raise Problem("La autorización de un solo uso ya está reservada.", 409)
            if used.get("calibration") and authorization.get("calibration"):
                raise Problem("TCE-CAL-001 ya tiene una reserva de calibración.", 409)
            if used["currency"] == budget["currency"]:
                actual = (task.get("metering") or {}).get("cost_micros")
                debit = used["ceiling_micros"] if actual is None else actual
                spent += debit
                if cycle and task.get("cycle") == cycle:
                    cycle_spent += debit
        ceiling = authorization["ceiling_micros"]
        if spent + ceiling > budget["project_micros"] or (cycle and cycle_spent + ceiling > budget["cycle_micros"]):
            raise Problem("La reserva supera el presupuesto monetario vigente.", 409)

    def check_task_budget(self, db, project, pending=None):
        charters = self.research.latest(db, "charters", project)
        policy = charters[-1]["policy"] if charters else {}
        limit = policy.get("max_project_tasks", 30)
        tasks = [item for item in self.research.latest(db, "tasks", project)
                 if item.get("request") and not (item["state"] == "cancelled" and item["attempts"] == 0)]
        if pending is None:
            over_limit = len(tasks) >= limit
        else:
            started = sum(task["attempts"] > 0 for task in tasks)
            unstarted = sorted((task for task in tasks if not task["attempts"]),
                               key=lambda task: (task["date"], task["id"]))
            remaining = max(0, limit - started)
            over_limit = (sum(item["attempts"] for item in tasks) >= limit * self.max_attempts
                          or (pending["attempts"] == 0 and pending["id"] not in {task["id"] for task in unstarted[:remaining]}))
        if over_limit:
            raise Problem("Se alcanzó el presupuesto de tareas o intentos del proyecto.", 409)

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
            raw = (self.cognitive.execute(request, context, reservation) if request else
                   self.adapter.propose(task["agent"], subject, reservation["context"]))
        except Problem:
            if (reservation.get("external") or {}).get("calibration"):
                raw = ProviderResult({}, response=dict(state="local_rejected", reason="guard_rejected_before_submit"),
                                     observation=dict(sent_at=None))
                error = None
            else:
                raw, error = None, "provider_error"
        except Exception:
            raw, error = None, "provider_error"
        else:
            error = None
        with r.transaction() as db:
            if not reservation.get("external"):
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
        if task.get("cycle"):
            cycle = r.get(db, "cycles", project, task["cycle"])
            if cycle["state"] != "cognitive_queued" or cycle["task"] != ident:
                raise Problem("El ciclo no habilita la ejecución de esta tarea.", 409)
        if task.get("request"):
            self.check_task_budget(db, project, task)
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
        external = None
        provenance = None
        if task.get("grant"):
            r.access(db, project, actor, "govern")
            if actor != task["request"]["authorized_by"]:
                raise Problem("La reserva real requiere la identidad que autorizó el contexto.", 403)
            context = self.cognitive.context(db, task["request"])
            external = self.adapter.authorize(task["request"], context, task["grant"])
            provenance = self.adapter.provenance(task["request"], context)
            self.check_money(db, project, task.get("cycle"), external)
        elif isinstance(self.adapter, GuardedProvider):
            raise Problem("La ejecución real requiere una solicitud TCE autorizada.", 403)
        task.update(state="running", attempts=task["attempts"] + 1, error=None, reservation=reservation(
            now, self.lease, create_event=(bool(task.get("cycle")) or create_event)
            and not (external or {}).get("calibration"),
            provider=self.provider, model=self.model, mode=self.mode, execution_origin=self.execution_origin,
            execution_scope=getattr(getattr(self.adapter, "transport", None), "execution_scope", "scientific"),
            contract_version=2 if task.get("request") else 1,
            external=external, request_provenance=provenance,
            context=task["request"]["context"] if task.get("request") else r.references(db, project, [subject])))
        r.audit(db, project, actor, "agent.reserved", task=ident, run=task["reservation"]["run_id"])
        return r.put(db, "tasks", project, actor, task, ident, task["version"] + 1), subject

    def current_authorization(self, db, project, task):
        request = task.get("request")
        if not request:
            return True
        if task.get("grant") and not isinstance(self.adapter, GuardedProvider):
            return False
        if self.mode != "simulation" and (not isinstance(self.adapter, GuardedProvider) or not task.get("grant")):
            return False
        if task.get("cycle"):
            cycle = self.research.get(db, "cycles", project, task["cycle"])
            plan = cycle.get("plan")
            if (cycle["state"] != "cognitive_queued" or cycle["task"] != task["id"]
                    or (plan and task.get("plan_version") != plan["version"])
                    or not planning.fresh(self.research, db, project, plan)):
                return False
        if "charter_version" not in request:
            return True
        charters = self.research.latest(db, "charters", project)
        version = charters[-1]["version"] if charters else None
        try:
            self.research.access(db, project, request["authorized_by"], "govern" if task.get("grant") else "execute")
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
        if reservation.get("run_id") != run_id:
            return task
        external = reservation.get("external")
        calibration = (external or {}).get("calibration")
        if task["state"] != "running":
            if (calibration and task.get("error") == "lease_expired" and raw is not None
                    and "calibration_evidence" not in task):
                from tce_calibration import observation_record

                task["metering"] = receipt(raw, external)
                task["calibration_evidence"] = observation_record(task, raw, "lease_expired", False)
                return r.put(db, "tasks", project, actor, task, ident, task["version"] + 1)
            return task
        if external:
            metering = receipt(raw, external)
            task["metering"] = metering
            response = metering["response"] or {}
            if response and response.get("state") != "structured_output":
                error = error or response["state"]
            if not metering["accepted"]:
                error = error or "unverified_or_over_budget"
        if not self.current_authorization(db, project, task):
            task.update(state="review_required", error="authorization_changed")
            if calibration:
                from tce_calibration import observation_record

                task["calibration_evidence"] = observation_record(task, raw, task["error"], False)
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
            execution_origin = reservation.get("execution_origin", self.execution_origin)
            if reservation["create_event"] and execution_origin in {"simulation", "external_provider"}:
                for proposal in output["proposed_knowledge_events"]:
                    event = r.event(db, project, f"agent:{agent}", dict(
                        proposal, origin=reservation["mode"], operation=run_id))
                    events.append(event["id"])
            run = r.put(db, "runs", project, f"agent:{agent}", dict(
                **output, run_id=run_id, agent_id=agent, task_id=ident, project_id=project,
                mode=reservation["mode"], provider=reservation["provider"], model=reservation["model"],
                execution_origin=execution_origin,
                execution_scope=reservation.get("execution_scope", "scientific"),
                contract_version=reservation["contract_version"], context=reservation["context"],
                operation=request["operation"] if request else None,
                operation_version=request["operation_version"] if request else None,
                instruction_version=(reservation.get("request_provenance") or {}).get("instruction_version", 1),
                usage=usage, cost=0 if reservation["mode"] == "simulation" else cost,
                cycle=task.get("cycle"), events=events, external=external,
                metering=task.get("metering"),
                request_provenance=reservation.get("request_provenance"),
                supplied_context=dict(refs=reservation["context"], digest=external["digest"] if external else None)), ident)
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
        if calibration:
            from tce_calibration import observation_record

            task["calibration_evidence"] = observation_record(task, raw, task.get("error"), True)
        updated = r.put(db, "tasks", project, actor, task, ident, task["version"] + 1)
        self.adaptive.record_task(db, project, actor, updated, run)
        return run if run else updated
