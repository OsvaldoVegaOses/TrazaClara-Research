# Matriz de implementación y verificación

La revisión inicial se basó en `10131d97` y el incremento AT-002/TCE-001. La auditoría de continuidad del 4 de diciembre de 2026 parte de `732c4c6`. [Registro de contratos](contracts/README.md).

## VEE-002-C01 y LRC-001-GO · Evidencia y decisiones

| Componente | Evidencia | Estado |
| --- | --- | --- |
| CE-002/CE-004 · Contraste documental | Cuatro fuentes y localizadores, matriz H-M/H-P y caso TR04 `8cc195075c724bc284aa0a3149c7619a` en la copia local. [C01](VEE-002-C01.md). | Fase documental realizada. Aprobación de triangulación y OP16 formal pendientes. Ambas vías completas quedan indeterminadas. |
| CE-001/CE-003/CE-005 · Revisión humana | Solicitud preparada para `Adaptive.evaluate` con v9 y alcance limitado al resultado de OP01. [Ficha](VEE-002-C01.md#1-aceptación-de-op01-preparada-para-confirmación-humana). | Pendiente de confirmación. Incorporación de AV01 pendiente. |
| LRC-001-E01 · Decisión prospectiva | Enmienda con seis decisiones y diseño científico congelado. [LRC-001-GO](experiments/LRC-001-A/LRC-001-GO.md). | NO-GO. Controles operativos y permisos experimentales pendientes. |

## TCE-CAL-002 · Evaluación y estado de los controles

| Requisito | Evidencia / componente | Estado y brecha |
| --- | --- | --- |
| Preservar observación y separar procedencia | [TCE-CAL-001](TCE-CAL-001.md) y [salida íntegra](TCE-CAL-001-OP01.json). Suite local de 63 pruebas, incluidas las de calibración y separación entre prueba de transporte e inferencia. | Verificado localmente. Una inferencia externa y un permiso consumido en el ámbito de calibración. |
| CE-001/CE-003 · Revisión del resultado y propuesta AV01 | `Adaptive.evaluate`, referencias de OP01 y linaje de `KE-002` y `KE-VEE-001`. [Cotejo y ficha](TCE-CAL-002.md). | Cotejo documental completado. Pendientes la evaluación humana del ciclo y cualquier decisión sobre incorporación. |
| CE-002/CE-004 · Contraste e incertidumbre | [Plan OP16](TCE-CAL-002.md#4-continuidad-propuesta-de-vee-002--contraste-op16). `evidence.py` y `operations.py` vinculan triangulación y operación versionadas. | Contraste diseñado. Pendientes validación de pasajes, registro de triangulación y contraste de las hipótesis. |
| CE-005 · Continuidad supervisada de VEE-002 | [Ciclo y recibo](TCE-CAL-001.md). Se conserva v9 en `awaiting_human_review` junto con el historial, incluida la abstención v4. | Verificada la preservación local. Pendientes la decisión de revisión y los pasos del plan siguiente. |
| Conciliación y procedencia del modelo | [Incertidumbres y conciliación](TCE-CAL-002.md#5-incertidumbres-observadas-y-conciliación). Uso observado, costo a tarifa pública y ARM antes y después. | Acreditación indirecta de versión para la calibración. Tarifa contractual y cargo atribuible pendientes. |
| LRC-001-A/E01 · Habilitación | [Ficha LRC-001-GO](experiments/LRC-001-A/LRC-001-GO.md). Cuerpos originales, matriz v0.2 y orden B–A, A–B, B–A conservados. | NO-GO. Pendientes versión acreditable por ensayo, estabilidad, control previo de entrada, tarifa, presupuesto, seis permisos y designación de custodia y revisión. |

## Antecedente · AT-003 y estado del incremento

| Requisito | Estado |
| --- | --- |
| Salidas TCE sin transformación epistemológica | Implementado. Se validan cinco resultados y la revisión humana puede examinar salidas que carecen de KnowledgeEvent. |
| Movimientos CE-004 y alcance de la fundamentación | Implementado. Se conservan operaciones alternativas autorizadas y una selección explícita queda marcada como parcial, con relaciones pertinentes excluidas. |
| Consolidación CE-005 | Incremento supervisado implementado. Incluye bandeja, planes y dependencias versionados, vigencia, controles de ciclo, presupuestos y evaluación de resultados. La autonomía proactiva sigue fuera del alcance. |
| Proveedor externo | Transporte desacoplado preparado y probado localmente. La ejecución con proveedor contratado espera autorización y configuración efectivas. |
| VEE-002 | Parcial. Dos nuevas capturas abiertas y abstención histórica conservada. Pendientes consulta confirmada, análisis real, contraste y revisión. |
| LRC-001 | Propuesta experimental documentada. |
| LRC-001-A v0.2 | Diseño preregistrado. Dos cuerpos originales verificados, matriz de mediaciones v0.2 y orden B–A, A–B, B–A. Validación local con 46 pruebas Python y sintaxis JavaScript. Sin ejecuciones. [Ficha del experimento](experiments/LRC-001-A/README.md). |

[Implementación de AT-003](AT-003_IMPLEMENTATION.md).

## Cierre funcional CE-004 v1.0.0

| Secciones | Estado | Implementación y aceptación |
| --- | --- | --- |
| 1–2 y 11 · Principio, perfil y prioridad inmediata | Implementado y verificado | `epistemic.profile`, `Research.object_status` y la vista Complejidad separan las dimensiones. `test_all_uncertainties_preserve_scope_reasons_and_review_conditions`, `test_authorization_presence_opposition_and_scope_are_distinct` y Chromium. |
| 3 · Observación de segundo orden | Implementado y verificado | `epistemic.observe` registra distinciones y el objeto observado versionado, incluido otro marco. Conserva informes de agentes con la procedencia de la ejecución. `test_two_observers_and_an_explicit_versioned_second_order_frame`. |
| 4 · Tipología de incertidumbre | Implementado y verificado | Ocho tipos, justificación, consecuencias, operaciones y revisión por versión afectada. Se preserva la lectura de registros de legado. |
| 5 · Fundamentación multivaluada | Implementado y verificado | `epistemic.grounding` distingue ausencia, favor, oposición y coexistencia por grupo comparable. Divergencia entre alcances, suficiencia y autorización se registran aparte. Se verificaron evidencia coexistente y alertas sin sustituir la decisión humana. Motor general postergado. |
| 6 · Conjuntos difusos | Implementado y verificado en alcance demostrativo | `calibration.py` conserva anclajes, revisión y valor desconocido. La pertenencia queda fuera de los estados epistemológicos. Calibración avanzada postergada. |
| 7 · Configuraciones | Implementado y verificado en alcance de representación | `complexity.configuration` conserva casos, condiciones, resultados, trayectorias y proposiciones hipotéticas. Motor fsQCA postergado. |
| 8 · Relaciones complejas y temporalidad | Implementado y verificado | `Research.link` conserva tipos, estatuto, procedencia y temporalidad. Una retroalimentación con aristas inversas no agrega tareas y revisar la pertinencia de una influencia no la convierte en demostrada. Simulación dinámica postergada. |
| 9 · Orquestador | Implementado y verificado en alcance supervisado | `complexity.plan/archive` registra los cinco movimientos, propósito, insumos, consecuencias, detención, prioridad, abstención y archivo de alternativas. La cola de ejecución permanece separada. |
| 10 · KnowledgeEvent | Implementado y verificado | Las siete clases de avance mapean a AV01–AV08 y mantienen la revisión existente en `test_knowledge_event_mappings_keep_existing_types`. |
| 12 · Aceptación | Implementado y verificado | Criterios 1–3 en fundamentación y pruebas existentes. Criterios 4–6 en observación e incertidumbres. Criterios 7–8 en calibración. Criterios 9–10 y 12 en relaciones y plan. Criterio 11 en vigencia y linaje. [Pruebas CE-004](../tests/test_ce004.py). |
| 13 · Documentación y migración | Implementado y verificado | Migración incremental 6, copia íntegra del contrato y documentación en [ADR 0005](adr/0005-modelado-de-complejidad.md) y [marco de complejidad](COMPLEXITY_FRAMEWORK.md). |

## CE-005 v1.0.0 · Auditoría funcional

La revisión del texto íntegro confirma una implementación parcial y supervisada. AU0/AU1, persistencia, abstención, TCE simulado y revisión humana están disponibles. La autonomía delegada, la bandeja consolidada, los planes dependientes y el presupuesto externo siguen pendientes. [Auditoría de las 21 secciones](CE-005_AUDIT.md).

## Cotejo histórico de continuidad

Las siguientes tablas preservan el cotejo previo del código de `4346af7`. El dictamen funcional vigente aparece al inicio. [CE-004 v1.0.0](contracts/CE-004.md).

### CE-004 · Complejidad, contingencia e incertidumbre

| Sección | Archivo o función | Estado | Evidencia y brecha |
| --- | --- | --- | --- |
| 1 · Principio fundacional | `epistemic.py`, `research.py`, `evidence.py` y `operations.py` | Parcialmente implementado | Se conservan contradicciones, incertidumbres y alternativas y pasan las regresiones. El repertorio para tratar la complejidad sigue incompleto. |
| 2 · Perfil multidimensional | `epistemic.profile`, `Research.object_status` y `Research.review` | Parcialmente implementado | Perfil, decisiones, fundamentación, controversia y condiciones de revisión versionados. Faltan alcance social, territorial y temporal y perspectiva teórica estructurados en el perfil. |
| 3 · Segundo orden | `epistemic.profile` y `Research.object` | Parcialmente implementado | Conserva observador, posición, selección y puntos ciegos textuales. Faltan observador tipado, distinciones, categorías, contexto, referencias, límites y vínculo explícito entre observaciones. La prueba focal verificó que el marco omite los campos enviados para distinciones y objeto observado. |
| 4 · Incertidumbres | `epistemic.profile` | Parcialmente implementado | Admite varias entradas de cinco tipos generales. Faltan los ocho tipos normativos y la justificación, consecuencias, operaciones y condiciones por entrada. La prueba focal confirmó que se rechazan ignorancia, incertidumbre estadística, ambigüedad semántica y contingencia como tipos. |
| 5 · Fundamentación multivaluada | `epistemic.grounding`, `evidence.relationship` y `Research.alert_review` | Parcialmente implementado | Se verificaron coexistencia, procedencia, comparabilidad por método, alcance y base y alertas sin alterar la autorización en `test_comparable_relations_and_review_alert_preserve_authorization`. Los vínculos probatorios apuntan a afirmaciones. El resumen `undetermined` se usa con grupos vacíos y con grupos de posturas de alcances distintos. Los detalles preservan la diferencia. Motor general postergado. |
| 6 · Conjuntos difusos | `docs/contracts/CE-004.md` | Diseñado, pendiente de implementación | El contrato propone entidades y criterios. Faltan modelo ejecutable y calibración demostrativa. Calibración avanzada postergada. |
| 7 · Análisis configuracional | `docs/contracts/CE-004.md` | Diseñado, pendiente de implementación | El contrato enumera casos, condiciones y configuraciones. Falta su representación ejecutable. Motor fsQCA postergado. |
| 8 · Relaciones complejas y temporalidad | `research.RELATIONS` y `Research.link` | Parcialmente implementado | Los vínculos conservan versiones y estado. La prueba focal guardó un ciclo genérico sin crear tareas. Faltan relaciones tipadas y temporalidad para los fenómenos descritos. Simulación dinámica postergada. |
| 9 · Orquestador | `Adaptive.frontier`, `Adaptive.select` y `Operations.recommend` | Parcialmente implementado | Prioriza, conserva controversias en el diagnóstico y puede abstenerse. Faltan los cinco movimientos explícitos, consecuencias previstas y archivo de alternativas secundarias. |
| 10 · KnowledgeEvent | `research.ADVANCES`, `Research.event` y `Research.review` | Parcialmente implementado | Conserva AV01–AV08 y revisión humana. Faltan la correspondencia explícita y las pruebas para los siete avances enumerados. |
| 11 · Prioridad inmediata | `epistemic.profile` y `grounding` | Parcialmente implementado | Perfil, alternativas textuales y fundamentación disponibles. La tipología y el segundo orden requieren ampliación. |
| 12 · Aceptación | `tests/test_continuity.py`, `tests/test_evidence.py` y prueba focal | Parcialmente implementado | Pasan las 26 pruebas de regresión. El estado por criterio figura abajo. |
| 13 · Documentación | `docs/contracts/CE-004.md`, esta matriz y ADR 0004 | Parcialmente implementado | Copia íntegra verificada por SHA-256. Quedan pendientes la documentación temática y el ADR de las decisiones de modelado CE-004 que correspondan. |

| Criterio de aceptación del `12 | Estado local |
| --- | --- |
| 1 · Hipótesis autorizada con evidencia insuficiente | Verificado en prueba aislada. Una hipótesis autorizada conserva fundamentación indeterminada sin grupos de evidencia. |
| 2 · Coexistencia favorable y contraria | Verificado en `test_comparable_relations_and_review_alert_preserve_authorization`. |
| 3 · Ausencia separada de refutación | Verificado en prueba aislada. Sin vínculos, el perfil queda `undetermined` con grupos vacíos y sin postura contraria. |
| 4 · Distinciones diferentes entre observaciones | Pendiente. El marco no persiste distinciones. |
| 5 · Una observación examina otra | Parcial. Existen referencias genéricas. Falta el vínculo semántico de segundo orden. |
| 6 · Incertidumbres diferenciadas | Parcial. Se guardan cinco categorías generales. Falta la tipología normativa con sus campos. |
| 7 · Ausencia de dato en pertenencia difusa | Pendiente del modelo opcional. |
| 8 · Pertenencia difusa separada de certeza | Pendiente del modelo opcional. |
| 9 · Relaciones causales propuestas | Parcial. Existen hipótesis y revisión humana. Falta una relación causal tipada con su estatuto. |
| 10 · Retroalimentación sin bucle de ejecución | Parcial. Se verificaron aristas inversas sin tareas. Falta la retroalimentación tipada. |
| 11 · Controversias recuperables | Verificado en `test_vigency_and_controversy_keep_the_history`. |
| 12 · Conservar complejidad sin forzar resolución | Parcial. El diagnóstico conserva controversias y admite abstención. Falta la cobertura de los cinco movimientos. |

### CE-005 · Capacidad adaptativa y autonomía investigativa

| Requisito disponible | Archivo y función | Prueba o evidencia | Estado | Brecha |
| --- | --- | --- | --- | --- |
| Original v1.0.0 y cotejo de secciones | `docs/contracts/CE-005.md` | Versión anunciada en el mandato | Bloqueado | Incorporar texto íntegro para verificar la correspondencia por sección. |
| Planificación versionada y selección de alternativas | `Adaptive.diagnose`, `cognitive_candidates` y `queue_cognitive` | Abstención histórica, nuevas versiones y alternativas OP01/OP05 en `test_abstention_reopening_alternatives_and_review` | Parcialmente implementado | Plan supervisado y limitado a la ruta documental. El contraste autónomo permanece pendiente. |
| Integración con TCE y memoria de operaciones | `ResearchOrchestrator.select_cognitive`, `reserve`, `finish` y `Adaptive.record_task` | Ciclo, tarea, ejecución simulada, propuesta y resultado enlazados. Repetición de la misma alternativa rechazada | Implementado y verificado | TCE real condicionado a autorización. |
| Detención, abstención y reapertura | `Adaptive.assess_sources` y `decide` | Metadatos rechazados como pasajes, reapertura con resumen consultado, cancelación de una tarea pendiente y límite agotado | Implementado y verificado | La reapertura temprana usa insumos nuevos. Después de una propuesta, exige decisión humana y alternativa disponible. |
| Presupuestos y permisos efectivos | `Adaptive.charter`, `Research.access`, `CognitiveEngine.request` y `ResearchOrchestrator.current_authorization` | Revisor sin derecho a preparar, dos tareas como máximo en el caso probado, política versionada y modo real bloqueado | Implementado y verificado | El control de costo y tokens de un proveedor externo es un trabajo posterior a la autorización. |
| Autoridad humana | `Adaptive.decide` y `Research.review` | La reapertura queda bloqueada con una propuesta pendiente. El revisor la resuelve desde el núcleo | Implementado y verificado | Las conclusiones se incorporan mediante revisión del KnowledgeEvent. |
| Lectura documental y suficiencia según objetivo | `documents.py`, `Adaptive.assess_sources` y `web/app.js` | Captura manual, consulta explícita, pasaje verificable, paráfrasis y memo derivado. Un resumen permite delimitar la pregunta | Implementado y verificado | La pertinencia para cada afirmación exige evaluación humana. La captura manual recibe texto. |
| Adaptador real de TCE | Puerto `CognitiveAdapter` y prevalidación en `select_cognitive` | `test_tce_real_requires_authorization_before_queue` | Bloqueado | Autorizar proveedor, modelo, costo, operación y contexto transmisible. |
| Continuidad experimental de VEE-002 | [Protocolo VEE-002](contracts/VEE-002.md) | Abstención histórica y pruebas de reapertura en base temporal | Parcialmente implementado | Consulta justificada por el investigador, análisis real, contraste y revisión de una eventual propuesta. |

## Línea base AT-002 y TCE-001

| Requisito | Componente y archivo | Prueba de aceptación | Estado | Brecha |
| --- | --- | --- | --- | --- |
| CE-001 · Objetos y decisiones versionados | Núcleo, `research.py` | HTTP, reinicio, revisión, concurrencia y versión posterior en `tests/test_flow.py` | Verificado | Cotejar original versionado. |
| CE-001 · Vigencia y controversia | Proyección y vínculos, `research.py` | `test_vigency_and_controversy_keep_the_history` | Verificado | Hitos y madurez metodológica pendientes en la línea base. |
| CE-002 · Clasificación y relación de evidencia | `evidence.py` y `research.py` | Identidad de evidencia, revisión de vínculo y rechazo de fundamento empírico simulado en `tests/test_evidence.py` | Verificado | Cotejar original versionado. |
| CE-002 · Validez, dependencias, divergencias y triangulación | `evidence.py` | Validez configurable, abstención, triangulación y derivación a evento en `tests/test_evidence.py` | Verificado | Cobertura de navegador parcial. |
| CE-003 · Contratos, operaciones y linaje | `operations.py` | Catálogo, permisos cruzados, reformulación, abducción y revisión en `tests/test_operations.py` | Verificado para capacidades implementadas | Funcionalidad según catálogo. |
| CE-004 · Perfil por versión de objeto | `epistemic.py` y `research.py` | Alta HTTP con referencia a versión en `test_profile_permissions_and_bibliographic_cycle` | Verificado para el incremento | El perfil opera por API. El cotejo v1.0.0 identifica dimensiones pendientes. |
| CE-004 · Incertidumbres y fundamentaciones | `epistemic.py` | Incertidumbre causal y fundamentaciones coexistentes en `tests/test_at002.py` | Verificado para rutas ejemplificadas | Evaluar cobertura de todas las dimensiones contra CE-004. |
| CE-004 · Segundo orden, alternativas y condiciones de revisión | `epistemic.py` | Observador, posición, selección, alternativas y condición en `tests/test_at002.py` | Implementados y ejercitados | Reevaluación automática y validación normativa pendientes. |
| CE-005 · ResearchCharter y AutonomyPolicy | `Adaptive.charter` en `adaptive.py` | Versión, preguntas autorizadas, AU0/AU1 y catálogos en `tests/test_at002.py` | Verificado para supervisión | Falta CE-005 íntegro. |
| CE-005 · ResearchStateSnapshot y ResearchFrontierItem | `Adaptive.diagnose` y `frontier` | Diagnóstico repetible y selección por vacío en prueba HTTP y VEE-002 | Verificado para ruta bibliográfica | Replanificación y resolución asistida de controversias pendientes. |
| CE-005 · OperationCandidate, OperationSelector y AdaptiveCycle | `adaptive.py` y `orchestrator.py` | Selección, abstención y examen de fuentes en `tests/test_at002.py` y VEE-002 | Parcial | Actualmente el ciclo despacha búsquedas. Análisis y contraste requieren conexión con el motor. |
| CE-005 · Permisos y detención | `research.py`, `server.py`, `adaptive.py` | Límites entre investigador y revisor, consentimiento y abstención en `tests/test_at002.py` | Verificado para las acciones probadas | Presupuesto de proveedor real y control de ejecución continua pendientes. |
| AT-001 · Reserva, concurrencia y recuperación | `orchestrator.py` | Cercado, concurrencia HTTP, expiración y no repetición de llamadas ambiguas en `tests/test_flow.py` | Verificado localmente | Ruta real probada con adaptador de prueba. |
| AT-002 · Integración continua | `.github/workflows/ci.yml` | Suite, sintaxis y Chromium ejecutados en copia aislada de Windows | Local verificado, GitHub bloqueado | Resolver facturación y repetir en Ubuntu 24.04. |
| AT-002 · Archivo normativo | `docs/contracts/` | Índice y texto recibido de AT-002 | Parcial | Incorporar los originales indicados en el índice. |
| VEE-001 · Lecturas, Jensen, relación con KE-002 y revisión | `vee001.py`, `research.py` | Idempotencia, clasificación, triangulación, operación propuesta y verificación en Chromium | Verificado localmente | Decisión científica del investigador. |
| AT-002 · OpenAlex y Crossref | `bibliography.py` y `server.py` | Respuestas HTTP reales, procedencia diferenciada, inscripción explícita y HTTP 429 simulado | Ambos operativos para fichas | Consulta de pasajes y cobertura bibliográfica sistemática posteriores. |
| VEE-002 · Ciclo interno hasta registro y detención | `adaptive.py`, `bibliography.py`, `web/app.js` | Ejecución real mediante la API y abstención con solo metadatos | Parcial con evidencia real | Faltan análisis, contraste, propuesta, revisión y proveedor cognitivo autorizado. |

## Aceptación de la decisión arquitectónica

| Criterio | Evidencia | Estado |
| --- | --- | --- |
| 1 · Arranque autónomo | Copia aislada, Python 3.11.7 sin paquetes y servidor local en navegador | Verificado |
| 2 · Operación aislada | OP01 y OP05 a través de la cola y el motor en `tests/test_at002.py` | Verificado con simulación |
| 3 · Operación compartida | Analista y metodólogo comparten OP01 en la misma prueba | Verificado con simulación |
| 4 · Cambio de proveedor sin modificar el núcleo | Contrato `ProviderResult` y sustitución de adaptador en pruebas locales | Verificado en la interfaz. Interoperabilidad remota pendiente |
| 5 · Contexto autorizado | Verifica conjunto de versiones entregadas y rechaza referencias externas al contexto | Verificado |
| 6 · Rechazo de salida inválida | `test_cognitive_vertical_restricts_context_and_preserves_review` y regresión de cola | Verificado |
| 7 · Procedencia simulada | Resultado, evento y propagación a fundamentos | Verificado |
| 8 · Propuesta y autoridad humana | La identidad de agente obtiene 403 al intentar revisar | Verificado |
| 9 · Selección o abstención | Ejercicios de TCE y diagnóstico adaptativo, más abstención VEE-002 | Verificado para rutas actuales |
| 10 · Regresiones | Suite Python y recorrido con Chromium | Verificado localmente |
