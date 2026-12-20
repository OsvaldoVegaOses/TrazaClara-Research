# Estado de desarrollo

## 19 de diciembre de 2026 · Relectura de OP01 y práctica en pareja

- Se corrigieron los tres hallazgos de la revisión de `1b9b91a`. La ficha distingue recortes ya enviados, contexto adicional e interpretación propia. Permite citar las instrucciones literales y pide el pasaje de respaldo de las observaciones empíricas.
- El historial compartido sigue disponible. Antes de la primera ficha, el propietario puede preparar una práctica con dos personas. Se conservan las primeras versiones, las citas y el tiempo declarado. El historial se comparte al recibir ambas respuestas.
- Pasaron 87 pruebas Python, 26 recorridos sintéticos de Playwright, el caso opcional de OP01 en copia temporal, la compilación, la interfaz anterior y los diagnósticos del ZIP. Las fuentes v1 de las dos citas PMC históricas siguen pendientes de cotejo. Queda por realizar la evaluación científica con personas y casos nuevos. [Uso, límites y resultados](19-12/Implementacion_OP01.md).

## 19 de diciembre de 2026 · Ficha provisional de memoria de OP01

- En **Reflexividad → Prueba de memoria · OP01**, el propietario y los revisores pueden consultar la solicitud y la hipótesis archivadas, registrar interpretaciones por vía y volver al juicio anterior. Cada persona conserva su historial dentro del proyecto. La lectura no evalúa la operación ni decide sobre AV01 o C01.
- Al abrir una base con la nueva versión del servidor, SQLite añade la tabla `memory_reviews` en el esquema 8. La migración se probó en bases desechables. La copia local de desarrollo conserva las cinco bases originales sin cambios.
- Pasaron las 83 pruebas Python, la compilación de React, 25 recorridos sintéticos de Playwright, la prueba opcional de calibración en copia temporal y la regresión de la interfaz anterior. Queda pendiente la evaluación del instrumento con revisores humanos en casos distintos de OP01. [Uso, alcance y verificación](13_12/TrazaClara_Proxima_entrega.md#ficha-de-memoria-implementada--19-de-diciembre-de-2026).

## Segunda revisión de la primera entrega

- OP01 aplica la verificación de la versión de fuente citada a capturas históricas y nuevas. El inspector muestra el criterio vigente junto a la procedencia registrada cuando difieren.
- El cierre ordinario exige evaluar la operación. La bandeja indica cuándo una propuesta continuará en reformulación. Las importaciones conservan los metadatos de cada captura y comparten los bytes originales por SHA-256.
- Pasaron 77 pruebas Python, 24 casos sintéticos de Playwright, compilación, regresión de la interfaz anterior y los recorridos adicionales del paquete de revisión. La auditoría de solo lectura confirmó que las dos citas PMC de la observación de OP01 enlazan fuentes v1 pendientes. [Resultados y paquete complementario](13_12/TrazaClara_Revision_3bd882d.md#implementación-y-comprobación-en-la-copia-local).

## Correcciones de la revisión de la primera entrega

- Biblioteca distingue la autoría del contenido, la coincidencia literal y la verificación de la versión de fuente. El Cuaderno conserva las lecturas propias y los pasajes citados. Las capturas manuales históricas quedan disponibles para revisión y los cambios en localizador o condiciones de uso generan otra captura.
- Los formularios de proyecto, pregunta y memo recuperan la creación tras perder la respuesta. La bandeja de React reenvía propuestas en reformulación, conserva el borrador ante HTTP 409 y mantiene la evaluación previa del ciclo.
- Pasaron 75 pruebas Python, 23 casos sintéticos de Playwright, compilación y regresión de la interfaz anterior. El flujo de CI incorpora React y queda por verificar en GitHub. [Resultados y ficha provisional de memoria](13_12/TrazaClara_Revision_87fabe8.md#implementación-en-la-copia-local).

## Primera entrega operativa de investigación y revisión

- React permite crear un proyecto, registrar pregunta, memo, fuente, documento y pasaje consultado, y volver desde la interpretación a la versión citada. Se verificaron el conflicto de versión, la recuperación de una captura tras perder la respuesta y el aislamiento entre proyectos.
- La bandeja permite recuperar una evaluación y sus acciones, resolver una propuesta agrupada en un ciclo simulado y cerrar con motivo. Se probó también la revisión de una ejecución independiente sin eventos registrados.
- Pasaron 72 pruebas Python, 19 Playwright con datos ficticios y una comprobación adicional de OP01 archivado en copia temporal, además de la compilación y la regresión de `web/`. La prueba de memoria y las decisiones científicas siguen pendientes. [Estado y demostraciones de la entrega](13_12/TrazaClara_Proxima_entrega.md).

## UX-001 · Escritorio integrado de investigación

- `frontend/` conecta React, TypeScript y Vite a la API local y organiza nueve vistas. El escritorio reúne pregunta versionada, frontera, actividad, calibración y consulta de LRC-001-A. La revisión de operaciones y la decisión sobre KnowledgeEvents mantienen sus formularios y permisos propios.
- La verificación local incluye compilación, cinco pruebas Chromium con una copia de C01, 63 pruebas Python y regresión de la interfaz de `web/`. Los cuerpos A y B, las bases del proyecto y el estado NO-GO se conservaron. [Arranque, API y limitaciones](UX-001_IMPLEMENTATION.md).
- `start-trazaclara.ps1` inicia backend y frontend en consolas separadas y admite `--seed` mediante `-Seed`. El arranque integrado se comprobó en Windows: Vite y `/api/projects` autenticado respondieron HTTP 200; pasaron las 63 pruebas Python. Los agentes siguen siendo simulados.

## UX-001.1 · Creación y gestión inicial de proyectos

- Una identidad autenticada puede crear su primer proyecto desde el estado vacío. **Nuevo proyecto** sigue disponible en el selector lateral. React actualiza la lista y abre el Escritorio del proyecto creado dentro de la misma sesión.
- `POST /api/projects` conserva la transacción existente para el proyecto, la membresía `owner` y el registro de actividad. Los roles se aplican por proyecto. La suite cubre el aislamiento entre identidades, el rollback conjunto y la persistencia tras reiniciar el servidor.
- Verificación local del incremento. Pasaron la compilación, 65 pruebas Python, 11 pruebas Playwright en Chromium con una copia temporal de C01 y la regresión de `web/`. Los fallos de conexión y HTTP del formulario se inyectaron en Playwright. Se comprobaron las huellas de las bases locales y el entorno de prueba usó el adaptador simulado. [Flujo, API y pruebas](UX-001_IMPLEMENTATION.md#ux-0011--creación-y-gestión-inicial-de-proyectos).

## Registro de preguntas en React

- **Nueva pregunta** está disponible en el Escritorio y el Cuaderno para propietarios e investigadores. `POST /api/projects/{id}/objects` registra el objeto versionado con procedencia interna y el Cuaderno permite consultar las preguntas adicionales.
- Pasaron la compilación, 65 pruebas Python, 13 pruebas Playwright en Chromium con copia temporal de C01 y la regresión de `web/`. El recorrido nuevo cubre la primera pregunta, una segunda desde el Cuaderno, cancelación por teclado, validación, reintento tras un HTTP 503 inyectado y permisos de investigador y revisor. Las pruebas de navegador usaron el adaptador simulado. [Registro de preguntas](UX-001_IMPLEMENTATION.md#registro-de-preguntas-de-investigación).

## BIB-001 · Repositorio documental local

- Se creó `data/biblioteca/00_entrada/` y se verificó su exclusión de Git. React importa PDF, DOCX y TXT desde un formulario o la entrada y permite descargar el original y consultar el texto por página o localizador. El almacenamiento por SHA-256 deduplica los bytes y conserva las referencias independientes de cada proyecto.
- El recorrido verificó fichas pendientes de verificación, pasajes con consulta humana, vinculación a una pregunta e interpretación u OP08 con referencia al pasaje versionado. La importación hizo extracción local. En la prueba se mantuvieron vacíos los registros de inferencias y se comprobó la igualdad de las huellas de las cinco bases locales. [Almacenamiento, permisos y API](BIB-001.md).
- Pasaron la compilación, 72 pruebas Python, 17 pruebas Playwright con una copia temporal de C01 y la regresión de `web/`. Se comprobó el localizador página y capítulo de un PDF con marcadores y la importación de un archivo cuyo nombre empieza con un espacio. Las pruebas usaron archivos sintéticos y un repositorio documental temporal. El backend de prueba operó en modo simulado.

## Biblioteca y revisión de flujos React

- Propietarios e investigadores pueden registrar documentos manualmente, consultar el texto y guardar pasajes confirmados con referencia a la versión. Los revisores consultan el material. La fuente nueva se guarda junto al documento en el backend actualizado. El frontend también puede obtener la referencia con la API anterior y reutilizarla si falla la captura.
- El recorrido de Chromium cubrió el acceso, las nueve vistas y el caso de una Biblioteca vacía. Los filtros distinguen ahora un proyecto sin objetos de una búsqueda sin coincidencias. El mapa de navegación documenta las operaciones disponibles y las vistas que funcionan como consulta. [Biblioteca y mapa de navegación](UX-001_IMPLEMENTATION.md#biblioteca--documentos-y-pasajes).
- Pasaron la compilación, 66 pruebas Python, 16 pruebas Playwright con copia temporal de C01 y la regresión de `web/`. Se verificaron la reversión de fuente y documento, el registro de pasajes, la compatibilidad de IDs y el control por rol. Los fallos HTTP de recuperación se inyectaron en Playwright y el entorno de prueba usó el adaptador simulado.

## VEE-002-C01 · Contraste y continuidad experimental

- Se consultaron cuatro publicaciones y se preparó la matriz H-M/H-P. La copia `vee002-c01.sqlite3` conserva fuentes, pasajes y el caso CE-002 en `proposed`. La formalización de OP16 y la aceptación de OP01 v9 esperan decisión humana. AV01 sigue pendiente. [Contraste, referencias y ficha de decisión](VEE-002-C01.md).
- LRC-001-A sigue en NO-GO. La enmienda E01 propone condiciones prospectivas para versión, estabilidad, control de tokens, tarifa, USD 0,10 de reserva nominal por lugar y USD 0,60 agregados. Pasaron las 63 pruebas Python. [Enmienda operativa](experiments/LRC-001-A/LRC-001-GO.md).

## TCE-CAL-002 · Evaluación de la primera inferencia y preparación experimental

- TCE-CAL-001 registró una inferencia externa de OP01 y el consumo del permiso de un solo uso. VEE-002 v9 permanece en revisión humana y conserva la abstención histórica de v4. La respuesta original se conserva separada de la evaluación comparativa. [Observación original](TCE-CAL-001.md) · [Evaluación y ficha AV01](TCE-CAL-002.md).
- El aporte a examinar es la articulación entre previsibilidad material y plazo de los compromisos. Se preparó el contraste OP16 sobre vías materiales y psicosociales, con preselección documental y condiciones para registrar evidencias. La incorporación de AV01 queda pendiente de decisión humana. [Continuidad de VEE-002](TCE-CAL-002.md#4-continuidad-propuesta-de-vee-002--contraste-op16).
- El recibo informa 3.039 tokens totales y 22,5 s. El costo calculado a tarifa pública fue USD 0,023019. La consulta de Cost Management del 5 de diciembre de 2026 no devolvió cargos para el recurso y día consultados. Continúan pendientes el precio contractual y la conciliación atribuible. [Conciliación](TCE-CAL-002.md#5-incertidumbres-observadas-y-conciliación).
- LRC-001-A sigue en NO-GO. Quedaron documentadas las decisiones sobre versión del modelo, estabilidad, entrada prospectiva, tarifa, presupuesto, seis permisos y custodia. Se verificaron localmente las 63 pruebas Python. [Ficha LRC-001-GO](experiments/LRC-001-A/LRC-001-GO.md).

## Antecedente · TCE-002 y preparación de OP01

- Los localizadores versionados se corrigieron en una copia de revisión de VEE-002. El investigador autorizó la huella del plan v2. La tarifa efectiva sigue pendiente. La revalidación con presupuesto se comprobó en memoria, sin crear una reserva. [Ficha previa a GO](TCE-002_PRE_GO.md).

- Azure confirmó el ajuste a 10.000 tokens por minuto en el mismo despliegue Data Zone Standard. El candidato conserva la huella revisada y sigue pendiente del GO humano y de la verificación de la tarifa efectiva. [Informe de habilitación](TCE-002_HABILITACION.md).

- El deployment Azure `gpt-6.2-sol` v`2026-11-17` está `Succeeded` en `osvaldovegaoses-0940-resource` (East US, `DataZoneStandard`, capacidad 1) y soporta Responses API. Una consulta de metadatos verificó la clave del perfil de Windows. La aplicación admite el alias y la versión exacta en la respuesta.
- Los dos pasajes consultados y el plan adaptativo quedaron registrados en `vee002-tce002.sqlite3`. Se conserva la abstención de VEE-002 v4 y la preparación ocupa la v5. La solicitud OP01 está autorizada con tope de USD 0,10, condicionada a verificar la tarifa efectiva. La primera inferencia sigue pendiente.
- Pasaron 46 pruebas Python, la sintaxis JavaScript y Chromium. La procedencia de simulación, prueba de transporte e inferencia externa se registra explícitamente. [Implementación y criterios TCE-002](TCE-002_IMPLEMENTATION.md).

## Antecedente · AT-003 y consolidación cognitiva y adaptativa

- Se conservaron las 32 pruebas de línea base y se añadieron cinco casos AT-003. La suite de 37 pruebas, la sintaxis JavaScript y Chromium se verificaron localmente y en una copia aislada. La migración vigente sigue en SQLite 6. También se verificó en una copia histórica que el ciclo VEE-002 conserva su abstención original.
- El TCE admite cinco resultados, incluida la insuficiencia de evidencia sin propuesta. CE-005 incorpora revisión consolidada, planes versionados, dependencias, vigencia y presupuestos en el flujo supervisado. El transporte externo está preparado y cuenta con pruebas locales de autorización, consumo, límites e interrupción. [Implementación AT-003](AT-003_IMPLEMENTATION.md).
- VEE-002 conserva las dos nuevas capturas públicas en una copia de El futuro restringido. El análisis cognitivo real sigue a la espera de autorización completa de proveedor, modelo, contexto y presupuesto. [Evidencia VEE-002](contracts/VEE-002.md#continuidad-at-003).
- GitHub Actions `47355460841`, correspondiente a `d2d77d6`, quedó sin iniciar por el bloqueo de facturación de la cuenta. La comprobación local cubre la copia de trabajo AT-003. [Trabajo de GitHub Actions](https://github.com/OsvaldoVegaOses/TrazaClara-Research/actions/runs/47355460841/job/145118662760).

## Antecedente · Cierre funcional CE-004 y auditoría CE-005

- CE-004 v1.0.0 cubre el alcance del MVP y los doce criterios de aceptación en la copia local. La vista **Complejidad** reúne perfiles, incertidumbres, observaciones, relaciones y recomendaciones. La revisión humana y la vigencia del conocimiento conservan sus transiciones. [Matriz](CONTRACT_STATUS.md#cierre-funcional-ce-004-v100) · [ADR 0005](adr/0005-modelado-de-complejidad.md).
- Pasaron 32 pruebas Python, incluidas 6 nuevas de CE-004. En una copia aislada de los archivos de trabajo, con SHA-256 coincidente y un entorno virtual sin dependencias de aplicación, pasaron de nuevo las 32 pruebas, la sintaxis JavaScript y Chromium. SQLite migró de esquema 4 a 6 una copia histórica de VEE-002 y conservó las cuatro versiones del ciclo, incluida la abstención.
- CE-005 v1.0.0 queda parcialmente implementado. La auditoría coteja las 21 secciones y los criterios de aceptación. El alcance observado sigue en AU0/AU1 con TCE simulado y revisión humana. VEE-002 conserva su estado experimental parcial. [Auditoría CE-005](CE-005_AUDIT.md).
- GitHub Actions `47336902539` quedó sin pasos ejecutados por el bloqueo de facturación de la cuenta. Ese job corresponde a la línea base `4346af7`. [Ejecución](https://github.com/OsvaldoVegaOses/TrazaClara-Research/actions/runs/47336902539/job/145054488165).

## Continuidad CE-004 y CE-005 · 4 de diciembre de 2026

- El perfil guarda fundamentación a partir de relaciones revisadas sobre la misma versión y compara alcances afines. Una actualización produce una alerta sin cambiar la decisión sobre el objeto. [Matriz de continuidad](CONTRACT_STATUS.md#continuidad-ce-004-y-ce-005).
- El plan conserva alternativas OP01/OP05, presupuesto, tarea, resultado y propuesta. La preparación TCE es simulada. La reapertura exige insumos pertinentes o una alternativa dentro del presupuesto y la decisión humana aplicable.
- La API y la interfaz permiten recuperar una publicación abierta por PMCID, incorporar contenido manual y registrar un pasaje consultado. La recuperación real de `PMC10579689.1` se verificó con lectura de vuelta de SQLite. La recuperación dejó el documento capturado, con consulta humana pendiente. [Evidencia documental](contracts/VEE-002.md#continuidad-documental).
- La suite local aprobó 26 pruebas (21 de la línea base y 5 nuevas). En una copia aislada con SHA-256 de código coincidente, Python 3.11.7 sin paquetes de aplicación, Node 22.16.0 y Playwright 1.58.2, pasaron de nuevo las 26 pruebas, la sintaxis de `web/app.js` y `tests/browser.cjs` y el recorrido Chromium que incluye registro documental. La copia de la base histórica de VEE-002 migró de esquema 4 a 5 y conservó los cuatro cuerpos JSON del ciclo.
- El job `144763399477` de la ejecución `47250118332`, correspondiente a `732c4c6`, quedó sin pasos ejecutados. GitHub informó bloqueo administrativo por facturación. [Ejecución de GitHub Actions](https://github.com/OsvaldoVegaOses/TrazaClara-Research/actions/runs/47250118332/job/144763399477).
- Los originales CE-004 v1.0.0 y CE-005 v1.0.0 siguen pendientes de incorporación. La matriz cubre el mandato, con conformidad normativa bloqueada. [Registro de contratos](contracts/README.md).

Archivos de implementación revisados en el incremento `epistemic.py`, `research.py`, `adaptive.py`, `orchestrator.py`, `cognitive.py`, `documents.py`, `server.py` y `web/app.js`. Las pruebas nuevas están en `tests/test_continuity.py`. La migración y la interfaz se comprueban también en las suites existentes.

## AT-002 y decisión de arquitectura · 3 de diciembre de 2026

La base auditada es `10131d97602c8c32c6a28f8e7da6242e3560af5f`. La copia local ya contenía cambios en curso para TCE, perfiles por objeto, permisos, búsqueda y diagnóstico. El cierre local añadió trazabilidad entre fichas y búsquedas, distinción de procedencia, selección por pregunta, examen de pasajes con abstención y documentación de las interfaces. TrazaClara se ejecutó de forma independiente con SQLite. [ADR 0004](adr/0004-motor-cognitivo-y-orquestador.md) · [Matriz](CONTRACT_STATUS.md).

- GitHub Actions `47162673677`. La anotación del job `144454194249` informa que la cuenta está bloqueada por facturación. El job quedó sin pasos ejecutados. El bloqueo requiere atención de la cuenta administradora. [Ejecución](https://github.com/OsvaldoVegaOses/TrazaClara-Research/actions/runs/47162673677/job/144454194249).
- Verificación limpia. En Windows se copiaron los archivos de trabajo y se compararon sus SHA-256. Se usó un entorno virtual Python 3.11.7 sin paquetes de la aplicación, Node 22.16.0, una instalación nueva de Playwright 1.58.2 y su Chromium 145.0.7632.6. Pasaron 21 pruebas Python, las dos comprobaciones de sintaxis y el recorrido Chromium. El ajuste de selectores de la prueba de navegador corrige un fallo local observado. El runner Ubuntu de GitHub sigue pendiente.
- VEE-001. Se mantuvo la propuesta pendiente, se separaron las lecturas de las interpretaciones y se registró a Jensen como problematización y delimitación por contraste indirecto. El piloto conserva el linaje de `KE-002` y propone OP05 y triangulación para revisión. En una copia de la base histórica se verificó la migración de esquema 3 a 4, la conservación de la versión 1 y la generación idempotente de la versión 2 propuesta. [Protocolo](contracts/VEE-001.md).
- OpenAlex y Crossref. Ambos devolvieron cinco fichas en la aplicación. Se registraron dos fichas explícitamente con procedencia y acceso a metadatos. VEE-002 documentó la abstención por falta de pasajes consultados. [Ejecución parcial](contracts/VEE-002.md).
- TCE-001. OP01/OP05 pasan por reserva, validación y propuesta revisable con simulación identificada. En la copia temporal de El futuro restringido se ejecutó OP01 y quedó una propuesta simulada pendiente. La ejecución real y la configuración completa de perfiles cognitivos siguen pendientes. [Motor cognitivo](COGNITIVE_ENGINE.md).
- CE-004 y CE-005. La funcionalidad verificada cubre las prioridades disponibles de AT-002. Se necesitan los textos completos y sus versiones para declarar conformidad. [Registro de contratos](contracts/README.md).

## VEE-001 · Antecedentes de la primera carga

La primera búsqueda fue dirigida por concepto y título. Se usaron las consultas `Appadurai capacity to aspire navigational capacity`, `Genicot Ray Aspirations and Inequality 2017` y `Robert Jensen perceived returns to education demand schooling Dominican Republic`. Se seleccionaron obras primarias con pasajes públicos y localizables para contrastar dos enfoques conceptuales con un resultado empírico. El corpus es intencional.

- Appadurai (2004), p. 68 impresa. Capacidad cultural para explorar y ensayar vías hacia el futuro. [Capítulo en Culture and Public Action](https://documents1.worldbank.org/curated/en/243991468762305188/pdf/298160018047141re0and0Public0Action.pdf#page=85).
- Genicot y Ray (2017), p. 490. Formación social de umbrales aspirados dentro de un modelo económico. [Artículo](https://pages.nyu.edu/debraj/Papers/GenicotRayAsp.pdf#page=3).
- Jensen (2010), pp. 518, 539–540 y 545. Cambios en retornos percibidos y en escolaridad, con cautelas sobre diferencias por ingreso y población estudiada. [Introducción](https://www.povertyactionlab.org/sites/default/files/research-paper/518%20perceived%20returns%20to%20schooling%20QJE2010.pdf#page=4) · [Resultados por ingresos](https://www.povertyactionlab.org/sites/default/files/research-paper/518%20perceived%20returns%20to%20schooling%20QJE2010.pdf#page=25) · [Discusión](https://www.povertyactionlab.org/sites/default/files/research-paper/518%20perceived%20returns%20to%20schooling%20QJE2010.pdf#page=31).

`python -B server.py --seed-vee` carga el caso de forma idempotente. Registra tres fichas, tres paráfrasis localizadas, tres vínculos y `KE-VEE-001` con referencia a la versión de KE-002 que motivó la revisión. La hipótesis causal sobre protección social queda abierta. La búsqueda de este piloto se hizo mediante consulta web asistida.

Se verificó la lectura de `KE-VEE-001` en estado propuesto al reabrir la base local `vee001.sqlite3`. La suite aprobó 19 pruebas. Chromium comprobó que el evento se presenta pendiente y que sus pasajes permiten identificar el documento consultado.

## Incremento local AT-001

- A. La cola reserva cada intento con un identificador y vencimiento. Ejecuta el adaptador fuera de SQLite y solo persiste el resultado del intento vigente. Las consultas HTTP usan transacciones de solo lectura. Los intentos simulados vencidos pueden recuperarse dentro del límite de tres. Una interrupción ambigua de un intento real se deriva a revisión para evitar repetir la llamada.
- B. El proyecto y el linaje distinguen registros originales, exploratorios, autorizados y versiones superadas. La controversia se muestra aparte para conservar el estatuto de una afirmación discutida. Las incorporaciones formales requieren abrir la revisión del evento y aprobar sus operaciones de fundamento.
- C/E. El respaldo empírico exige un registro clasificado y conserva la marca de simulación a través de las derivaciones declaradas. La validación se aplica al proponer y al revisar la relación. Las relaciones indeterminadas siguen disponibles. La ejecución registra modo, proveedor, modelo, versión de contrato, contexto autorizado y consumo disponible. Un adaptador de prueba local ejercitó el contrato de reserva y registro con los campos previstos para ejecución real.
- CI. Se agregó el workflow para Python, sintaxis JavaScript y Chromium. AT-002 verificó el motivo por el que GitHub omitió los pasos de la primera ejecución.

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
- Sprint 4. Fuentes, fragmentos manuales, verificación humana declarada, contraste, vínculos, alertas y consulta bibliográfica externa de metadatos. Sigue pendiente el procesamiento de archivos originales.
- La administración de membresías, las políticas de retención operativa y la eliminación auditada quedan pendientes. El escritorio presenta indicadores descriptivos. La madurez metodológica y los hitos todavía carecen de un modelo propio.

## Diseñado, pendiente de implementación

PostgreSQL, proveedor cognitivo real desacoplado, proyecciones de grafo y búsqueda semántica, otros espacios del producto y operaciones marcadas como futuras.

## Bloqueado

- CE-004 y CE-005. Falta cotejar la implementación con los contratos originales.
- PostgreSQL local. `psql` no estaba en PATH y el daemon Docker no estaba accesible. Se usó SQLite conforme al ADR.

## Comandos

- Inicio y migraciones locales con `python -B server.py --seed`. El servicio aplica migraciones al abrir la base. Consulte [README](../README.md).
- Pruebas con `python -B -m unittest discover -s tests -v`.
- Sintaxis con `node --check web/app.js` y `node --check tests/browser.cjs`.
- Flujo en navegador con `node tests/browser.cjs`. Use `TRAZACLARA_PLAYWRIGHT` y `TRAZACLARA_CHROMIUM` si Playwright y Chromium están instalados fuera de TrazaClara.

## Próximas operaciones

Consultar las dependencias y decisiones del investigador en [Próximas operaciones](NEXT_STEPS.md).
