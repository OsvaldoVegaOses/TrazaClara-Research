# TrazaClara Cognitive Engine

TCE-002 añade el transporte OpenAI Responses para OP01 en AU1. El perfil proyecta la pregunta central y los pasajes públicos confirmados, construye los bytes canónicos y exige una autorización de un solo uso vinculada a su huella. La reserva conserva la procedencia de la solicitud y el recibo de ejecución. Las decisiones epistemológicas siguen a cargo del núcleo y la revisión humana. [Alcance y preparación](TCE-002_IMPLEMENTATION.md).

TCE ejecuta operaciones cognitivas de investigación social. El flujo TCE-001 va del objeto versionado a una solicitud OP01 u OP05, la reserva, el adaptador, la validación y una propuesta que el investigador puede revisar. Las pruebas ejercitan ambos códigos y el navegador recorre OP01.

| Responsabilidad | Interfaz actual | Alcance |
| --- | --- | --- |
| ContextBuilder | `CognitiveEngine.request` y `context` | Resuelve versiones del proyecto, incorpora objetivo, marco teórico indicado y restricciones de la constitución. Selecciona hasta 12 objetos y 12.000 caracteres de contexto. |
| WorkingMemory y EpistemicMemory | Contexto por ejecución y lecturas de `Research` | Recuperación explícita de objetos versionados. Preguntas, afirmaciones, controversias, fuentes y pasajes se pueden seleccionar como insumos. La recuperación automática de estado especializado sigue pendiente. |
| OperationRegistry | `operations.CATALOG`, `AGENT_OPERATIONS` y perfil metodológico | Mantiene definición y permisos por agente. Analista y metodólogo comparten OP01. OP05 se prueba con analista. |
| CognitiveExecutor | `CognitiveEngine.execute` | Consume la solicitud y el contexto. El adaptador recibe datos, sin conexión SQLite ni capacidad de escritura. `ProviderResult` normaliza salida, consumo y costo. |
| OutputValidator | `validate_operation` y `validate_output` | Comprueba forma, códigos, límites estructurales, referencias autorizadas y revisión. Devuelve propuestas, justificaciones, alternativas, contraevidencia, incertidumbres y limitaciones. |
| PerspectiveManager | Marco teórico explícito de la solicitud | El investigador elige las perspectivas. Su gestión y comparación sistemática quedan pendientes. |
| AnomalyDetector, HypothesisGenerator y EpistemicCritic | Catálogo CE-003 y operaciones manuales o simuladas según el código | Quedan fuera del incremento operativo del TCE. |

La solicitud registra proyecto, operación y versión, agente, objetivo, contexto versionado, marco, restricciones, herramientas permitidas y presupuesto. El incremento admite cero herramientas externas y cero costo para TCE. La salida almacena las justificaciones examinables previstas por contrato. Se descartan campos adicionales como el razonamiento privado.

El orquestador aplica permisos de ejecución, controla reintentos, conserva procedencia por modo y materializa únicamente propuestas. La revisión y los cambios de vigencia usan las transiciones del núcleo. El estado y los permisos se evalúan con reglas explícitas.

El puerto `CognitiveAdapter` declara modo, proveedor, modelo y una interfaz de ejecución independiente del proveedor. El servidor comprueba el modo antes de preparar y reservar el trabajo. La integración real se mantiene cerrada hasta autorizar proveedor, modelo, presupuesto, operaciones y contexto transmisible. Las inyecciones locales verifican el contrato de adaptación y el cercado de resultados. Los resultados de catálogos y repositorios públicos pertenecen a la integración documental. [Matriz de aceptación](CONTRACT_STATUS.md).
