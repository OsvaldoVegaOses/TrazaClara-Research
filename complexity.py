"""CE-004 research movements and structured proposals."""
from evidence import mapping, options
from epistemic import entries, key
from operations import Operations
from research import Problem, notes, required


ADVANCE_TYPES = {
    "interdependence": "AV05",
    "contradiction": "AV06",
    "category_differentiation": "AV02",
    "contextual_conditions": "AV04",
    "alternative_explanations": "AV04",
    "uncertainty_delimitation": "AV07",
    "causal_model_reformulation": "AV08",
}
MOVEMENTS = {
    "expand": ("OP01", "Ampliar perspectivas y preguntas", "Visibilizar dimensiones o hipótesis omitidas.",
               "Detenerse al identificar insumos nuevos o registrar el vacío."),
    "differentiate": ("OP05", "Diferenciar dimensiones", "Precisar distinciones, casos límite y alcance.",
                      "Detenerse cuando las distinciones se puedan someter a revisión."),
    "integrate": ("OP16", "Integrar relaciones", "Examinar convergencias, diferencias y dependencias.",
                  "Detenerse si los insumos carecen de comparabilidad o si corresponde revisión humana."),
    "preserve": ("OP17", "Conservar controversias e incertidumbres", "Conservar lecturas divergentes y sus límites.",
                 "Detenerse con los desacuerdos documentados, a la espera de evidencia o revisión."),
    "reduce": ("OP19", "Reducir complejidad mediante selección pertinente", "Delimitar el foco sin descartar el material registrado.",
               "Detenerse si la selección omite contraevidencia o exige cambiar la pregunta autorizada."),
}
ALTERNATIVES = {
    "expand": ("OP02", "OP08", "OP10", "OP13", "OP14", "OP18"),
    "differentiate": ("OP03", "OP04", "OP06", "OP07", "OP08", "OP09", "OP15"),
    "integrate": ("OP05", "OP10", "OP11", "OP12", "OP15"),
    "preserve": ("OP08", "OP13", "OP15", "OP16", "OP18"),
    "reduce": ("OP01", "OP03", "OP05", "OP06", "OP17"),
}
REQUIRED_INPUTS = {
    "expand": "Pregunta o registro inicial y perspectivas por explorar.",
    "differentiate": "Versión del concepto u observación y distinciones candidatas.",
    "integrate": "Relaciones pertinentes y resultados de un caso de triangulación CE-002 para OP16.",
    "preserve": "Versiones de la controversia, sus fundamentaciones y las incertidumbres o alternativas disponibles.",
    "reduce": "Objeto y objetivo de selección. Conservar los contraejemplos y los elementos excluidos.",
}


def advance_types(values):
    kinds = options(values, set(ADVANCE_TYPES))
    return kinds, list(dict.fromkeys(ADVANCE_TYPES[kind] for kind in kinds))


def pointer(item):
    return dict(id=item["id"], version=item["version"])


def plan(r, db, project, actor, data):
    r.access(db, project, actor, "execute")
    subject = r.references(db, project, [data.get("subject")])[0]
    submitted = r.references(db, project, data.get("inputs", []))
    refs = {key(ref): ref for ref in [subject, *submitted]}
    objective = required(data.get("purpose"))
    links = [link for link in r.latest(db, "links", project)
             if link["state"] != "rejected" and key(subject) in {key(link["left"]), key(link["right"])}]
    profiles = [item for item in r.latest(db, "epistemic", project) if key(item["subject"]) == key(subject)]
    profile = profiles[0] if profiles else {}
    tensions = [pointer(link) for link in links if link["kind"] == "contradicts"]
    focus = dict(controversies=tensions, uncertainties=profile.get("uncertainties", []),
                 alternatives=profile.get("alternatives", []), profile=pointer(profile) if profile else None,
                 grounding=profile.get("grounding"))
    bases = {
        "expand": "Examinar preguntas o perspectivas que el registro deja abiertas."
        if subject["kind"] in {"question", "reflection"} or focus["uncertainties"] else None,
        "differentiate": "Hay un concepto, una observación o dimensiones declaradas para distinguir."
        if subject["kind"] in {"concept", "observation"} or any((profile.get("scope") or {}).values()) else None,
        "integrate": "Existen relaciones o varios insumos identificados para examinar conjuntamente."
        if links or len(refs) > 1 else None,
        "preserve": "El perfil conserva desacuerdos, incertidumbres o interpretaciones alternativas."
        if any(focus[field] for field in ("controversies", "uncertainties", "alternatives")) else None,
        "reduce": "Hay insumos o alternativas que permiten delimitar el foco."
        if len(refs) > 1 or focus["alternatives"] else None,
    }
    codes = Operations(r).enabled(db, project)
    candidates = []
    for priority, movement in enumerate(("preserve", "differentiate", "integrate", "expand", "reduce"), 1):
        code, purpose, consequences, stop = MOVEMENTS[movement]
        if bases[movement]:
            operations = [item for item in (code, *ALTERNATIVES[movement]) if item in codes]
            candidates.append(dict(movement=movement, operation=next(iter(operations), None),
                                   initial_operation=code, operations=operations,
                                   priority=priority, purpose=purpose, inputs=list(refs.values()), consequences=consequences,
                                   required_inputs=REQUIRED_INPUTS[movement], stop=stop,
                                   reason=bases[movement], execution="human_review"))
    selected = None if data.get("abstain") is True else next(iter(candidates), None)
    data = dict(subject=subject, purpose=objective, focus=focus, candidates=candidates, selected=selected,
                reason=selected["reason"] if selected else "El solicitante se abstuvo o faltan insumos pertinentes.",
                archived=[], state="recommended" if selected else "abstained")
    result = r.put(db, "complexity_plans", project, actor, data)
    r.audit(db, project, actor, "complexity.recommended" if selected else "complexity.abstained", plan=result["id"])
    return result


def archive(r, db, project, actor, ident, data):
    r.access(db, project, actor, "execute")
    previous = r.get(db, "complexity_plans", project, ident)
    if previous["version"] != data.get("version") or previous["state"] != "recommended":
        raise Problem("Seleccione la versión vigente de una recomendación.", 409)
    movement = required(data.get("movement"))
    candidate = next((item for item in previous["candidates"] if item["movement"] == movement), None)
    if not candidate or candidate == previous["selected"] or any(row["movement"] == movement for row in previous["archived"]):
        raise Problem("Seleccione una recomendación secundaria aún sin archivar.", 409)
    archived = [*previous["archived"], dict(movement=movement, reason=required(data.get("reason")), actor=actor)]
    result = r.put(db, "complexity_plans", project, actor, dict(previous, archived=archived), ident, previous["version"] + 1)
    r.audit(db, project, actor, "complexity.secondary_archived", plan=ident, movement=movement)
    return result


def configuration(r, db, project, actor, data):
    case = r.references(db, project, [data.get("case")])[0]
    conditions = r.references(db, project, data.get("conditions", []))
    outcome = r.references(db, project, [data.get("outcome")])[0]
    if not conditions:
        raise Problem("Identifique las condiciones del caso.")
    allowed = {key(ref) for ref in conditions}
    paths = []
    for entry in entries(data, "pathways"):
        refs = r.references(db, project, entry.get("conditions"))
        if not refs or any(key(ref) not in allowed for ref in refs):
            raise Problem("Las trayectorias deben usar condiciones de la configuración.")
        paths.append(dict(conditions=refs, rationale=required(entry.get("rationale"))))
    propositions = [dict(kind=options([entry.get("kind")],
                                      {"necessary", "sufficient", "conjunctural", "equifinality", "asymmetry"})[0],
                         rationale=required(entry.get("rationale"))) for entry in entries(data, "propositions")]
    return r.put(db, "configurations", project, actor, dict(
        case=case, conditions=conditions, outcome=outcome, pathways=paths, propositions=propositions,
        rationale=required(data.get("rationale")), limitations=notes(data.get("limitations", [])),
        status="hypothetical"))
