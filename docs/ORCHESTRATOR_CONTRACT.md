# Contrato del orquestador

El registro por API deja un acontecimiento persistente en auditoría. Los tipos compatibles pasan al encolado automático sobre una versión concreta. La solicitud explícita reutiliza esa tarea cuando ya existe. El catálogo determina el agente por tipo. Las solicitudes explícitas sin agente, los textos insuficientes y los duplicados se registran como abstenciones.

La ejecución local es explícita. Tres intentos como máximo. Cada tarea se identifica por proyecto, objeto y versión. La repetición de una tarea completada devuelve el resultado guardado. Un savepoint revierte resultados incompletos y conserva la transición de reintento o fallo. Los resultados no vuelven a entrar en la cola automáticamente.

El worker autónomo, el despacho durable a partir de todos los acontecimientos y las dependencias entre tareas están pendientes. Un proveedor remoto requiere ejecutar fuera de la transacción SQLite y revalidar versiones al persistir.

CE-002 registra propuestas de relaciones, solicitudes de evaluación, autorizaciones y resultados de triangulación, dependencias, divergencias y necesidad de revisión. La asistencia explícita sobre un caso autorizado compara metadatos de método, escala y unidad. Registra preguntas de contraste y dependencias como asistencia simulada. El investigador registra los resultados.

CE-003 recomienda operaciones habilitadas por tipo de objeto y perfil del proyecto. La recomendación puede abstenerse. Una ejecución conserva sus insumos, dependencias y transiciones. Las simulaciones explícitas de OP01 y OP17 comprueban el permiso del agente y dejan el resultado para revisión humana.
