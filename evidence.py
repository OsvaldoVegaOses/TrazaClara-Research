from research import Problem, notes, required

LEVELS = set("event experience actor_interpretation research_record analytical_interpretation theoretical_construction scientific_claim normative_judgment".split())
NATURES = set("observational testimonial discursive documentary statistical material_territorial bibliographic theoretical_argumentative".split())
EMPIRICAL_NATURES = NATURES - {"bibliographic", "theoretical_argumentative"}
EMPIRICAL_LEVELS = {"event", "experience", "actor_interpretation", "research_record"}
FUNCTIONS = set("descriptive interpretive contextual corroborative explanatory contradictory problematizing".split())
DIMENSIONS = set("descriptive interpretive theoretical generalization normative causal".split())
MODALITIES = {"TR01", "TR02", "TR03", "TR04"}
RESULTS = set("convergence complementarity divergence contextual_specificity conceptual_emergence indeterminacy incommensurability".split())
PARTICIPATION = {"human_researchers", "agent_contrast", "model_diversification", "hybrid", "human_review"}
PROFILE_FIELDS = {"author", "producer", "method", "instrument", "context", "date", "period",
                  "unit", "territorial_scale", "social_scale", "mediations"}


def mapping(value):
    if not isinstance(value, dict):
        raise Problem("Se requiere un objeto.")
    return value


def options(values, allowed, *, needed=False):
    selected = notes(values)
    if (needed and not selected) or any(value not in allowed for value in selected):
        raise Problem("Clasificación inválida.")
    return list(dict.fromkeys(selected))


def classification(r, db, project, value):
    data = mapping(value)
    origin = mapping(data.get("provenance", {}))
    level = data.get("level")
    if level is not None:
        level = options([level], LEVELS)[0]
    basis = origin.get("basis")
    if basis is not None:
        basis = options([basis], {"primary", "secondary"})[0]
    return dict(level=level, natures=options(data.get("natures", []), NATURES),
                provenance=dict({key: required(origin[key]) for key in PROFILE_FIELDS if key in origin},
                                basis=basis,
                                dependencies=r.references(db, project, origin.get("dependencies", [])),
                                limitations=notes(origin.get("limitations", []))))


def relationship(r, db, project, value, left, right):
    from epistemic import scope

    data = mapping(value)
    if right["kind"] not in {"claim", "hypothesis"}:
        raise Problem("Una relación de evidencia debe apuntar a una afirmación o hipótesis.")
    evidential_basis = options(data.get("basis", []), {"empirical", "theoretical", "mixed", "undetermined"}, needed=True)
    item = r.get(db, "objects", project, left["id"], left["version"])
    natures = set(item.get("classification", {}).get("natures", []))
    if any(b in {"empirical", "mixed"} for b in evidential_basis):
        if left["simulation"]:
            raise Problem("Una producción simulada carece de valor como evidencia empírica.")
        if (item["kind"] not in {"reflection", "fragment", "observation"}
                or item.get("classification", {}).get("level") not in EMPIRICAL_LEVELS
                or not natures.intersection(EMPIRICAL_NATURES)):
            raise Problem("Identifique un registro empírico clasificado y su alcance, o declare una base indeterminada.")
    return dict(functions=options(data.get("functions", []), FUNCTIONS, needed=True),
                basis=evidential_basis, justification=required(data.get("justification")),
                method=required(data.get("method")), scope=required(data.get("scope")),
                scope_dimensions=scope(data.get("scope_dimensions", {})),
                limitations=notes(data.get("limitations", [])),
                dependencies=r.references(db, project, data.get("dependencies", [])),
                counterevidence=r.references(db, project, data.get("counterevidence", [])))


class Evidence:
    def __init__(self, research):
        self.research = research

    def profile(self, db, project, actor, data):
        from operations import CATALOG, CONTRACTS

        r = self.research
        try:
            previous = r.get(db, "profiles", project, project)
        except Problem:
            previous = None
        version = previous["version"] if previous else 0
        if data.get("version", 0) != version:
            raise Problem("El perfil cambió.", 409)
        dimensions = options(data.get("dimensions", sorted(DIMENSIONS)), DIMENSIONS, needed=True)
        result = r.put(db, "profiles", project, actor, dict(
            epistemologies=notes(data.get("epistemologies", [])),
            methodologies=notes(data.get("methodologies", [])), dimensions=dimensions,
            operations=options(data.get("operations", (previous or {}).get("operations", list(CONTRACTS))),
                               set(CONTRACTS)),
            operational_definitions={code: required(definition) for code, definition in
                                     mapping(data.get("operational_definitions",
                                                      (previous or {}).get("operational_definitions", {}))).items()
                                     if code in CATALOG}), project, version + 1)
        r.audit(db, project, actor, "epistemology.configured", version=result["version"])
        return result

    def assess(self, db, project, actor, data, ident=None):
        r = self.research
        if ident:
            previous = r.get(db, "assessments", project, ident)
            if data.get("version") != previous["version"] or previous["state"] != "requested":
                raise Problem("Versión o estado de evaluación incompatible.", 409)
            submitted = mapping(data.get("dimensions"))
            if set(submitted) != set(previous["dimensions"]):
                raise Problem("Documente cada dimensión, incluso las no aplicables.")
            dimensions = {}
            for key, entry in submitted.items():
                entry = mapping(entry)
                dimensions[key] = dict(
                    status=options([entry.get("status")], {"assessed", "not_applicable", "undetermined"})[0],
                    justification=required(entry.get("justification")))
            result = r.put(db, "assessments", project, actor, dict(
                previous, dimensions=dimensions, state="recorded",
                integrity=required(data.get("integrity")), fidelity=required(data.get("fidelity")),
                empirical_grounding=required(data.get("empirical_grounding"))), ident, previous["version"] + 1)
            r.audit(db, project, actor, "validity.assessment_recorded", assessment=ident)
            return result
        claim = r.references(db, project, [data.get("claim")])[0]
        if claim["kind"] != "claim":
            raise Problem("Seleccione una afirmación.")
        profiles = r.rows(db, "profiles", project)
        dimensions = profiles[-1]["dimensions"] if profiles else sorted(DIMENSIONS)
        result = r.put(db, "assessments", project, actor, dict(
            claim=claim, state="requested", dimensions=dimensions,
            profile_version=profiles[-1]["version"] if profiles else None))
        r.audit(db, project, actor, "validity.assessment_requested", assessment=result["id"])
        return result

    def source_groups(self, db, project, inputs, dependencies):
        r = self.research

        def key(ref):
            return ref["id"], ref["version"]

        edges = {}
        for dependency in dependencies:
            edges.setdefault(key(dependency["input"]), []).append(dependency["origin"])

        def roots(ref, path):
            ident = key(ref)
            if ident in path:
                raise Problem("Las dependencias entre insumos forman un ciclo.")
            if len(path) >= 50:
                raise Problem("La cadena de dependencias excede el límite.")
            item = r.get(db, "objects", project, *ident)
            parents = item.get("classification", {}).get("provenance", {}).get("dependencies", [])
            parents = parents + edges.get(ident, [])
            if item["kind"] == "fragment":
                parents += [origin for origin in item["refs"] if origin["kind"] == "source"]
            if not parents:
                return {ref["id"]}
            return set().union(*(roots(parent, path | {ident}) for parent in parents))

        groups = []
        for ref in inputs:
            group = {"inputs": [ref], "roots": roots(ref, set())}
            disjoint = []
            for previous in groups:
                if group["roots"] & previous["roots"]:
                    group["roots"].update(previous["roots"])
                    group["inputs"].extend(previous["inputs"])
                else:
                    disjoint.append(previous)
            groups = disjoint + [group]
        return [dict(inputs=g["inputs"], roots=sorted(g["roots"]),
                     independence="shared_origin" if len(g["inputs"]) > 1 else "unverified") for g in groups]

    def propose(self, db, project, actor, data):
        r = self.research
        subject = r.references(db, project, [data.get("subject")])[0]
        if subject["kind"] not in {"question", "claim", "observation", "concept"}:
            raise Problem("Seleccione pregunta, afirmación o fenómeno.")
        modalities = options(data.get("modalities", []), MODALITIES, needed=True)
        inputs = []
        for entry in data.get("inputs", []) if isinstance(data.get("inputs"), list) else []:
            entry = mapping(entry)
            ref = r.references(db, project, [entry.get("ref")])[0]
            inputs.append(dict(ref=ref, method=required(entry.get("method")),
                               scale=required(entry.get("scale")), unit=required(entry.get("unit"))))
        if not 2 <= len(inputs) <= 30:
            raise Problem("Registre entre dos y treinta insumos para el contraste.")
        refs = [entry["ref"] for entry in inputs]
        if len({(ref["id"], ref["version"]) for ref in refs}) != len(refs):
            raise Problem("Los insumos deben apuntar a versiones distintas.")
        dependencies = []
        if not isinstance(data.get("dependencies", []), list):
            raise Problem("Declare las dependencias como lista.")
        for entry in data.get("dependencies", []):
            entry = mapping(entry)
            dependent, origin = r.references(db, project, [entry.get("input"), entry.get("origin")])
            if dependent not in refs:
                raise Problem("La dependencia debe partir de un insumo del caso.")
            dependencies.append(dict(input=dependent, origin=origin, reason=required(entry.get("reason"))))
        groups = self.source_groups(db, project, refs, dependencies)
        mode = options([data.get("participation")], PARTICIPATION)[0]
        participants = []
        if not isinstance(data.get("participants"), list):
            raise Problem("Registre los participantes.")
        for entry in data["participants"]:
            entry = mapping(entry)
            kind = options([entry.get("kind")], {"human", "agent"})[0]
            participant = dict(kind=kind, name=required(entry.get("name")))
            if kind == "agent":
                participant.update(model=required(entry.get("model")), context=required(entry.get("context")))
            participants.append(participant)
        human_count = len({p["name"] for p in participants if p["kind"] == "human"})
        models = {p["model"] for p in participants if p["kind"] == "agent"}
        if not participants or (
            mode == "human_researchers" and (human_count < 2 or models)
            or mode == "human_review" and (human_count != 1 or models)
            or mode in {"agent_contrast", "model_diversification"} and (human_count or not models)
            or mode == "model_diversification" and len(models) < 2
            or mode == "hybrid" and (not human_count or not models)
            or "TR02" in modalities and human_count < 2
        ):
            raise Problem("La modalidad y los participantes son incompatibles.")
        methods = notes(data.get("methods", []))
        frameworks = notes(data.get("frameworks", []))
        if "TR03" in modalities and len(set(frameworks)) < 2:
            raise Problem("El contraste teórico requiere dos marcos distintos.")
        if "TR04" in modalities and len({entry["method"] for entry in inputs}) < 2:
            raise Problem("El contraste metodológico requiere métodos distintos documentados.")
        result = r.put(db, "triangulations", project, actor, dict(
            state="proposed", subject=subject, modalities=modalities, purpose=required(data.get("purpose")),
            justification=required(data.get("justification")), inputs=inputs, methods=methods,
            frameworks=frameworks, participants=participants, participation=mode,
            dependencies=dependencies, source_groups=groups,
            criteria=required(data.get("criteria")), limitations=notes(data.get("limitations", [])),
            results=[], decisions=[], operations=[]))
        r.audit(db, project, actor, "triangulation.proposed", case=result["id"])
        if dependencies or any(group["independence"] == "shared_origin" for group in groups):
            r.audit(db, project, actor, "source.dependency_detected", case=result["id"])
        return result

    def transition(self, db, project, actor, ident, data):
        r = self.research
        if actor.startswith("agent:"):
            raise Problem("La decisión requiere una identidad humana.", 403)
        case = r.get(db, "triangulations", project, ident)
        if case["version"] != data.get("version"):
            raise Problem("El caso cambió.", 409)
        action = required(data.get("action"))
        reason = required(data.get("reason"))
        transitions = {("proposed", "approve"): "approved", ("proposed", "abstain"): "not_pertinent",
                       ("approved", "complete"): "pending_review", ("pending_review", "accept"): "reviewed",
                       ("pending_review", "reject"): "rejected", ("pending_review", "revise"): "approved"}
        state = transitions.get((case["state"], action))
        if state is None:
            raise Problem("Transición de triangulación inválida.", 409)
        if action == "complete":
            raw = data.get("results")
            if not isinstance(raw, list) or not 1 <= len(raw) <= 30:
                raise Problem("Registre de uno a treinta resultados.")
            case["results"] = [dict(type=options([mapping(entry).get("type")], RESULTS)[0],
                                    description=required(entry.get("description"))) for entry in raw]
            r.audit(db, project, actor, "triangulation.completed", case=ident)
            if any(entry["type"] == "divergence" for entry in case["results"]):
                r.audit(db, project, actor, "interpretation.divergence_detected", case=ident)
            if case["subject"]["kind"] == "claim":
                r.audit(db, project, actor, "claim.review_required", case=ident, claim=case["subject"]["id"])
        elif action == "approve":
            r.audit(db, project, actor, "triangulation.approved", case=ident)
        elif action == "abstain":
            r.audit(db, project, actor, "orchestrator.abstained", case=ident, reason=reason)
        decision = r.put(db, "decisions", project, actor, dict(
            case=ident, action=action, reason=reason, evaluated=case["version"]))
        case["decisions"].append(decision["id"])
        case["state"] = state
        return r.put(db, "triangulations", project, actor, case, ident, case["version"] + 1)

    def derive(self, db, project, actor, ident, data):
        r = self.research
        case = r.get(db, "triangulations", project, ident)
        if case["version"] != data.get("version") or case["state"] not in {"pending_review", "reviewed"}:
            raise Problem("Seleccione la versión vigente de un caso con resultados.", 409)
        position = data.get("result")
        if type(position) is not int or not 0 <= position < len(case["results"]):
            raise Problem("Seleccione el resultado de origen.")
        proposal = mapping(data.get("proposal"))
        event = r.event(db, project, actor, dict(
            proposal, origin="triangulation", refs=[entry["ref"] for entry in case["inputs"]],
            operation=dict(case=ident, version=case["version"], result=position)))
        case["operations"].append(dict(event=event["id"], case_version=case["version"], result=position))
        r.put(db, "triangulations", project, actor, case, ident, case["version"] + 1)
        return event
