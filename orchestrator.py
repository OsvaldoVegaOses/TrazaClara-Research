from evidence import mapping, options
from research import ADVANCES, KINDS, ORIGINAL, RELATIONS, Problem, new_id, notes, required
from operations import AGENT_OPERATIONS, Operations

AGENTS = {
    "librarian": ("source", "Identificar datos bibliográficos faltantes."),
    "analyst": ("reflection", "Delimitar una pregunta a partir de la reflexión."),
    "methodologist": ("hypothesis", "Precisar las condiciones de contraste."),
    "contradictor": ("controversy", "Examinar hipótesis alternativas y contraevidencias."),
    "auditor": ("claim", "Comprobar la trazabilidad de las referencias."),
}


class Simulation:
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


class ResearchOrchestrator:
    def __init__(self, research, adapter=None):
        self.research = research
        self.adapter = adapter or Simulation()

    def recommend_operation(self, db, project, actor, data):
        return Operations(self.research).recommend(db, project, actor, data)

    def on_object_registered(self, db, project, actor, subject):
        if any(kind == subject["kind"] for kind, _ in AGENTS.values()):
            return self.enqueue(db, project, actor, subject)
        return None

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
            model="simulated-v1", instruction_version=1, cost=0,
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
            model="simulated-v1", instruction_version=1, cost=0, source_refs=refs,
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
        state = "queued" if agent and len(subject["text"]) >= 20 and not duplicate else "abstained"
        task = r.put(db, "tasks", project, actor, dict(
            subject=subject["id"], subject_version=subject["version"], agent=agent,
            state=state, attempts=0, dependency=None), ident)
        r.audit(db, project, actor, "orchestrator." + state, task=ident)
        return task

    def run(self, db, project, actor, ident, create_event):
        r = self.research
        task = r.get(db, "tasks", project, ident)
        if task["state"] == "completed":
            return r.get(db, "runs", project, ident)
        if task["state"] not in {"queued", "retry"}:
            return task
        subject = r.get(db, "objects", project, task["subject"], task["subject_version"])
        agent = task["agent"]
        run_id = new_id()
        task["attempts"] += 1
        db.execute("SAVEPOINT agent_result")
        try:
            refs = r.references(db, project, [subject])
            raw = self.adapter.propose(agent, subject, refs)
            output = self.validate_output(db, project, raw)
            proposals = output["proposed_knowledge_events"]
            events = []
            if create_event:
                for proposal in proposals:
                    event = r.event(db, project, f"agent:{agent}", dict(
                        proposal, origin="simulation", operation=run_id))
                    events.append(event["id"])
            run = r.put(db, "runs", project, f"agent:{agent}", dict(
                **output, run_id=run_id, agent_id=agent, task_id=ident, project_id=project,
                mode="simulation", instruction_version=1, model=self.adapter.model, cost=0, events=events), ident)
        except Exception:
            db.execute("ROLLBACK TO agent_result")
            task["state"] = "failed" if task["attempts"] >= 3 else "retry"
            run = None
            r.audit(db, project, actor, "agent.failed", task=ident, attempt=task["attempts"])
        else:
            task["state"] = "completed"
            r.audit(db, project, actor, "agent.completed", task=ident, run=run_id)
        db.execute("RELEASE agent_result")
        updated = r.put(db, "tasks", project, actor, task, ident, task["version"] + 1)
        return run if run else updated

    def validate_output(self, db, project, raw):
        data = mapping(raw)
        if data.get("requires_human_review") is not True:
            raise Problem("La salida del agente requiere revisión humana.")

        def references(items):
            return self.research.references(db, project, items)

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
