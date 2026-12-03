# Modelo de dominio

ResearchProject y membresía determinan el alcance de lectura y escritura. KnowledgeObject representa ResearchQuestion, ResearchLine, Reflection, Source, SourceFragment, TheoreticalConcept, EmpiricalObservation, Hypothesis, AnalyticalMemo, Claim y Controversy. EvidenceLink apunta a dos versiones y tiene revisión propia. KnowledgeEvent guarda referencias, contraevidencia, operación, limitaciones, consecuencias y la transformación anterior y posterior. ResearchDecision y AuditEvent conservan acciones humanas y operativas.

ResearchTask y AgentRun son persistentes. AgentDefinition vive en el catálogo versionado con el código. Los registros usan proyecto, ID estable, versión, fecha y autor. El alta de una versión preserva la anterior. Cada referencia identifica un objeto y una versión del mismo proyecto. Una verificación de fuente es una declaración humana con localizador y método registrado como texto.

SQLite usa tablas por agregado con claves relacionales y cuerpo JSON. La capa de dominio comprueba las referencias y el servidor aplica membresía. Las categorías de procedencia son interna, externa pendiente y externa marcada como verificada por un humano. La simulación tiene procedencia propia en eventos y ejecuciones.

CE-002 agrega perfiles, evaluaciones de validez y casos de triangulación versionados. El catálogo de naturalezas y funciones se valida en el servicio de evidencia. CE-003 agrega ejecuciones de operaciones con contrato versionado, perfil, estado y antecesores. Las versiones de conceptos reutilizan KnowledgeObject. El linaje conecta objetos, fuentes, operaciones, eventos, controversias y decisiones.
