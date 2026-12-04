from evidence import mapping, options
from research import Problem, notes, required

UNCERTAINTIES = {
    "ignorance", "statistical", "conceptual_vagueness", "semantic_ambiguity",
    "contradiction", "contingency", "indetermination", "causal_complexity",
}
LEGACY_UNCERTAINTIES = {"empirical", "conceptual", "methodological", "contextual", "causal"}
SCOPE_FIELDS = ("social", "territorial", "temporal")


def key(ref):
    return ref["id"], ref["version"]


def scope(value):
    dimensions = mapping(value)
    return {field: required(dimensions[field]) if dimensions.get(field) else None for field in SCOPE_FIELDS}


def grounding(r, db, project, subject, relationships):
    """Compare reviewed relations within the same methodological scope."""
    groups, pending, used = {}, [], set()
    selected = relationships
    relevant = {link["id"]: link for link in r.latest(db, "links", project)
                if key(link["right"]) == key(subject) and link.get("evidence")}
    if selected is None:
        used.update(relevant)
    for pointer in entries({"relationships": relationships if selected is not None else []}, "relationships"):
        ident, version = required(pointer.get("id")), pointer.get("version")
        if type(version) is not int or version < 1:
            raise Problem("Identifique la versión de la relación epistemológica.")
        link = r.get(db, "links", project, ident)
        if link["version"] != version or key(link["right"]) != key(subject) or not link.get("evidence"):
            raise Problem("Seleccione una relación vigente que fundamente esta versión del objeto.", 409)
        if ident in used:
            continue
        used.add(ident)
    excluded = []
    for ident, link in relevant.items():
        version = link["version"]
        evidence = link["evidence"]
        functions = set(evidence["functions"])
        polarity = None
        if link["kind"] == "supports" and functions & {"interpretive", "corroborative", "explanatory"}:
            polarity = "favorable"
        elif link["kind"] == "contradicts" and "contradictory" in functions:
            polarity = "contrary"
        left = r.references(db, project, [link["left"]])[0]
        pointer = dict(id=ident, version=version, left=left, dependencies=evidence["dependencies"],
                       justification=evidence["justification"])
        if (link["state"] != "accepted" or not polarity or left["simulation"]
                or (evidence["dependencies"] and r.has_simulation(db, project, evidence["dependencies"]))
                or left["provenance"] == "external_pending" or "undetermined" in evidence["basis"]):
            if ident in used:
                pending.append(dict(pointer, review=link["state"], functions=evidence["functions"]))
            continue
        method, scope = evidence["method"], evidence["scope"]
        if ident not in used:
            excluded.append(dict(pointer, polarity=polarity, method=method, scope=scope))
            continue
        basis = tuple(sorted(evidence["basis"]))
        dimensions = evidence.get("scope_dimensions", {})
        comparability = tuple((dimensions.get(field) or "").casefold() for field in SCOPE_FIELDS)
        group = groups.setdefault((method.casefold(), scope.casefold(), basis, comparability), dict(
            method=method, scope=scope, scope_dimensions=dimensions, basis=list(basis), favorable=[], contrary=[]))
        group[polarity].append(pointer)
    for group in groups.values():
        group["stance"] = ("coexisting" if group["favorable"] and group["contrary"] else
                           "favorable" if group["favorable"] else "contrary")
    result = list(groups.values())
    stances = {group["stance"] for group in result}
    status = "none" if not result else next(iter(stances)) if len(stances) == 1 else None
    comparison = "scope_dependent" if status is None else "multiple_scopes" if len(result) > 1 else "within_scope"
    return dict(status=status, comparison=comparison,
                stance=status if status in {"favorable", "contrary", "coexisting"} else "undetermined",
                groups=result, pending=pending, excluded=excluded, selection="all" if selected is None else "explicit",
                coverage="registered_relations" if selected is None else "partial")


def uncertainty(r, db, project, subject, entry):
    from operations import CATALOG

    kind = options([entry.get("kind")], UNCERTAINTIES | LEGACY_UNCERTAINTIES)[0]
    if kind in LEGACY_UNCERTAINTIES:
        return dict(kind=kind, description=required(entry.get("description")), subject=subject, legacy=True)
    affected = r.references(db, project, [entry.get("subject", subject)])[0]
    if key(affected) != key(subject):
        raise Problem("La incertidumbre debe referirse a la versión que se está perfilando.")
    conditions = notes(entry.get("review_conditions"))
    if not conditions:
        raise Problem("Indique al menos una condición de revisión por incertidumbre.")
    return dict(kind=kind, subject=affected, justification=required(entry.get("justification")),
                consequences=required(entry.get("consequences")),
                operations=options(entry.get("operations"), set(CATALOG)),
                review_conditions=conditions)


def observe(r, db, project, actor, data):
    observer = mapping(data.get("observer"))
    kind = options([observer.get("kind")], {"social_actor", "institution", "researcher", "agent"})[0]
    name = required(observer.get("name"))
    observed = r.references(db, project, [data.get("observed")])[0]
    if data.get("id") == observed["id"]:
        raise Problem("Una observación de segundo orden requiere una observación distinta.")
    refs = r.references(db, project, data.get("refs", []))
    distinctions = notes(data.get("distinctions"))
    selection = notes(data.get("selection"))
    if not distinctions or not selection:
        raise Problem("Registre distinciones y aspectos seleccionados.")
    origin = "human_record"
    run_ref = None
    if kind == "agent":
        pointer = mapping(observer.get("run"))
        version = pointer.get("version")
        if type(version) is not int or version < 1:
            raise Problem("Seleccione una ejecución versionada del agente.")
        run = r.get(db, "runs", project, required(pointer.get("id")), version)
        if run["agent_id"] != name or not any(key(ref) == key(observed) for ref in run["source_refs"]):
            raise Problem("La ejecución no corresponde al observador y objeto indicados.")
        origin = run["mode"]
        run_ref = dict(id=run["id"], version=run["version"])
    frame = dict(observer=dict(kind=kind, name=name, run=run_ref), observed=observed,
                 order=2 if observed["kind"] == "observation" else 1,
                 distinctions=distinctions, categories=notes(data.get("categories", [])),
                 context=required(data.get("context")), perspective=required(data.get("perspective")),
                 selection=selection, excluded=notes(data.get("excluded", [])), references=refs,
                 blind_spots=[dict(proposal=text, state="proposed") for text in notes(data.get("blind_spots", []))],
                 limitations=notes(data.get("limitations", [])), origin=origin)
    return r.object(db, project, actor, dict(
        id=data.get("id"), version=data.get("version"), kind="observation", text=data.get("text"),
        refs=[observed, *refs], limitations=frame["limitations"],
        classification=dict(level="analytical_interpretation" if frame["order"] == 2 or kind == "agent" else
                            "actor_interpretation" if kind in {"social_actor", "institution"} else "research_record",
                            natures=["observational"])), observation_frame=frame)


def profile(research, db, project, actor, data):
    subject = research.references(db, project, [data.get("subject")])[0]
    ident = f"{subject['id']}-{subject['version']}"
    prior = next((row for row in research.latest(db, "epistemic", project) if row["id"] == ident), {})
    version = prior.get("version", 0)
    if data.get("version", 0) != version:
        raise Problem("El perfil del objeto cambió.", 409)
    uncertainties = ([uncertainty(research, db, project, subject, entry) for entry in entries(data, "uncertainties")]
                     if "uncertainties" in data else prior.get("uncertainties", []))
    grounds = [] if "grounds" in data else prior.get("grounds", [])
    for entry in entries(data, "grounds"):
        stance = options([entry.get("stance")], {"favorable", "contrary", "coexisting", "undetermined"})[0]
        refs = research.references(db, project, entry.get("refs", []))
        if not refs and stance != "undetermined":
            raise Problem("Identifique las fuentes de la fundamentación.")
        grounds.append(dict(stance=stance, refs=refs, argument=required(entry.get("argument")), origin="human_annotation"))
    selected = data.get("relationships")
    if "relationships" not in data and prior.get("grounding", {}).get("selection") == "explicit":
        old = prior["grounding"]
        pointers = old["pending"] + [ref for group in old["groups"] for polarity in ("favorable", "contrary")
                                    for ref in group[polarity]]
        selected = [research.get(db, "links", project, ref["id"]) for ref in pointers]
    support = grounding(research, db, project, subject, selected)
    sufficiency = prior.get("sufficiency", dict(status="unassessed", reason=None, reviewer=None))
    if "sufficiency" in data:
        decision = mapping(data["sufficiency"])
        status = options([decision.get("status")], {"unassessed", "insufficient", "sufficient"})[0]
        if status == "sufficient" and not any(group["favorable"] for group in support["groups"]):
            raise Problem("Una suficiencia favorable requiere evidencia favorable examinable.")
        if status != "unassessed":
            research.access(db, project, actor, "review")
        sufficiency = dict(status=status, reason=required(decision.get("reason")), reviewer=actor)
    elif prior.get("grounding") != support:
        sufficiency = dict(status="unassessed", reason=None, reviewer=None)
    frame = prior.get("observation_frame")
    if data.get("observation_frame"):
        legacy = mapping(data["observation_frame"])
        frame = dict(observer=required(legacy.get("observer")), position=required(legacy.get("position")),
                     selection=required(legacy.get("selection")), blind_spots=notes(legacy.get("blind_spots", [])))
    observations = research.references(db, project, data.get("observations", prior.get("observations", [])))
    if any(ref["kind"] != "observation" for ref in observations):
        raise Problem("Seleccione observaciones versionadas.")
    obj = research.get(db, "objects", project, subject["id"], subject["version"])
    status = next(item for item in research.object_status(
        research.rows(db, "objects", project), research.latest(db, "events", project),
        research.latest(db, "links", project)) if key(item) == key(subject))
    result = research.put(db, "epistemic", project, actor, dict(
        subject=subject, uncertainties=uncertainties, grounds=grounds, grounding=support,
        operational_status=options([data.get("operational_status", prior.get("operational_status", "open"))],
                                   {"open", "under_review", "paused", "closed"})[0],
        epistemological_status=obj.get("classification", {}).get("level") or obj["kind"],
        scope=scope(data.get("scope", prior.get("scope", {}))),
        perspectives=notes(data.get("perspectives", prior.get("perspectives", []))),
        authorization=dict(status=status["status"], decision=status["incorporation_decision"], event=status["event"]),
        controversies=[dict(id=link["id"], version=link["version"]) for link in research.latest(db, "links", project)
                       if link["kind"] == "contradicts" and link["state"] != "rejected" and key(link["right"]) == key(subject)],
        sufficiency=sufficiency, observation_frame=frame, observations=observations,
        alternatives=notes(data.get("alternatives", prior.get("alternatives", []))),
        review_conditions=notes(data.get("review_conditions", prior.get("review_conditions", []))),
    ), ident, version + 1)
    research.audit(db, project, actor, "epistemic.profile_recorded", subject=subject, version=result["version"])
    return result


def alert_profiles(r, db, project, actor, cause, *, affected=(), link=None):
    for profile in r.latest(db, "epistemic", project):
        support = profile.get("grounding", {})
        groups = support.get("groups", [])
        relations = support.get("pending", []) + [
            ref for group in groups for stance in ("favorable", "contrary") for ref in group[stance]]
        inputs = [ref for ground in profile["grounds"] for ref in ground["refs"]]
        inputs.extend(ref["left"] for ref in relations)
        inputs.extend(item for ref in relations for item in ref.get("dependencies", []))
        inputs.extend(profile.get("observations", []))
        endpoints = [link["right"]] if link else []
        if link and link.get("complexity"):
            endpoints.append(link["left"])
        if (any(key(ref) in affected for ref in [profile["subject"], *inputs])
                or any(key(ref) == key(profile["subject"]) for ref in endpoints)):
            r.audit(db, project, actor, "epistemic.review_required", profile=profile["id"],
                    profile_version=profile["version"], subject=profile["subject"], cause=cause,
                    conditions=profile["review_conditions"],
                    uncertainty_conditions=[dict(kind=item["kind"], conditions=item["review_conditions"])
                                            for item in profile.get("uncertainties", []) if item.get("review_conditions")])


def entries(data, key):
    values = data.get(key, [])
    if not isinstance(values, list) or len(values) > 30:
        raise Problem("La dimensión debe ser una lista de hasta treinta registros.")
    return [mapping(value) for value in values]
