# Modelo de dominio

ResearchProject y membresía determinan el alcance de lectura y escritura. KnowledgeObject representa ResearchQuestion, ResearchLine, Reflection, Source, SourceFragment, TheoreticalConcept, EmpiricalObservation, Hypothesis, AnalyticalMemo, Claim y Controversy. EvidenceLink apunta a dos versiones y tiene revisión propia. KnowledgeEvent guarda referencias, contraevidencia, operación, limitaciones, consecuencias y la transformación anterior y posterior. ResearchDecision y AuditEvent conservan acciones humanas y operativas.

ResearchTask y AgentRun son persistentes. AgentDefinition vive en el catálogo versionado con el código. Los registros usan proyecto, ID estable, versión, fecha y autor. El alta de una versión preserva la anterior. Cada referencia identifica un objeto y una versión del mismo proyecto. Una verificación de fuente es una declaración humana con localizador y método registrado como texto.

SQLite usa tablas por agregado con claves relacionales y cuerpo JSON. La capa de dominio comprueba las referencias y el servidor aplica membresía. Las categorías de procedencia son interna, externa pendiente y externa marcada como verificada por un humano. La simulación tiene procedencia propia en eventos y ejecuciones.

CE-002 agrega perfiles, evaluaciones de validez y casos de triangulación versionados. El catálogo de naturalezas y funciones se valida en el servicio de evidencia. CE-003 agrega ejecuciones de operaciones con contrato versionado, perfil, estado y antecesores. Las versiones de conceptos reutilizan KnowledgeObject. El linaje conecta objetos, fuentes, operaciones, eventos, controversias y decisiones.

El perfil epistemológico apunta a una versión de KnowledgeObject. Registra incertidumbres diferenciadas, fundamentaciones, observación de segundo orden, interpretaciones alternativas y condiciones de revisión. La vigencia y la controversia se consultan en la proyección existente.

ResearchCharter y su AutonomyPolicy se guardan en `charters`. AdaptiveCycle conserva su ResearchStateSnapshot, entradas de frontera, operaciones candidatas, selección, motivo y estado en `cycles`. El catálogo conserva cada consulta, resultados y registros explícitos de fuentes en `bibliography`. Los niveles de acceso de catálogo describen el contenido recuperado. La incorporación de pasajes y vínculos de evidencia usa las entidades del núcleo.

La migración 5 agrega `documents`. Una captura vincula una versión de fuente con un resumen o cuerpo de texto, localizador, origen, fecha y hash. La confirmación de consulta crea un fragmento que conserva el pasaje literal, su localizador y una paráfrasis opcional. Una interpretación se registra como memo derivado. El perfil epistemológico conserva referencias exactas a los vínculos revisados y recibe alertas separadas de la decisión de incorporación.

CE-004 amplía `epistemic` con alcance, perspectivas, observaciones versionadas, fundamentación por grupo comparable y suficiencia revisada. Los marcos viven en el KnowledgeObject de tipo observación. Los vínculos complejos conservan alcance y estatuto. La migración 6 agrega `complexity_plans`, `fuzzy_sets`, `memberships` y `configurations`. [Decisión de modelado](adr/0005-modelado-de-complejidad.md).
