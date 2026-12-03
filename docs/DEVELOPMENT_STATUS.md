# Estado de desarrollo

## Implementado y verificado

- Sprint 0. TrazaClara comenzó vacío y carecía de repositorio Git inicializado. La inspección de TheoGen confirmó una copia con modificaciones locales. La prueba focal de su router terminó con 3 pruebas aprobadas y una advertencia de configuración de Qdrant. TheoGen se mantuvo como referencia local de arquitectura.
- Sprint 1. Proyecto, membresía, objetos y relaciones tipadas, fuentes y fragmentos, historial y revisión epistemológica transaccional. Aceptación concurrente, reinicio del proceso y alertas por cambios de evidencia probados con almacenamiento temporal.
- Sprint 2. Interfaz local con escritorio, cuaderno, fuentes, preguntas, objetos, propuestas, historial y actividad. El flujo principal pasó en Chromium. El piloto conserva dos eventos exploratorios pendientes y ejercicios conceptuales.
- Sprint 3. Cola SQLite, encolado en altas API pertinentes, abstención, resultados normalizados, simulación explícita y tres intentos como máximo. El adaptador no usa red ni servicios pagados.
- CE-002. Clasificación multidimensional de registros, relaciones de evidencia con función, evaluación de validez, triangulación con dependencias, resultados múltiples y derivación a una propuesta AV.
- CE-003. Catálogo de 19 operaciones, seis capacidades prioritarias y OP16 sobre CE-002. El flujo de problematización, conceptualización, crítica, reformulación e incorporación conserva sus antecedentes versionados. Se verificó actualización de una base con esquema 1 al esquema 3.
- Suite local. 13 pruebas Python aprobadas. Prueba de navegador aprobada en Chromium. Sintaxis JavaScript comprobada.

## Implementado, pendiente de verificación

La interfaz permite capturar perfiles, validez y casos de triangulación, así como consultar el linaje. La suite HTTP prueba estos contratos. La prueba de navegador verifica navegación, problematización hasta revisión y el flujo principal de incorporación. Falta recorrer en navegador todas las transiciones alternativas y variantes de captura.

## Parcialmente implementado

- Sprint 3. El ejecutor de cola se acciona explícitamente. No hay worker continuo ni API de dependencias entre tareas.
- Sprint 4. Fuentes, fragmentos manuales, verificación humana declarada, contraste, vínculos y alertas. Quedan pendientes la consulta bibliográfica externa y el procesamiento de archivos originales.
- La administración de membresías, las políticas de retención operativa y la eliminación auditada quedan pendientes. El escritorio presenta indicadores descriptivos. La madurez metodológica y los hitos todavía carecen de un modelo propio.

## Diseñado, pendiente de implementación

PostgreSQL, adaptador real de TheoGen, proyecciones de grafo y búsqueda semántica, otros espacios del producto y operaciones marcadas como futuras. CE-005 quedó fuera de este incremento por indicación del usuario.

## Bloqueado

- CE-004. Falta el contrato. No se atribuyen requisitos ni se declara compatibilidad.
- PostgreSQL local. `psql` no estaba en PATH y el daemon Docker no estaba accesible. Se usó SQLite conforme al ADR.

## Comandos

- Inicio y migraciones locales con `python -B server.py --seed`. El servicio aplica migraciones al abrir la base. Consulte [README](../README.md).
- Pruebas con `python -B -m unittest discover -s tests -v`.
- Sintaxis con `node --check web/app.js` y `node --check tests/browser.cjs`.
- Flujo en navegador con `node tests/browser.cjs`. Use `TRAZACLARA_PLAYWRIGHT` y `TRAZACLARA_CHROMIUM` si Playwright y Chromium están instalados fuera de TrazaClara.
- Línea base TheoGen desde `Teogen/backend` con `../.venv/Scripts/python.exe -B -m pytest -p no:cacheprovider tests/test_model_router_format.py`.

## Próximas operaciones

Aplicar CE-004 al recibir el contrato y mantener las prioridades de persistencia, seguridad y orquestación del [backlog](NEXT_STEPS.md).
