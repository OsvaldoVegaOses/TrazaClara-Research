"""Carga revisable del piloto bibliográfico supervisado VEE-001."""
from pilot import seed

PROJECT = "piloto-futuro-restringido"
EVENT = "KE-VEE-001"
AUTHOR = "agent:codex"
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
        "entre los menos pobres. Los autores señalan que la diferencia de efectos por ingresos se "
        "distingue estadísticamente para años de escolaridad y que persisten explicaciones alternativas.",
        "statistical",
    ),
)


def load_vee001(research, actor):
    seed(research, actor)
    with research.transaction() as db:
        research.access(db, PROJECT, actor)
        prior = next((row for row in research.latest(db, "events", PROJECT) if row["id"] == EVENT), None)
        if prior:
            return prior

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
            counterevidence=[jensen],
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
        return event
