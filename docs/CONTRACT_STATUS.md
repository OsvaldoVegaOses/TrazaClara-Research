# Matriz de implementación y verificación

La revisión inicial se basó en `10131d97` y el incremento AT-002/TCE-001. La auditoría de continuidad del 4 de diciembre de 2026 parte de `732c4c6`. [Registro de contratos](contracts/README.md).

## Continuidad CE-004 y CE-005

El mandato identifica los dos contratos como v1.0.0. Los originales íntegros y sus secciones normativas no están disponibles. Las siguientes filas se limitan a los requisitos explícitos del mandato. La incorporación documental y el cotejo por sección normativa quedan bloqueados hasta recibir los archivos.

### CE-004 · Complejidad, contingencia e incertidumbre

| Requisito disponible | Archivo y función | Prueba o evidencia | Estado | Brecha |
| --- | --- | --- | --- | --- |
| Original v1.0.0 y cotejo de secciones | `docs/contracts/CE-004.md` | Versión anunciada en el mandato | Bloqueado | Incorporar texto íntegro para verificar la correspondencia por sección. |
| Perfil, incertidumbres, segundo orden y alternativas | `epistemic.py`, `profile` | `test_profile_permissions_and_bibliographic_cycle` y prueba CE-004 | Implementado y verificado | Cobertura de dimensiones según el texto íntegro pendiente. Captura por API. |
| Fundamentación favorable, contraria, coexistente o indeterminada | `epistemic.grounding` y `evidence.relationship` | Relaciones aceptadas, pendientes, de otra afirmación y de otro alcance en `test_comparable_relations_and_review_alert_preserve_authorization` | Implementado y verificado | Agrupación conservadora por método, alcance y base. La comparabilidad sustantiva entre diseños distintos requiere revisión explícita. |
| Estatuto, controversia, incertidumbre y autorización diferenciados | `research.object_status`, `Research.review` y `epistemic.profile` | La prueba CE-004 conserva una afirmación autorizada y controvertida, su decisión y su incertidumbre causal | Implementado y verificado | La proyección y el perfil se consultan por separado. |
| Revisión por cambios de evidencia o relaciones | `Research.alert_review`, `Research.review_link` y `epistemic.alert_profiles` | Alerta con condiciones de la versión afectada. El evento y la autorización conservan su estado | Implementado y verificado | Las condiciones del investigador permanecen como texto para decisión humana. |
| Lógica difusa, fsQCA y simulación compleja | Alcance del mandato | Fuera del incremento | Postergado conforme al contrato | Requiere un incremento autorizado. |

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
| CE-004 · Perfil por versión de objeto | `epistemic.py` y `research.py` | Alta HTTP con referencia a versión en `test_profile_permissions_and_bibliographic_cycle` | Verificado para el incremento | Falta CE-004 íntegro. El perfil opera por API. |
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
