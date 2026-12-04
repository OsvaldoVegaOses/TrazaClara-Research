from evidence import mapping, options
from research import Problem, notes, required


def key(ref):
    return ref["id"], ref["version"]


def grounding(r, db, project, subject, relationships):
    """Compare reviewed relations within the same methodological scope."""
    groups, pending, used = {}, [], set()
    for pointer in entries({"relationships": relationships}, "relationships"):
        ident, version = required(pointer.get("id")), pointer.get("version")
        if type(version) is not int or version < 1:
            raise Problem("Identifique la versión de la relación epistemológica.")
        link = r.get(db, "links", project, ident)
        if link["version"] != version or key(link["right"]) != key(subject) or not link.get("evidence"):
            raise Problem("Seleccione una relación vigente que fundamente esta versión del objeto.", 409)
        if ident in used:
            continue
        used.add(ident)
        evidence = link["evidence"]
        functions = set(evidence["functions"])
        polarity = None
        if link["kind"] == "supports" and functions & {"interpretive", "corroborative", "explanatory"}:
            polarity = "favorable"
        elif link["kind"] == "contradicts" and "contradictory" in functions:
            polarity = "contrary"
        left = r.references(db, project, [link["left"]])[0]
        pointer = dict(id=ident, version=version, left=left, dependencies=evidence["dependencies"])
        if (link["state"] != "accepted" or not polarity or left["simulation"]
                or left["provenance"] == "external_pending" or "undetermined" in evidence["basis"]):
            pending.append(dict(pointer, review=link["state"], functions=evidence["functions"]))
            continue
        method, scope = evidence["method"], evidence["scope"]
        basis = tuple(sorted(evidence["basis"]))
        group = groups.setdefault((method.casefold(), scope.casefold(), basis), dict(
            method=method, scope=scope, basis=list(basis), favorable=[], contrary=[]))
        group[polarity].append(pointer)
    for group in groups.values():
        group["stance"] = ("coexisting" if group["favorable"] and group["contrary"] else
                           "favorable" if group["favorable"] else "contrary")
    result = list(groups.values())
    # Divergent findings from different scopes are inspectable separately.
    stances = {group["stance"] for group in result}
    return dict(stance=next(iter(stances)) if len(stances) == 1 else "undetermined", groups=result, pending=pending)


def profile(research, db, project, actor, data):
    subject = research.references(db, project, [data.get("subject")])[0]
    ident = f"{subject['id']}-{subject['version']}"
    prior = next((row for row in research.latest(db, "epistemic", project) if row["id"] == ident), None)
    version = prior["version"] if prior else 0
    if data.get("version", 0) != version:
        raise Problem("El perfil del objeto cambió.", 409)
    uncertainties = []
    for entry in entries(data, "uncertainties"):
        kind = options([entry.get("kind")], {"empirical", "conceptual", "methodological", "contextual", "causal"})[0]
        uncertainties.append(dict(kind=kind, description=required(entry.get("description"))))
    grounds = []
    for entry in entries(data, "grounds"):
        stance = options([entry.get("stance")], {"favorable", "contrary", "coexisting", "undetermined"})[0]
        refs = research.references(db, project, entry.get("refs", []))
        if not refs and stance != "undetermined":
            raise Problem("Identifique las fuentes de la fundamentación.")
        grounds.append(dict(stance=stance, refs=refs, argument=required(entry.get("argument")), origin="human_annotation"))
    support = grounding(research, db, project, subject, data.get("relationships", []))
    frame = mapping(data.get("observation_frame", {}))
    result = research.put(db, "epistemic", project, actor, dict(
        subject=subject, uncertainties=uncertainties, grounds=grounds, grounding=support,
        observation_frame=dict(observer=required(frame.get("observer")), position=required(frame.get("position")),
                               selection=required(frame.get("selection")), blind_spots=notes(frame.get("blind_spots", []))),
        alternatives=notes(data.get("alternatives", [])), review_conditions=notes(data.get("review_conditions", [])),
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
        if (any(key(ref) in affected for ref in [profile["subject"], *inputs])
                or (link and key(link["right"]) == key(profile["subject"]))):
            r.audit(db, project, actor, "epistemic.review_required", profile=profile["id"],
                    profile_version=profile["version"], subject=profile["subject"], cause=cause,
                    conditions=profile["review_conditions"])


def entries(data, key):
    values = data.get(key, [])
    if not isinstance(values, list) or len(values) > 30:
        raise Problem("La dimensión debe ser una lista de hasta treinta registros.")
    return [mapping(value) for value in values]
