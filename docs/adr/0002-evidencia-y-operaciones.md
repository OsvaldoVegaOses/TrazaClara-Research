# ADR 0002 · Evidencia, triangulación y operaciones versionadas

Se mantiene SQLite y el modelo de registros versionados. La migración 2 agrega perfiles, evaluaciones y casos. La migración 3 agrega ejecuciones de operaciones. Las clasificaciones y metadatos nuevos son extensiones del cuerpo de objetos y relaciones, con lectura de registros anteriores sin reescritura.

Los perfiles configuran dimensiones y definiciones operativas. El catálogo de definiciones y las asociaciones de permisos se versionan con el código. Las operaciones anteriores se conservan mediante referencias entre versiones. No se crea un concepto paralelo a KnowledgeObject. OP16 referencia un caso CE-002 y lee sus resultados. Las decisiones de un caso, operación o evento usan la misma bitácora.

La simulación usa plantillas y mantiene su procedencia. El software conserva resultados visibles y argumentos registrados, sin requerir trazas privadas de modelos.
