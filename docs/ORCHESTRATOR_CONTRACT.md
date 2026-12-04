# Contrato del orquestador

El registro por API deja un acontecimiento persistente en auditoría. Los tipos compatibles pasan al encolado automático sobre una versión concreta. La solicitud explícita reutiliza esa tarea cuando ya existe. El catálogo determina el agente por tipo. Las solicitudes sin agente y los duplicados exactos se registran como abstenciones con su motivo. Una reflexión breve puede entrar en cola.

La ejecución local es explícita. Cada tarea se identifica por proyecto, objeto y versión. La repetición de una tarea completada devuelve el resultado guardado. La reserva transaccional contiene el identificador del intento y el contexto autorizado. El adaptador se ejecuta fuera de la transacción. Una segunda transacción valida las referencias, comprueba la reserva y persiste el resultado junto con las propuestas. Un savepoint revierte propuestas parciales. Tras un fallo o vencimiento, la simulación puede reintentarse hasta completar tres intentos. El vencimiento o fallo de un adaptador real requiere revisión y no dispara llamadas adicionales.

El worker autónomo, el despacho durable a partir de todos los acontecimientos y las dependencias entre tareas están pendientes. La aplicación arranca con simulación local. La interfaz de adaptación registra modo, proveedor, modelo, contexto y consumo declarado cuando está disponible.

El diagnóstico adaptativo usa una constitución versionada, preguntas, controversias vigentes, eventos pendientes y pasajes del proyecto. AU0 se abstiene de recomendar. AU1 recomienda bajo supervisión. La búsqueda exige membresía, catálogo autorizado, versión vigente de la constitución y confirmación de consulta pública. El examen documental registra la pregunta, objetivo y versiones consultadas. Puede abstenerse o proponer OP01 y OP05 como alternativas.

La selección explícita prepara una tarea simulada de TCE. El ciclo conserva selección, tarea, ejecución y propuestas en su historial. La constitución limita las operaciones y el número de tareas por ciclo. La reserva conserva los límites de contexto e intentos. El revisor puede detener una tarea que aún está en cola o reabrir con una alternativa dentro del presupuesto después de resolver las propuestas pendientes. La incorporación científica sigue las transiciones humanas de KnowledgeEvent. El despacho de contraste y la ejecución cognitiva real siguen pendientes.

La preparación de OP01/OP05 conserva la versión de operación, las referencias exactas y las restricciones autorizadas. La ejecución pasa por la reserva existente. Los cambios de constitución o de habilitación metodológica detienen las solicitudes nuevas ya preparadas. [TCE](COGNITIVE_ENGINE.md).

El flujo de recomendaciones CE-004 registra cinco movimientos, propósito, insumos, consecuencias y condiciones de detención. Conserva los conflictos y permite archivar alternativas secundarias con su motivo y versión. Es un flujo de recomendación supervisada. La reserva y los eventos de ejecución siguen en la cola. [Marco de complejidad](COMPLEXITY_FRAMEWORK.md) · [Auditoría CE-005](CE-005_AUDIT.md).

CE-002 registra propuestas de relaciones, solicitudes de evaluación, autorizaciones y resultados de triangulación, dependencias, divergencias y necesidad de revisión. La asistencia explícita sobre un caso autorizado compara metadatos de método, escala y unidad. Registra preguntas de contraste y dependencias como asistencia simulada. El investigador registra los resultados.

CE-003 recomienda operaciones habilitadas por tipo de objeto y perfil del proyecto. La recomendación puede abstenerse. Una ejecución conserva sus insumos, dependencias y transiciones. Las simulaciones explícitas de OP01 y OP17 comprueban el permiso del agente y dejan el resultado para revisión humana.
