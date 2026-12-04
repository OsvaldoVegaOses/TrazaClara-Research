from evidence import mapping, options
from operations import Operations
from research import Problem, notes, required


COGNITIVE_OPERATIONS = {"OP01", "OP05"}


class Adaptive:
    def __init__(self, research):
        self.r = research

    def charter(self, db, project, actor, data):
        r = self.r
        r.access(db, project, actor, "govern")
        history = r.rows(db, "charters", project)
        version = history[-1]["version"] if history else 0
        if data.get("version", 0) != version:
            raise Problem("La constitución cambió.", 409)
        policy = mapping(data.get("policy", {}))
        level = options([policy.get("level", "AU0")], {"AU0", "AU1"})[0]
        search = options(policy.get("catalogs", []), {"crossref", "openalex"})
        operations = options(policy.get("operations", sorted(COGNITIVE_OPERATIONS)), COGNITIVE_OPERATIONS)
        limit = policy.get("max_tasks", 1)
        if type(limit) is not int or not 0 <= limit <= 5:
            raise Problem("El presupuesto admite entre cero y cinco tareas cognitivas por ciclo.")
        questions = r.references(db, project, data.get("questions", []))
        if not questions or any(ref["kind"] != "question" for ref in questions):
            raise Problem("Seleccione preguntas versionadas para la constitución.")
        return r.put(db, "charters", project, actor, dict(
            purpose=required(data.get("purpose")), questions=questions,
            epistemology=required(data.get("epistemology")), methodology=required(data.get("methodology")),
            scope=required(data.get("scope")), ethics=required(data.get("ethics")),
            restrictions=notes(data.get("restrictions", [])), review=required(data.get("review")),
            reason=required(data.get("reason")), policy=dict(level=level, catalogs=search, operations=operations, max_tasks=limit),
        ), project, version + 1)

    def diagnose(self, db, project, actor, data):
        r = self.r
        r.access(db, project, actor, "execute")
        charters = r.rows(db, "charters", project)
        charter = charters[-1] if charters else None
        trigger = r.references(db, project, [data.get("trigger")])[0]
        if trigger["kind"] not in {"reflection", "source", "question"}:
            raise Problem("Seleccione una reflexión, fuente o pregunta.")
        objects = r.latest(db, "objects", project)
        events = r.latest(db, "events", project)
        status = r.object_status(objects, events, r.latest(db, "links", project))

        def refs(rows):
            return [dict(id=row["id"], version=row["version"]) for row in rows]

        questions = charter["questions"] if charter else []
        fragments = [row for row in objects if row["kind"] == "fragment"]
        controversies = [row for row in status if row["contested"] and row["status"] != "superseded"]
        pending = [row for row in events if row["state"] in {"proposed", "in_review"}]
        state = dict(charter=charter["version"] if charter else None, questions=questions,
                     objects=refs(objects), events=refs(events), controversies=refs(controversies),
                     pending=refs(pending), fragments=refs(fragments),
                     operations=refs(r.latest(db, "operations", project)),
                     epistemic_profiles=refs(r.latest(db, "epistemic", project)))
        for previous in r.latest(db, "cycles", project):
            if previous["trigger"] == trigger and previous["snapshot"] == state:
                return previous
        frontier, candidates = self.frontier(trigger, questions, fragments, controversies)
        selected, reason = self.select(charter, candidates)
        result = r.put(db, "cycles", project, actor, dict(
            trigger=trigger, snapshot=state, candidates=candidates, selected=selected, reason=reason,
            history=[], budget=dict(max_tasks=charter["policy"].get("max_tasks", 1) if charter else 0),
            frontier=frontier, state="awaiting_review" if selected else "abstained"))
        r.audit(db, project, actor, "adaptive_cycle.diagnosed", cycle=result["id"], state=result["state"])
        return result

    def frontier(self, trigger, questions, fragments, controversies):
        def key(ref):
            return ref["id"], ref["version"]

        supported = {key(ref) for fragment in fragments if fragment.get("documentary")
                     and fragment["provenance"] == "external_verified"
                     and not fragment.get("simulation_in_foundation") for ref in fragment["refs"]}
        gaps = [question for question in questions if key(question) not in supported]
        central = next((question for question in gaps if key(question) == key(trigger)), None)
        candidates = []
        if controversies:
            candidates.append(dict(kind="contrast", relevance="directa", risk="requiere revisión", priority=20,
                                   targets=[dict(id=row["id"], version=row["version"]) for row in controversies],
                                   reason="Hay afirmaciones vigentes con relaciones de contradicción."))
        if gaps:
            candidates.append(dict(kind="bibliography", relevance="directa", risk="envío de consulta pública",
                                   priority=30 if central else 15, targets=gaps,
                                   reason="Hay preguntas de la constitución sin pasajes consultados vinculados."))
        covered = [question for question in questions if key(question) in supported]
        if covered:
            candidates.append(dict(kind="inspect", relevance="directa", risk="lectura", priority=10, targets=covered,
                                   reason="Hay pasajes registrados que el investigador puede contrastar."))
        frontier = [dict(kind=item["kind"], reason=item["reason"], object=target)
                    for item in candidates for target in item["targets"]]
        return frontier, candidates

    def select(self, charter, candidates):
        if not charter or charter["policy"]["level"] == "AU0":
            return None, "La constitución vigente no habilita recomendaciones."
        permitted = [item for item in candidates
                     if item["kind"] != "bibliography" or charter["policy"]["catalogs"]]
        if permitted:
            selected = max(permitted, key=lambda item: item["priority"])
            return selected, selected["reason"]
        if candidates:
            return None, "La constitución no autoriza catálogos."
        return None, "El estado no ofrece una operación justificada."

    def assess_sources(self, db, project, actor, ident, data):
        r = self.r
        r.access(db, project, actor, "execute")
        cycle = r.get(db, "cycles", project, ident)
        charters = r.latest(db, "charters", project)
        if (data.get("version") != cycle["version"] or not charters
                or cycle["snapshot"]["charter"] != charters[-1]["version"]
                or cycle["state"] not in {"awaiting_review", "awaiting_sources", "awaiting_passages", "abstained"}
                or (cycle.get("selected") or {}).get("kind") not in {"bibliography", "inspect"}):
            raise Problem("Seleccione un ciclo vigente con evaluación documental pendiente.", 409)
        search = r.get(db, "bibliography", project, cycle["search"]) if cycle.get("search") else {}
        registered = {(item["source"]["id"], item["source"]["version"]) for item in search.get("registrations", [])}
        refs = r.references(db, project, data.get("passages", []))
        targets = cycle["selected"].get("targets") or cycle["snapshot"]["questions"]
        target = next((ref for ref in targets if ref["id"] == data.get("question")), None)
        if refs and not target:
            if len(targets) != 1 or data.get("question"):
                raise Problem("Seleccione la pregunta versionada que se analizará.")
            target = targets[0]
        question = (target["id"], target["version"]) if target else None
        if len(refs) > 11 or any(not self.usable_passage(db, project, ref, registered, question) for ref in refs):
            raise Problem("Seleccione pasajes consultados con procedencia verificable.")
        if search.get("mode") != "real" and not refs:
            state, reason = "abstained", "La búsqueda carece de procedencia de catálogo real."
        elif not refs:
            state, reason = "abstained", "Faltan pasajes consultados. Las fichas carecen de alcance probatorio."
        else:
            state, reason = "awaiting_analysis", "Hay pasajes trazables pendientes de análisis y contraste."
        purpose = required(data.get("purpose")) if refs else None
        candidates = self.cognitive_candidates(db, project, target, charters[-1], refs, purpose) if refs else []
        if refs and not candidates:
            state, reason = "abstained", "La constitución o el perfil metodológico carecen de una operación habilitada."
        result = r.put(db, "cycles", project, actor, dict(
            cycle, state=state, reason=reason, passages=refs, purpose=purpose, analysis_candidates=candidates),
                       ident, cycle["version"] + 1)
        r.audit(db, project, actor, "adaptive_cycle.sources_assessed", cycle=ident, state=state)
        return result

    def usable_passage(self, db, project, ref, registered, question):
        if ref["kind"] != "fragment" or ref["provenance"] != "external_verified" or ref["simulation"]:
            return False
        fragment = self.r.get(db, "objects", project, ref["id"], ref["version"])
        return fragment.get("documentary", {}).get("level") in {"abstract", "full_text"} and any(
            (source["id"], source["version"]) in registered or (source["id"], source["version"]) == question
            for source in fragment["refs"])

    def cognitive_candidates(self, db, project, target, charter, refs, purpose):
        allowed = set(charter["policy"].get("operations", COGNITIVE_OPERATIONS)) & Operations(self.r).enabled(db, project)
        return [dict(operation=code, subject=target, inputs=refs,
                     objective=purpose, reason=reason) for code, reason in
                (("OP01", "Examinar y delimitar la pregunta a la luz de los pasajes."),
                 ("OP05", "Examinar distinciones conceptuales formulables desde los pasajes."))
                if code in allowed]

    def current(self, db, project, ident, version):
        cycle = self.r.get(db, "cycles", project, ident)
        charters = self.r.latest(db, "charters", project)
        policy = charters[-1] if charters else None
        if cycle["version"] != version or not policy or cycle["snapshot"]["charter"] != policy["version"]:
            raise Problem("El ciclo o su autorización cambió. Consulte la versión vigente.", 409)
        return cycle, policy["policy"]

    def queue_cognitive(self, db, project, actor, ident, data, orchestrator):
        r = self.r
        r.access(db, project, actor, "execute")
        cycle, policy = self.current(db, project, ident, data.get("version"))
        history = cycle.get("history", [])
        if cycle["state"] != "awaiting_analysis" or len(history) >= policy.get("max_tasks", 1):
            raise Problem("El ciclo está detenido o agotó su presupuesto de operaciones.", 409)
        if data.get("mode") != "simulation":
            raise Problem("Autorice expresamente el modo simulado para esta preparación.", 403)
        candidate = next((item for item in cycle.get("analysis_candidates", [])
                          if item["operation"] == data.get("operation")), None)
        if not candidate or any(row["candidate"] == candidate for row in history):
            raise Problem("Seleccione una operación candidata pendiente.", 409)
        reason = required(data.get("reason"))
        task = orchestrator.select_cognitive(db, project, actor, candidate, cycle=cycle["id"])
        entry = dict(candidate=candidate, task=task["id"], mode="simulation", reason=reason)
        result = r.put(db, "cycles", project, actor, dict(
            cycle, state="cognitive_queued", selected_analysis=candidate, task=task["id"],
            history=[*history, entry], reason=reason), ident, cycle["version"] + 1)
        r.audit(db, project, actor, "adaptive_cycle.cognitive_queued", cycle=ident, task=task["id"])
        return result

    def record_task(self, db, project, actor, task, run):
        if not task.get("cycle"):
            return
        if not run and task["state"] not in {"failed", "review_required"}:
            return
        r = self.r
        cycle = r.get(db, "cycles", project, task["cycle"])
        history = cycle["history"]
        outcome = dict(state=task["state"], run=run["id"] if run else None, events=run["events"] if run else [])
        r.put(db, "cycles", project, actor, dict(
            cycle, state="awaiting_human_review", reason="Revise el resultado de la operación.",
            history=[*history[:-1], dict(history[-1], outcome=outcome)]), cycle["id"], cycle["version"] + 1)

    def decide(self, db, project, actor, ident, data):
        r = self.r
        r.access(db, project, actor, "review")
        cycle, policy = self.current(db, project, ident, data.get("version"))
        action, reason = required(data.get("action")), required(data.get("reason"))
        history = cycle.get("history", [])
        if cycle["state"] == "awaiting_human_review":
            outcome = history[-1]["outcome"]
            if any(r.get(db, "events", project, event)["state"] not in
                   {"incorporated", "rejected", "reformulation", "superseded"} for event in outcome["events"]):
                raise Problem("Resuelva antes las propuestas epistemológicas pendientes.", 409)
        if action == "stop" and cycle["state"] == "cognitive_queued":
            task = r.get(db, "tasks", project, cycle["task"])
            if task["state"] not in {"queued", "retry"}:
                raise Problem("Espere a que termine el intento reservado.", 409)
            r.put(db, "tasks", project, actor, dict(task, state="cancelled"), task["id"], task["version"] + 1)
            history = [*history[:-1], dict(history[-1], outcome=dict(state="cancelled", run=None, events=[]))]
            state = "stopped"
        elif action == "stop" and cycle["state"] in {"awaiting_analysis", "awaiting_human_review", "abstained"}:
            state = "stopped"
        elif action == "reopen" and cycle["state"] in {"awaiting_human_review", "stopped"}:
            pending = [item for item in cycle.get("analysis_candidates", [])
                       if all(row["candidate"] != item for row in history)]
            if not pending or len(history) >= policy.get("max_tasks", 1):
                raise Problem("El ciclo carece de una alternativa dentro del presupuesto vigente.", 409)
            state = "awaiting_analysis"
        else:
            raise Problem("La decisión no es aplicable al estado del ciclo.", 409)
        result = r.put(db, "cycles", project, actor, dict(
            cycle, state=state, reason=reason, history=history, decision=dict(action=action, actor=actor, reason=reason)),
            ident, cycle["version"] + 1)
        r.audit(db, project, actor, "adaptive_cycle.human_decision", cycle=ident, action=action, reason=reason)
        return result
