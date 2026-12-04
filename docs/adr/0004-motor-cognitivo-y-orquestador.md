# ADR 0004 · Motor cognitivo y orquestador independientes

Decisión del 3 de diciembre de 2026.

TrazaClara Research opera como aplicación autónoma. Usa Python, su propio servicio HTTP, SQLite y una interfaz estática. La experiencia de TheoGen sirve de referencia. Toda reutilización futura se justifica mediante ADR, con una interfaz desacoplada del backend, el arranque, la base de datos y los servicios históricos de TheoGen.

- El **Epistemic Core** conserva objetos, evidencia, incertidumbres, vigencia, controversias, relaciones, decisiones y eventos. `research.py`, `evidence.py`, `epistemic.py` y `operations.py` implementan las representaciones y reglas de dominio.
- El **TrazaClara Cognitive Engine (TCE)** construye y ejecuta operaciones intelectuales con insumos autorizados. Devuelve propuestas estructuradas para revisión. `cognitive.py` y los contratos de `operations.py` sostienen el incremento OP01/OP05.
- El **Adaptive Research Orchestrator** amplía `ResearchOrchestrator` con diagnóstico, frontera y selección del proyecto. Aplica los permisos, reserva recursos operativos y valida la vigencia de la reserva antes de persistir. La incorporación científica corresponde al investigador autorizado.

Las tres responsabilidades comparten proceso y SQLite. Las reglas de permisos, estados y presupuestos se ejecutan de forma determinista. Las capacidades generativas entran por el puerto de adaptación. Los cálculos críticos futuros tienen una implementación determinista. La selección asistida, la validación y la propuesta conservan procedencia y revisión.

TCE es un nombre provisional. El primer incremento prueba la interfaz con simulación y contratos OP01/OP05. La configuración real se habilita únicamente con autorización de contexto, proveedor, modelo y presupuesto. [Alcance y verificación](../COGNITIVE_ENGINE.md).
