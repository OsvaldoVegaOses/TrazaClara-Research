# Estado de desarrollo

## VEE-001 · Piloto bibliográfico

La primera búsqueda fue dirigida por concepto y título. Se usaron las consultas `Appadurai capacity to aspire navigational capacity`, `Genicot Ray Aspirations and Inequality 2017` y `Robert Jensen perceived returns to education demand schooling Dominican Republic`. Se seleccionaron obras primarias con pasajes públicos y localizables para contrastar dos enfoques conceptuales con un resultado empírico. El corpus es intencional.

- Appadurai (2004), p. 68 impresa. Capacidad cultural para explorar y ensayar vías hacia el futuro. [Capítulo en Culture and Public Action](https://documents1.worldbank.org/curated/en/243991468762305188/pdf/298160018047141re0and0Public0Action.pdf#page=85).
- Genicot y Ray (2017), p. 490. Formación social de umbrales aspirados dentro de un modelo económico. [Artículo](https://pages.nyu.edu/debraj/Papers/GenicotRayAsp.pdf#page=3).
- Jensen (2010), pp. 518, 539–540 y 545. Cambios en retornos percibidos y en escolaridad, con cautelas sobre diferencias por ingreso y población estudiada. [Introducción](https://www.povertyactionlab.org/sites/default/files/research-paper/518%20perceived%20returns%20to%20schooling%20QJE2010.pdf#page=4) · [Resultados por ingresos](https://www.povertyactionlab.org/sites/default/files/research-paper/518%20perceived%20returns%20to%20schooling%20QJE2010.pdf#page=25) · [Discusión](https://www.povertyactionlab.org/sites/default/files/research-paper/518%20perceived%20returns%20to%20schooling%20QJE2010.pdf#page=31).

`python -B server.py --seed-vee` carga el caso de forma idempotente. Registra tres fichas, tres paráfrasis localizadas, tres vínculos y `KE-VEE-001` con referencia a la versión de KE-002 que motivó la revisión. La hipótesis causal sobre protección social queda abierta. La búsqueda se hizo mediante consulta web asistida. Los conectores bibliográficos y el ciclo adaptativo de aplicación siguen pendientes.

Se verificó la lectura de `KE-VEE-001` en estado propuesto al reabrir la base local `vee001.sqlite3`. La suite aprobó 19 pruebas. Chromium comprobó que el evento se presenta pendiente y que sus pasajes permiten identificar el documento consultado.

## Incremento local AT-001

- A. La cola reserva cada intento con un identificador y vencimiento. Ejecuta el adaptador fuera de SQLite y solo persiste el resultado del intento vigente. Las consultas HTTP usan transacciones de solo lectura. Los intentos simulados vencidos pueden recuperarse dentro del límite de tres. Una interrupción ambigua de un intento real se deriva a revisión para evitar repetir la llamada.
- B. El proyecto y el linaje distinguen registros originales, exploratorios, autorizados y versiones superadas. La controversia se muestra aparte para conservar el estatuto de una afirmación discutida. Las incorporaciones formales requieren abrir la revisión del evento y aprobar sus operaciones de fundamento.
- C/E. El respaldo empírico exige un registro clasificado y conserva la marca de simulación a través de las derivaciones declaradas. La validación se aplica al proponer y al revisar la relación. Las relaciones indeterminadas siguen disponibles. La ejecución registra modo, proveedor, modelo, versión de contrato, contexto autorizado y consumo disponible. El modo real se verificó con un adaptador de prueba local.
- CI. Se agregó el workflow para Python, sintaxis JavaScript y Chromium. Su primera ejecución en GitHub queda pendiente.
- D, CE-004 y CE-005. Los permisos por acción, el perfil multidimensional por objeto y la selección adaptativa siguen pendientes.

Consulte [la ADR de AT-001](adr/0003-reserva-y-vigencia.md) para la compatibilidad y recuperación.

## Implementado y verificado

- Sprint 0. TrazaClara comenzó vacío y carecía de repositorio Git inicializado. La inspección de TheoGen confirmó una copia con modificaciones locales. La prueba focal de su router terminó con 3 pruebas aprobadas y una advertencia de configuración de Qdrant. TheoGen se mantuvo como referencia local de arquitectura.
- Sprint 1. Proyecto, membresía, objetos y relaciones tipadas, fuentes y fragmentos, historial y revisión epistemológica transaccional. Aceptación concurrente, reinicio del proceso y alertas por cambios de evidencia probados con almacenamiento temporal.
- Sprint 2. Interfaz local con escritorio, cuaderno, fuentes, preguntas, objetos, propuestas, historial y actividad. El flujo principal pasó en Chromium. El piloto conserva dos eventos exploratorios pendientes y ejercicios conceptuales.
- Sprint 3. Cola SQLite, encolado en altas API pertinentes, abstención, resultados normalizados, simulación explícita y tres intentos como máximo. El adaptador no usa red ni servicios pagados.
- CE-002. Clasificación multidimensional de registros, relaciones de evidencia con función, evaluación de validez, triangulación con dependencias, resultados múltiples y derivación a una propuesta AV.
- CE-003. Catálogo de 19 operaciones, seis capacidades prioritarias y OP16 sobre CE-002. El flujo de problematización, conceptualización, crítica, reformulación e incorporación conserva sus antecedentes versionados. Se verificó actualización de una base con esquema 1 al esquema 3.
- Suite local de AT-001. 18 pruebas Python aprobadas, incluida concurrencia HTTP, recuperación, procedencia indirecta y vigencia. Flujo en Chromium y sintaxis JavaScript comprobados.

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
