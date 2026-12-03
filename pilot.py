from operations import Operations


def seed_operations(research, db, project, actor, question):
    if any(row.get("kind") == "pilot.ce003.seeded" for row in research.rows(db, "activity", project)):
        return
    operations = Operations(research)
    reflection = research.object(db, project, actor, dict(
        kind="reflection", text="Ejercicio conceptual. ¿Qué queda oculto si hablamos de reducción del Estado?",
        refs=[question]))
    entries = [
        ("OP01", "Examinar la reducción del Estado como supuesto",
         dict(original_question=question["text"], naturalized_categories=["Reducción homogénea"],
              boundaries="Funciones sociales del Estado", omissions=["Cambios selectivos por función"],
              alternative_questions=["¿Qué capacidades cambian, en qué dirección y para quién?"],
              methodological_consequences=["Comparar funciones en el tiempo."])),
        ("OP05", "Delimitar el horizonte vital",
         dict(formation="analytical_category", definition="Futuros percibidos como alcanzables.",
              genealogy=["Pregunta central y reflexión sobre reducción del Estado"],
              dimensions=["Capacidades", "Aspiraciones", "Expectativas"],
              boundaries="Categoría exploratoria sobre proyectos de vida.",
              nearby_concepts=["Capacidad de aspirar"],
              distinctions="Capacidades son posibilidades, aspiraciones son fines y expectativas son anticipaciones.",
              theoretical_basis="Definición de trabajo pendiente de contraste bibliográfico.",
              empirical_basis="El ejercicio carece de evidencia empírica.",
              examples=[], counterexamples=[], operationalization=["Distinguir escala temporal y oportunidades."])),
        ("OP17", "Examinar explicaciones alternativas",
         dict(definitions="Separar capacidad estatal y acceso efectivo.", scope="Ejercicio conceptual",
              interpretive_adequacy="Requiere contrastar experiencias situadas.",
              grounding="Argumentación preliminar", counterexamples=[],
              alternatives=["Eficiencia pública, estabilidad laboral y empleo"],
              source_dependencies=[], generalization_risk="No inferir un efecto homogéneo.",
              normative_distinction="Separar valoración del Estado y efectos empíricos.")),
        ("OP19", "Proponer una formulación selectiva",
         dict(previous=question["text"], replacement="¿Qué capacidades estatales se reconfiguran y cómo?",
              change_reason="Precisar la variación de capacidades por función.", target=question)),
    ]
    parent = None
    for code, objective, details in entries:
        operation = operations.create(db, project, actor, dict(
            operation=code, objective=objective, technique="Ejercicio conceptual exploratorio",
            inputs=[question, reflection], parents=[parent] if parent else []))
        operation = operations.transition(db, project, actor, operation["id"],
                                          dict(action="start", version=1, reason="Ejercicio del piloto."))
        operations.transition(db, project, actor, operation["id"], dict(
            action="complete", version=operation["version"], reason="Registrar una propuesta conceptual.",
            output=dict(summary=objective, justification="Explorar el alcance de las categorías del piloto.",
                        limitations=["Ejercicio conceptual sin evidencia empírica."], details=details)))
        parent = operation["id"]
    research.audit(db, project, actor, "pilot.ce003.seeded")


def seed(research, actor):
    project = "piloto-futuro-restringido"
    question = ("¿Cómo transforma la reconfiguración de las funciones sociales del Estado las condiciones "
                "materiales, subjetivas y temporales mediante las cuales las personas construyen sus proyectos "
                "de vida y sus expectativas de futuro?")
    lines = ("Transformaciones del Estado", "Salud y condiciones de existencia",
             "Educación y posibilidades futuras", "Inseguridad, cuidados y tiempo",
             "Aspiraciones y futuro colectivo")
    hypotheses = (
        "El debilitamiento selectivo de las capacidades sociales del Estado podría restringir las posibilidades "
        "vitales de las personas mediante la transferencia de riesgos, responsabilidades e incertidumbres "
        "hacia individuos y familias.",
        "Una reconfiguración estatal acompañada de mayor eficiencia pública, estabilidad económica y empleo "
        "podría ampliar determinadas posibilidades vitales.")
    proposals = (
        ("De la reducción general a la reconfiguración selectiva del Estado",
         "Distinguir funciones sociales que se expanden, se reducen o cambian de forma.", "AV01"),
        ("Emergencia del concepto de contracción del horizonte vital",
         "Explorar la reducción del conjunto de futuros que las personas consideran alcanzables.", "AV02"))
    with research.transaction() as db:
        existing = [row for row in research.rows(db, "projects") if row["id"] == project]
        if existing:
            research.access(db, project, actor)
            question_record = next(row for row in research.rows(db, "objects", project) if row["kind"] == "question")
            seed_operations(research, db, project, actor, question_record)
            return
        research.project(db, actor, "El futuro restringido",
                         "Estado, inseguridad existencial y capacidad de aspirar · Piloto exploratorio", project)
        source = research.object(db, project, actor, dict(kind="question", text=question))
        for kind, texts in (("line", lines), ("hypothesis", hypotheses)):
            for text in texts:
                research.object(db, project, actor, dict(kind=kind, text=text, refs=[source]))
        for position, (title, transformation, code) in enumerate(proposals, 1):
            research.event(db, project, actor, dict(
                title=title, types=[code], transformation=transformation,
                argument="Propuesta conceptual exploratoria para delimitar la pregunta central.",
                refs=[source], limitations=["Sin validación empírica."]), f"KE-{position:03}")
        seed_operations(research, db, project, actor, source)
