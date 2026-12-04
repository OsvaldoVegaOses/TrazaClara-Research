from evidence import mapping, options
from research import Problem, notes, required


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
        grounds.append(dict(stance=stance, refs=refs, argument=required(entry.get("argument"))))
    frame = mapping(data.get("observation_frame", {}))
    result = research.put(db, "epistemic", project, actor, dict(
        subject=subject, uncertainties=uncertainties, grounds=grounds,
        observation_frame=dict(observer=required(frame.get("observer")), position=required(frame.get("position")),
                               selection=required(frame.get("selection")), blind_spots=notes(frame.get("blind_spots", []))),
        alternatives=notes(data.get("alternatives", [])), review_conditions=notes(data.get("review_conditions", [])),
    ), ident, version + 1)
    research.audit(db, project, actor, "epistemic.profile_recorded", subject=subject, version=result["version"])
    return result


def entries(data, key):
    values = data.get(key, [])
    if not isinstance(values, list) or len(values) > 30:
        raise Problem("La dimensión debe ser una lista de hasta treinta registros.")
    return [mapping(value) for value in values]
