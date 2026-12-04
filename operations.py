from evidence import mapping, options
from research import Problem, notes, required

FAMILIES = (
    ("Problematización", "Desnaturalización", "Delimitación"),
    ("Abstracción", "Conceptualización", "Categorización", "Tipificación"),
    ("Interpretación", "Contextualización", "Reconstrucción relacional"),
    ("Inducción", "Deducción", "Abducción", "Retroducción"),
    ("Comparación", "Triangulación", "Crítica", "Reflexividad", "Reformulación"),
)
CONTRACTS = {
    "OP01": ("original_question", "naturalized_categories", "boundaries", "omissions",
             "alternative_questions", "methodological_consequences"),
    "OP05": ("formation", "definition", "genealogy", "dimensions", "boundaries",
             "nearby_concepts", "distinctions", "theoretical_basis", "empirical_basis",
             "examples", "counterexamples", "operationalization"),
    "OP08": ("context", "unit", "scope", "interpretation"),
    "OP13": ("expectation", "anomaly", "surprise", "alternatives", "available_basis",
             "observables", "tests"),
    "OP16": (),
    "OP17": ("definitions", "scope", "interpretive_adequacy", "grounding", "counterexamples",
             "alternatives", "source_dependencies", "generalization_risk", "normative_distinction"),
    "OP19": ("previous", "replacement", "change_reason"),
}
LIST_FIELDS = set("naturalized_categories omissions alternative_questions methodological_consequences genealogy dimensions nearby_concepts examples counterexamples operationalization alternatives observables tests source_dependencies".split())
FORMATION = {"actor_term", "descriptive_code", "analytical_category", "theoretical_concept", "theoretical_proposition"}
AGENT_OPERATIONS = {
    "librarian": {"OP17"},
    "analyst": {"OP01", "OP05", "OP08", "OP13", "OP19"},
    "methodologist": {"OP01", "OP13", "OP16", "OP19"},
    "contradictor": {"OP13", "OP16", "OP17", "OP19"},
    "auditor": {"OP16", "OP17"},
}
RECOMMENDATIONS = {
    "reflection": ("OP01", "OP05"), "question": ("OP01", "OP19"), "fragment": ("OP08",),
    "concept": ("OP05", "OP17", "OP19"), "hypothesis": ("OP13", "OP17"),
    "claim": ("OP17", "OP19"), "observation": ("OP13", "OP08"), "controversy": ("OP17", "OP19"),
}
DESCRIPTIONS = {
    "OP11": "Construir una generalización provisional a partir de casos.",
    "OP12": "Derivar consecuencias de premisas explícitas.",
    "OP13": "Proponer explicaciones alternativas de una anomalía.",
    "OP14": "Inferir condiciones o mecanismos que harían posible un fenómeno.",
}
CATALOG = {}
position = 0
for family, names in enumerate(FAMILIES, 1):
    for name in names:
        position += 1
        code = f"OP{position:02}"
        CATALOG[code] = dict(id=code, version=1, family=f"F{family}", name=name,
                             state="functional" if code in CONTRACTS else "future",
                             description=DESCRIPTIONS.get(code, name),
                             fields=list(CONTRACTS.get(code, ())),
                             agents=sorted(agent for agent, permitted in AGENT_OPERATIONS.items() if code in permitted))


class Operations:
    def __init__(self, research):
        self.research = research

    def enabled(self, db, project):
        profiles = self.research.rows(db, "profiles", project)
        return set(profiles[-1].get("operations", CONTRACTS)) if profiles else set(CONTRACTS)

    def recommend(self, db, project, actor, data):
        r = self.research
        subject = r.references(db, project, [data.get("subject")])[0]
        enabled = self.enabled(db, project)
        choices = [CATALOG[code] for code in RECOMMENDATIONS.get(subject["kind"], ()) if code in enabled]
        reason = required(data.get("purpose"))
        if data.get("abstain") is True or not choices:
            r.audit(db, project, actor, "orchestrator.abstained", object=subject["id"], reason=reason)
            return dict(state="abstained", subject=subject, operations=[])
        stop = "Revisar el resultado antes de iniciar otra operación."
        recommendations = [dict(operation=item["id"], purpose=reason, inputs=[subject],
                                consequences=item["description"], stop=stop) for item in choices]
        return dict(state="recommended", subject=subject, operations=choices, recommendations=recommendations,
                    requires_human_review=True, stop=stop)

    def create(self, db, project, actor, data, *, agent_run=None, prepared_by=None):
        r = self.research
        code = options([data.get("operation")], set(CATALOG))[0]
        if code not in CONTRACTS or code not in self.enabled(db, project):
            raise Problem("Operación futura o deshabilitada para este proyecto.", 409)
        if actor.startswith("agent:"):
            agent = actor.partition(":")[2]
            if agent not in CATALOG[code]["agents"] or agent_run is None:
                raise Problem("Operación fuera de los permisos del agente.", 403)
        inputs = r.references(db, project, data.get("inputs", []))
        if not inputs or len(inputs) > 30:
            raise Problem("Registre entre uno y treinta objetos de entrada.")
        if code == "OP08" and not any(ref["kind"] == "fragment" for ref in inputs):
            raise Problem("La interpretación requiere un fragmento original versionado.")
        parents = []
        for parent in notes(data.get("parents", [])):
            operation = r.get(db, "operations", project, parent)
            if operation["state"] not in {"completed", "reviewed"}:
                raise Problem("La operación anterior debe tener resultados revisables.", 409)
            parents.append(dict(id=parent, version=operation["version"]))
        mode = options([data.get("mode", "exploratory")], {"exploratory", "formal"})[0]
        if mode == "formal" and not any(ref["kind"] != "reflection" for ref in inputs):
            raise Problem("La formalización requiere registros o materiales de apoyo identificables.")
        case = None
        if code == "OP16":
            case_ref = mapping(data.get("triangulation"))
            if type(case_ref.get("version")) is not int:
                raise Problem("Seleccione la versión del caso de triangulación.")
            case = r.get(db, "triangulations", project, required(case_ref.get("id")), case_ref.get("version"))
            if case["state"] not in {"pending_review", "reviewed"}:
                raise Problem("El caso CE-002 debe tener resultados registrados.", 409)
            inputs = [entry["ref"] for entry in case["inputs"]]
        profiles = r.rows(db, "profiles", project)
        profile = profiles[-1] if profiles else {}
        result = r.put(db, "operations", project, actor, dict(
            definition=code, definition_version=CATALOG[code]["version"], responsible=actor,
            profile_version=profile.get("version"),
            operational_definition=profile.get("operational_definitions", {}).get(code, CATALOG[code]["description"]),
            mode=mode, objective=required(data.get("objective")), technique=required(data.get("technique")),
            tools=notes(data.get("tools", [])), framework=notes(data.get("framework", [])),
            inputs=inputs, parents=parents, state="proposed", output=None,
            triangulation=dict(id=case["id"], version=case["version"]) if case else None,
            agent_run=agent_run, origin="simulation" if agent_run else "bibliographic_pilot" if prepared_by else "human",
            prepared_by=prepared_by,
            decisions=[], knowledge_events=[]))
        r.audit(db, project, actor, "epistemic_operation.proposed", operation=result["id"])
        return result

    def output(self, db, project, operation, raw):
        data = mapping(raw)
        code = operation["definition"]
        details = mapping(data.get("details", {}))
        result = {}
        for key in CONTRACTS[code]:
            if key in LIST_FIELDS:
                result[key] = notes(details.get(key))
            else:
                result[key] = required(details.get(key))
        if code == "OP01" and not result["alternative_questions"]:
            raise Problem("Documente al menos una pregunta alternativa.")
        if code == "OP05":
            result["formation"] = options([result["formation"]], FORMATION)[0]
            result["status"] = options([details.get("status", "emerging")], {"emerging", "provisional"})[0]
        if code == "OP13" and len(set(result["alternatives"])) < 2:
            raise Problem("La abducción requiere al menos dos hipótesis alternativas.")
        if code == "OP19":
            original = mapping(details.get("target"))
            result["target"] = self.research.references(db, project, [original])[0]
            if not any(ref["id"] == result["target"]["id"] and ref["version"] == result["target"]["version"]
                       for ref in operation["inputs"]):
                raise Problem("La versión a reformular debe formar parte de los insumos.")
            record = self.research.get(db, "objects", project, result["target"]["id"], result["target"]["version"])
            if result["previous"] != record["text"]:
                raise Problem("El estado anterior debe coincidir con la versión de origen.")
        if code == "OP16":
            case = self.research.get(db, "triangulations", project, operation["triangulation"]["id"],
                                     operation["triangulation"]["version"])
            result["case_results"] = case["results"]
        observations = data.get("observations", [])
        if not isinstance(observations, list) or len(observations) > 20:
            raise Problem("Registre los hallazgos preliminares como una lista.")
        emerging = []
        for entry in observations:
            entry = mapping(entry)
            kind = options([entry.get("kind")], {"anomaly", "contradiction", "fold", "insight", "reflexive_memo"})[0]
            refs = self.research.references(db, project, entry.get("refs", []))
            if kind == "fold" and not any(ref["kind"] == "fragment" for ref in refs):
                raise Problem("Un pliegue requiere fragmentos contextualizados.")
            alternatives = notes(entry.get("alternatives", []))
            if kind == "fold" and not alternatives:
                raise Problem("Documente interpretaciones alternativas del pliegue.")
            emerging.append(dict(kind=kind, status="proposed", refs=refs,
                                 context=required(entry.get("context")), relevance=required(entry.get("relevance")),
                                 alternatives=alternatives, questions=notes(entry.get("questions", []))))
        return dict(summary=required(data.get("summary")), justification=required(data.get("justification")),
                    assumptions=notes(data.get("assumptions", [])),
                    implicit_assumptions=notes(data.get("implicit_assumptions", [])),
                    limitations=notes(data.get("limitations", [])), alternatives=notes(data.get("alternatives", [])),
                    counterevidence=self.research.references(db, project, data.get("counterevidence", [])),
                    observations=emerging, details=result)

    def transition(self, db, project, actor, ident, data, *, agent_run=None):
        r = self.research
        operation = r.get(db, "operations", project, ident)
        if operation["version"] != data.get("version"):
            raise Problem("La operación cambió.", 409)
        action = required(data.get("action"))
        if actor.startswith("agent:") and (action not in {"start", "complete"} or not agent_run
                or agent_run != operation["agent_run"] or actor != operation["responsible"]):
            raise Problem("El agente carece de autorización para esta transición.", 403)
        transitions = {("proposed", "start"): "started", ("proposed", "abstain"): "abstained",
                       ("started", "complete"): "completed", ("completed", "accept"): "reviewed",
                       ("completed", "reject"): "rejected"}
        state = transitions.get((operation["state"], action))
        if state is None:
            raise Problem("Transición de operación inválida.", 409)
        reason = required(data.get("reason"))
        if action == "complete":
            operation["output"] = self.output(db, project, operation, data.get("output"))
            reformulation_type = operation["output"]["details"].get("target", {}).get("kind")
            audit_kinds = {"OP05": "concept.proposed", "OP13": "alternative_explanation.proposed",
                           "OP01": "research_question.reformulation_requested"}
            if reformulation_type in {"concept", "question"}:
                audit_kinds["OP19"] = ("concept.reformulated" if reformulation_type == "concept"
                                       else "research_question.reformulation_requested")
            if operation["definition"] in audit_kinds:
                r.audit(db, project, actor, audit_kinds[operation["definition"]], operation=ident)
            for item in operation["output"]["observations"]:
                event = "anomaly.detected" if item["kind"] in {"anomaly", "contradiction"} else "insight.emerged"
                r.audit(db, project, actor, event, operation=ident)
        decision = r.put(db, "decisions", project, actor, dict(
            operation=ident, action=action, reason=reason, evaluated=operation["version"]))
        operation["decisions"].append(decision["id"])
        operation["state"] = state
        result = r.put(db, "operations", project, actor, operation, ident, operation["version"] + 1)
        r.audit(db, project, actor, "epistemic_operation." + state, operation=ident)
        return result

    def foundations(self, db, project, refs):
        r = self.research
        if not isinstance(refs, list) or len(refs) > 30:
            raise Problem("Registre las operaciones de fundamento como una lista.")
        result = []
        for ref in refs:
            ref = mapping(ref)
            version = ref.get("version")
            if type(version) is not int:
                raise Problem("El linaje requiere una versión de operación.")
            op = r.get(db, "operations", project, required(ref.get("id")), version)
            latest = r.get(db, "operations", project, op["id"])
            if op["state"] not in {"completed", "reviewed"} or latest["state"] == "rejected":
                raise Problem("La operación carece de resultados utilizables.", 409)
            result.append(dict(id=op["id"], version=op["version"], definition=op["definition"], origin=op["origin"]))
        return result

    def lineage(self, db, project, ident):
        r = self.research
        current = r.get(db, "objects", project, ident)
        objects, operations, events, decisions, links = {}, {}, {}, {}, {}

        def add_decision(key):
            decisions[key] = r.get(db, "decisions", project, key)

        def add_operation(ref):
            key = (ref["id"], ref["version"])
            if key in operations:
                return
            row = r.get(db, "operations", project, *key)
            operations[key] = row
            for decision in r.get(db, "operations", project, row["id"])["decisions"]:
                add_decision(decision)
            for item in row["inputs"]:
                add_object(item)
            for parent in row["parents"]:
                add_operation(parent)

        def add_object(ref):
            key = (ref["id"], ref["version"])
            if key in objects:
                return
            row = r.get(db, "objects", project, *key)
            objects[key] = row
            dependencies = row.get("classification", {}).get("provenance", {}).get("dependencies", [])
            for origin in row["refs"] + dependencies:
                add_object(origin)
            if row.get("knowledge_event"):
                history = [e for e in r.rows(db, "events", project) if e["id"] == row["knowledge_event"]]
                for event in history:
                    events[event["id"], event["version"]] = event
                    if event.get("decision"):
                        add_decision(event["decision"])
                    for ref in event["refs"] + event["counterevidence"]:
                        add_object(ref)
                    for foundation in event.get("operations", []):
                        add_operation(foundation)

        for row in r.rows(db, "objects", project):
            if row["id"] == ident:
                add_object(row)
        for link in r.latest(db, "links", project):
            if any((ref["id"], ref["version"]) in objects for ref in (link["left"], link["right"])):
                links[link["id"]] = link
        controversies = [row for row in r.latest(db, "objects", project) if row["kind"] == "controversy" and
                         any((ref["id"], ref["version"]) in objects for ref in row["refs"])]
        status = r.object_status([row for row in objects.values() if row["id"] == ident],
                                 list(events.values()), list(links.values()))
        return dict(current=current, object_status=status, objects=list(objects.values()), operations=list(operations.values()),
                    events=list(events.values()), decisions=list(decisions.values()), links=list(links.values()),
                    controversies=controversies)
