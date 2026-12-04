"""Carga revisable del piloto bibliográfico supervisado VEE-001."""
from pilot import seed
from evidence import Evidence
from operations import Operations

PROJECT = "piloto-futuro-restringido"
EVENT = "KE-VEE-001"
AUTHOR = "agent:codex"
JENSEN_ROLE = "problematización y delimitación por contraste indirecto"
QUESTION = ("¿Cómo distinguir capacidad de aspirar, expectativas de futuro y oportunidades "
            "efectivas en contextos de inseguridad social?")
SOURCES = (
    (
        "Arjun Appadurai (2004). The Capacity to Aspire: Culture and the Terms of Recognition. "
        "En Culture and Public Action, pp. 59–84. Stanford University Press.",
        "https://documents1.worldbank.org/curated/en/243991468762305188/pdf/298160018047141re0and0Public0Action.pdf#page=85",
        "Apartado The Capacity to Aspire, p. 68 impresa y página 85 del PDF del volumen.",
        "Paráfrasis. Appadurai entiende la capacidad de aspirar como una práctica cultural: explorar "
        "caminos entre deseos, medios y normas, ponerlos a prueba y compartir lo aprendido. Las "
        "oportunidades de practicar esa exploración están distribuidas de forma desigual.",
        "theoretical_argumentative",
    ),
    (
        "Garance Genicot y Debraj Ray (2017). Aspirations and Inequality. Econometrica 85(2), "
        "489–519. DOI 10.3982/ECTA13865.",
        "https://pages.nyu.edu/debraj/Papers/GenicotRayAsp.pdf#page=3",
        "Introducción, p. 490, puntos (a) y (b).",
        "Paráfrasis. El modelo representa las aspiraciones mediante umbrales influenciados por las "
        "circunstancias individuales y la distribución de ingresos. La distancia entre el resultado "
        "y el umbral altera los incentivos de inversión del modelo.",
        "theoretical_argumentative",
    ),
    (
        "Robert Jensen (2010). The (Perceived) Returns to Education and the Demand for Schooling. "
        "The Quarterly Journal of Economics 125(2), 515–548. DOI 10.1162/qjec.2010.125.2.515.",
        "https://www.povertyactionlab.org/sites/default/files/research-paper/518%20perceived%20returns%20to%20schooling%20QJE2010.pdf#page=4",
        "Introducción, p. 518. Contraste con el tratamiento diferenciado, pp. 539–540, y discusión, p. 545.",
        "Paráfrasis. En el ensayo con varones de octavo grado en República Dominicana, los retornos "
        "percibidos aumentaron tras ofrecer información. El aumento de escolaridad fue más claro "
        "entre los menos pobres. Jensen señala que la diferencia de efectos por ingresos se "
        "distingue estadísticamente para años de escolaridad y que persisten explicaciones alternativas.",
        "statistical",
    ),
)


def load_vee001(research, actor):
    seed(research, actor)
    with research.transaction() as db:
        research.access(db, PROJECT, actor, "contribute")
        prior = next((row for row in research.latest(db, "events", PROJECT) if row["id"] == EVENT), None)
        if prior:
            return formalize(research, db, actor, prior)

        def record(kind, text, **details):
            return research.object(db, PROJECT, AUTHOR, dict(kind=kind, text=text, **details))

        question = record("question", QUESTION)
        reflection = record("reflection", "Motivación del piloto bibliográfico asistido. "
                            "¿Una trayectoria se vuelve impensable, improbable o impracticable?", refs=[question])
        fragments = []
        for citation, url, locator, summary, nature in SOURCES:
            source = record("source", citation + "\n" + url,
                            verification="Ficha y pasaje contrastados en la consulta bibliográfica asistida. " + locator,
                            classification=dict(natures=["bibliographic"]))
            fragments.append(record(
                "fragment", locator + "\n" + summary, refs=[source],
                classification=dict(level="research_record", natures=[nature]),
                limitations=["Paráfrasis localizada de un pasaje consultado."]))

        appadurai, genicot_ray, jensen = fragments
        claim = record("claim", "Propuesta de distinción. Un horizonte vital puede restringirse al "
                       "reducirse los caminos imaginables, la expectativa de éxito o las oportunidades "
                       "accesibles para actuar.", refs=[reflection, *fragments])
        for fragment, argument in (
            (appadurai, "Sustenta la dimensión cultural de explorar y ensayar trayectorias."),
            (genicot_ray, "Un umbral de aspiración dependiente del entorno distingue la meta de "
                          "la creencia sobre la posibilidad de alcanzarla."),
        ):
            research.link(db, PROJECT, AUTHOR, dict(kind="supports", left=fragment, right=claim, evidence=dict(
                functions=["interpretive"], basis=["theoretical"], justification=argument,
                method="Comparación de conceptos en pasajes localizados", scope="Fundamento conceptual del piloto")))
        research.link(db, PROJECT, AUTHOR, dict(kind="contextualizes", left=jensen, right=claim, evidence=dict(
            functions=["problematizing"], basis=["empirical"],
            justification="Ilustra por qué un cambio de percepción puede coexistir con barreras para actuar.",
            method="Lectura del resultado por ingresos y discusión del ensayo",
            scope="Escolaridad de varones de octavo grado en República Dominicana",
            limitations=["Transferencia al estudio sobre protección social pendiente."])))
        baseline = research.get(db, "events", PROJECT, "KE-002")
        event = research.event(db, PROJECT, AUTHOR, dict(
            title="VEE-001 · Tres dimensiones del horizonte vital", types=["AV02", "AV07"], kind="concept",
            transformation=claim["text"],
            argument="La lectura cultural sitúa la exploración de caminos, el modelo económico distingue "
                     "el umbral aspirado, y Jensen permite contrastar percepción de retornos y escolaridad efectiva.",
            refs=[question, reflection, claim, *fragments],
            counterevidence=[],
            operation=dict(protocol="VEE-001", method="lectura bibliográfica supervisada",
                           baseline=dict(event=baseline["id"], version=baseline["version"])),
            origin="bibliographic_pilot",
            limitations=["Corpus intencional de tres obras y pasajes delimitados.",
                         "Jensen tensiona la inferencia de que informar basta para ampliar trayectorias.",
                         "La información, el ingreso y otros recursos pueden variar de forma independiente "
                         "del acceso a la protección social. El piloto no identifica el efecto de esa protección."],
            consequences="Comparar por separado qué futuros se imaginan, qué tan alcanzables parecen y qué "
                         "tiempo, ingresos, servicios o apoyos permiten actuar."), EVENT)
        research.audit(db, PROJECT, actor, "bibliography.pilot_loaded", event=EVENT, sources=len(fragments))
        return formalize(research, db, actor, event)


def formalize(r, db, actor, event):
    if event["state"] not in {"proposed", "in_review", "grounded", "contrasted"}:
        return event
    previous = event["operation"]
    baseline = r.get(db, "events", PROJECT, "KE-002")
    target = None
    if baseline["state"] == "incorporated":
        target = r.get(db, "objects", PROJECT, baseline["after"]["id"])
    has_target = (event["target"]["id"], event["target"]["version"]) if event["target"] else None
    needs_target = (target["id"], target["version"]) if target else None
    if previous.get("readings") and has_target == needs_target:
        return event
    procedure = dict(previous)
    inputs = [ref for ref in event["refs"] if ref["kind"] == "fragment"]
    if "readings" not in procedure:
        readings = []
        claim = next(ref for ref in event["refs"] if ref["kind"] == "claim")
        links = r.latest(db, "links", PROJECT)
        for ref, (_, url, locator, summary, _) in zip(inputs, SOURCES, strict=True):
            fragment = r.get(db, "objects", PROJECT, ref["id"], ref["version"])
            link = next(row for row in links if row["left"]["id"] == ref["id"]
                        and row["right"]["id"] == claim["id"] and row["evidence"])
            readings.append(dict(document=fragment["refs"][0], passage=dict(url=url, locator=locator),
                                 paraphrase=summary.removeprefix("Paráfrasis. "), interpretation=link["evidence"]["justification"],
                                 relationship=dict(id=link["id"], version=link["version"], kind=link["kind"])))
        procedure["readings"] = readings
    if "triangulation" not in procedure:
        question = next(ref for ref in event["refs"] if ref["kind"] == "question")
        case = Evidence(r).propose(db, PROJECT, AUTHOR, dict(
            subject=question, modalities=["TR03", "TR04"], participation="agent_contrast",
            participants=[dict(kind="agent", name=AUTHOR, model="asistencia bibliográfica",
                               context="Pasajes públicos seleccionados de VEE-001")],
            purpose="Contrastar capacidad de aspirar, expectativas y oportunidades",
            justification="Delimitar el alcance de la síntesis conceptual.",
            criteria="Comparar unidad de análisis, método y alcance antes de transferir inferencias.",
            frameworks=["Capacidad cultural de aspirar", "Umbrales aspirados de formación social"],
            inputs=[dict(ref=ref, method=method, scale=scale, unit=unit) for ref, method, scale, unit in zip(
                inputs, ["Lectura antropológica", "Modelo económico", "Ensayo informativo"],
                ["Cultural", "Distribución de ingresos", "República Dominicana"],
                ["Trayectorias y normas", "Umbral individual", "Varones de octavo grado"], strict=True)],
            limitations=["Jensen delimita una inferencia sobre información y escolaridad. "
                         "La hipótesis sobre protección social sigue abierta."]))
        operation = Operations(r).create(db, PROJECT, actor, dict(
            operation="OP05", objective="Revisar las dimensiones de la contracción del horizonte vital",
            technique="Lectura de pasajes, síntesis conceptual y contraste indirecto", inputs=inputs),
            prepared_by=AUTHOR)
        procedure.update(triangulation=dict(id=case["id"], version=case["version"]),
                         proposed_operation=dict(id=operation["id"], version=operation["version"]),
                         jensen_role=JENSEN_ROLE,
                         concept_relation="refines")
    result = r.put(db, "events", PROJECT, AUTHOR, dict(
        event, operation=procedure, counterevidence=[],
        target=r.references(db, PROJECT, [target])[0] if target else None,
        before=target), EVENT, event["version"] + 1)
    r.audit(db, PROJECT, actor, "bibliography.pilot_refined", event=EVENT, version=result["version"])
    return result
