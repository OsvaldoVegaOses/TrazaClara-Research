"""Optional deterministic demonstration of gradual membership."""
from decimal import Decimal
from math import isfinite

from evidence import mapping, options
from research import Problem, notes, required


def number(value):
    if type(value) not in {float, int} or (type(value) is float and not isfinite(value)):
        raise Problem("La calibración requiere números finitos.")
    return Decimal(str(value))


def definition(r, db, project, actor, data):
    anchors = data.get("anchors")
    if not isinstance(anchors, list) or len(anchors) != 2:
        raise Problem("La demostración lineal utiliza dos anclajes.")
    lower, upper = (mapping(anchor) for anchor in anchors)
    if number(lower.get("value")) >= number(upper.get("value")):
        raise Problem("Los valores de anclaje deben quedar en orden creciente.")
    degrees = [number(anchor.get("membership")) for anchor in (lower, upper)]
    if set(degrees) != {0, 1}:
        raise Problem("Los anclajes deben identificar pertenencia plena y no pertenencia.")
    ident = data.get("id")
    version = 0
    if ident:
        version = r.get(db, "fuzzy_sets", project, required(ident))["version"]
        if data.get("version") != version:
            raise Problem("El conjunto cambió.", 409)
    return r.put(db, "fuzzy_sets", project, actor, dict(
        name=required(data.get("name")), definition=required(data.get("definition")),
        rule=dict(method="linear_demo", criteria=required(data.get("criteria")),
                  anchors=[dict(value=anchor["value"], membership=anchor["membership"],
                                rationale=required(anchor.get("rationale"))) for anchor in anchors]),
        refs=r.references(db, project, data.get("refs", [])), limitations=notes(data.get("limitations", []))),
        ident, version + 1)


def assess(r, db, project, actor, data):
    pointer = mapping(data.get("set"))
    version = pointer.get("version")
    if type(version) is not int or version < 1:
        raise Problem("Seleccione una versión del conjunto.")
    model = r.get(db, "fuzzy_sets", project, required(pointer.get("id")), version)
    case = r.references(db, project, [data.get("case")])[0]
    refs = r.references(db, project, data.get("refs", []))
    degree = None
    reported = data.get("value")
    if reported is not None:
        if not refs or any(ref["simulation"] or ref["provenance"] == "external_pending" for ref in refs):
            raise Problem("Identifique los insumos documentados de la calibración.")
        value = number(reported)
        lower, upper = model["rule"]["anchors"]
        start, end = number(lower["value"]), number(upper["value"])
        fraction = (min(max(value, start), end) - start) / (end - start)
        degree = float(fraction if lower["membership"] == 0 else 1 - fraction)
    return r.put(db, "memberships", project, actor, dict(
        set=dict(id=model["id"], version=version), case=case, definition=model["definition"], rule=model["rule"],
        value=reported, membership=degree, refs=refs, procedure=required(data.get("procedure")),
        limitations=notes(data.get("limitations", [])), responsible=actor, state="pending_review",
        mode="demonstration"))


def review(r, db, project, actor, ident, data):
    previous = r.get(db, "memberships", project, ident)
    if previous["version"] != data.get("version") or previous["state"] != "pending_review":
        raise Problem("La evaluación cambió o ya fue revisada.", 409)
    action = options([data.get("action")], {"accept", "reject"})[0]
    decision = dict(action=action, reason=required(data.get("reason")), reviewer=actor)
    result = r.put(db, "memberships", project, actor, dict(
        previous, state="reviewed" if action == "accept" else "rejected", decision=decision),
        ident, previous["version"] + 1)
    r.audit(db, project, actor, "calibration.reviewed", membership=ident, action=action)
    return result
