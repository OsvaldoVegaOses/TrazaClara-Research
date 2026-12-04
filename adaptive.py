from evidence import mapping, options
from research import Problem, notes, required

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
        questions = r.references(db, project, data.get("questions", []))
        if not questions or any(ref["kind"] != "question" for ref in questions):
            raise Problem("Seleccione preguntas versionadas para la constitución.")
        return r.put(db, "charters", project, actor, dict(
            purpose=required(data.get("purpose")), questions=questions,
            epistemology=required(data.get("epistemology")), methodology=required(data.get("methodology")),
            scope=required(data.get("scope")), ethics=required(data.get("ethics")),
            restrictions=notes(data.get("restrictions", [])), review=required(data.get("review")),
            reason=required(data.get("reason")), policy=dict(level=level, catalogs=search),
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
            frontier=frontier, state="awaiting_review" if selected else "abstained"))
        r.audit(db, project, actor, "adaptive_cycle.diagnosed", cycle=result["id"], state=result["state"])
        return result

    def frontier(self, trigger, questions, fragments, controversies):
        def key(ref):
            return ref["id"], ref["version"]

        supported = {key(ref) for fragment in fragments if fragment["provenance"] == "external_verified"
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
                or cycle["state"] not in {"awaiting_sources", "awaiting_passages", "abstained"}
                or not cycle.get("search")):
            raise Problem("Seleccione un ciclo vigente con búsqueda registrada.", 409)
        search = r.get(db, "bibliography", project, cycle["search"])
        registered = {item["source"]["id"] for item in search.get("registrations", [])}
        refs = r.references(db, project, data.get("passages", []))
        if any(ref["kind"] != "fragment" or ref["provenance"] != "external_verified" or ref["simulation"] or not any(
            source["id"] in registered and source["kind"] == "source"
            for source in r.get(db, "objects", project, ref["id"], ref["version"])["refs"]
        ) for ref in refs):
            raise Problem("Seleccione pasajes verificados de fuentes registradas para este ciclo.")
        if search.get("mode") != "real":
            state, reason = "abstained", "La búsqueda carece de procedencia de catálogo real."
        elif not refs:
            state, reason = "abstained", "Faltan pasajes consultados. Las fichas carecen de alcance probatorio."
        else:
            state, reason = "awaiting_analysis", "Hay pasajes trazables pendientes de análisis y contraste."
        result = r.put(db, "cycles", project, actor, dict(cycle, state=state, reason=reason, passages=refs),
                       ident, cycle["version"] + 1)
        r.audit(db, project, actor, "adaptive_cycle.sources_assessed", cycle=ident, state=state)
        return result
