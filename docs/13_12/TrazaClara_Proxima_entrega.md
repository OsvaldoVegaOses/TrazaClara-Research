# TrazaClara Research · Primera entrega para usar la plataforma

**Objetivo de trabajo** — Desde una sesión vacía, crear una investigación y recuperar una interpretación junto con el pasaje y la pregunta que le dieron origen. Desde una sesión de revisión, poder evaluar una operación, conservar las acciones elegidas y resolver las propuestas pendientes sin confundir las decisiones.

El punto de partida verificado es [main en 54dbaf4](https://github.com/OsvaldoVegaOses/TrazaClara-Research/tree/54dbaf4c80779b10293e39de8734d361786beee5). La copia de desarrollo del investigador puede tener cambios posteriores. La siguiente instrucción está preparada para Codex en esa copia.

**Verificación del corte de referencia** — Pasaron las 63 pruebas Python del corte. El diagnóstico previo registró por HTTP la escritura, dos variantes de evaluación simulada y la preparación de un contraste ficticio. La revisión de React de ese corte fue estática.

## Estado de la entrega · 13 de diciembre de 2026

La rama local `main` partió de `54dbaf4` y ya contenía cambios sin confirmar para crear proyectos y preguntas, usar BIB-001 y revisar resultados en React. Se conservaron esas modificaciones y se completaron la recuperación tras fallos y las pruebas de aceptación sobre la API local y SQLite temporal.

### Cambio 1 · Crear, escribir y recuperar la procedencia

- Una identidad sin proyectos crea el primero y registra una pregunta y un memo. Desde Biblioteca captura un texto, selecciona un pasaje y confirma la consulta de esa versión. Tras volver a entrar, la interpretación guardada en el Cuaderno permite abrir el pasaje literal, su localizador, las condiciones de uso, el documento y la pregunta citada. El inspector permite consultar las versiones anterior y vigente. [Cuaderno](../../frontend/src/NewQuestionDialog.tsx) · [Biblioteca](../../frontend/src/Library.tsx) · [Inspector](../../frontend/src/Inspector.tsx)
- La edición concurrente de una pregunta devuelve HTTP 409 y conserva el borrador hasta que el investigador consulta la versión vigente y la elige como base. El navegador también comprueba el doble envío, el cambio de proyecto durante una consulta y la ocultación del contenido cuando la API deniega el acceso. Registrar la fuente puede dejar una tarea en cola. En el recorrido de escritura quedaron vacías las ejecuciones y los eventos. [Sesión](../../frontend/src/main.tsx) · [Lectura de recursos](../../frontend/src/useResource.ts)
- La captura manual usa la misma referencia de fuente si falla el segundo paso. Si se pierde la respuesta del primer `POST /objects`, React reintenta con `capture_request` y el servidor devuelve la versión registrada por esa misma identidad en el proyecto. La prueba fuerza la pérdida de la respuesta después de guardar la fuente y verifica una sola fuente, un solo registro de actividad y un solo documento. [Formulario](../../frontend/src/LibraryForms.tsx) · [API](../../server.py) · [Versionado](../../research.py)

### Cambio 2 · Evaluar el resultado, decidir sobre la propuesta y cerrar

- La salida presenta limitaciones generales, del resultado, de los objetos y de las sugerencias de la operación. La evaluación guarda el autor, la justificación y únicamente las acciones elegidas. Una ejecución independiente evaluada sigue disponible en el historial de revisión tras salir de la bandeja. [Salida analítica](../../frontend/src/views.tsx) · [Bandeja](../../frontend/src/Review.tsx)
- El caso simulado con propuesta agrupada conserva el origen visible y permite registrar una decisión humana por versión. La prueba guarda dos acciones, vuelve a leerlas tras iniciar sesión, rechaza la propuesta por separado y cierra el ciclo con motivo. Ante HTTP 409, el formulario conserva el motivo y exige revisar la versión actual antes de un nuevo envío. Se compararon objetos, eventos, tareas y ejecuciones antes y después de evaluar el ciclo. [Recorridos Playwright](../../frontend/tests/workspace.spec.ts)
- En la ejecución independiente simulada, la sugerencia de la salida permanece visible y la evaluación se recupera tras recargar. La prueba verifica que el conjunto de objetos, eventos y tareas se conserva, y que la única versión nueva de la ejecución registra la evaluación. La comprobación de OP01 archivado usó una copia temporal y confirmó 3 limitaciones generales, 1 del resultado, 3 de los objetos, 1 de la sugerencia y 4 acciones sugeridas. [Registro de OP01](../TCE-CAL-001.md)

### Verificación y demostración

| Comprobación | Resultado de la copia local |
| --- | --- |
| `python -B -m unittest discover -s tests -v` | 72 aprobadas. |
| `npm run build` | TypeScript y compilación de Vite aprobados. |
| `npm test` con Chrome local y salida temporal | 19 aprobadas con datos ficticios. El caso opcional de calibración se omitió en esta ejecución y pasó en una ejecución aparte con una copia temporal de OP01. Cero fallos en la verificación final. |
| Reproducción en `54dbaf4` | Playwright confirmó en una copia aislada que el servidor agrupaba una propuesta y la bandeja carecía del formulario para decidir sobre ella. El mismo caso pasó de principio a fin en la copia de desarrollo. |
| `node tests/browser.cjs` | Pasó la regresión de la interfaz anterior con una base desechable. |
| Integridad | Coincidieron las huellas SHA-256 de las cinco bases SQLite locales. Los archivos de calibración y LRC-001-A coinciden con la referencia Git. |
| `TrazaClara_Prueba_local.py` | Omitido. El adjunto no estaba disponible en las ubicaciones revisadas. Los recorridos HTTP y de navegador se verificaron con las suites del repositorio. |

**Demostración del Cambio 1.** Crea un proyecto y una pregunta, captura un resumen en Biblioteca y confirma un pasaje. Registra una interpretación desde el pasaje. Vuelve a entrar y abre la interpretación en el Cuaderno. Sigue sus referencias al pasaje y a la versión citada de la pregunta.

**Demostración del Cambio 2.** En Revisión epistemológica, abre el ciclo simulado, selecciona o edita dos acciones y registra la evaluación. Recupera las acciones y su autor al volver a entrar. Decide sobre la propuesta agrupada y registra el motivo para cerrar el ciclo.

La memoria y el contraste científico de C01 quedan para revisión humana. Las pruebas usaron simulación local o lectura de una salida archivada. El resultado corresponde a la copia local de desarrollo.

## Instrucción de implementación para Codex

Implementa la entrega en dos cambios comprobables. Lee las instrucciones del repositorio, identifica la rama, el último commit y los cambios sin confirmar. Haz un inventario breve de lo que ya funciona localmente. Conserva las modificaciones del investigador. Si ya existe una función, comprueba su comportamiento y completa solo lo que falte. Trabaja con el frontend React existente, la API actual y SQLite. Mantén la interfaz anterior operativa.

Usa datos y cuentas desechables para las pruebas. Conserva sin cambios las bases de investigación, los registros de calibración, los cuerpos y el orden de LRC-001-A. Excluye envíos a proveedores, autorizaciones de gasto y decisiones sobre el proyecto real. Ninguna prueba debe depender de una llamada pagada.

### Cambio 1 · Crear, escribir y volver al origen

| Paso | Comportamiento que debe ver el investigador | Contrato existente |
| --- | --- | --- |
| Proyectos | Mostrar «Crear proyecto» sin proyectos y en el selector. Pedir título y subtítulo opcional. Tras guardar, actualizar la lista, seleccionar el proyecto devuelto y limpiar inspector y selección anterior. | `POST /api/projects` con `title` y `subtitle`, seguido de lectura del proyecto. |
| Cuaderno | Crear una pregunta y un memo. Al revisar la pregunta, conservar la versión citada, mostrar ambas versiones e impedir que una edición desactualizada sobrescriba otra. | `POST /objects` con `kind`, `text` y referencias. Para una nueva versión enviar `id` y `version` vigentes. |
| Biblioteca | Registrar una fuente y capturar un resumen o texto disponible. Conservar localizador, condiciones de uso y vínculo a la fuente. Permitir reanudar una captura incompleta sin duplicar la fuente. | `POST /objects` con `kind=source`, después `POST /documents/manual` con `source`, `level`, `text`, `locator`, `rights`. |
| Pasaje | El investigador selecciona un extracto, lo vincula a una pregunta versionada y confirma que lo consultó. Mostrar el error si la cita no aparece en el texto. | `POST /documents/passage` con `document`, `version`, `excerpt`, `locator`, `subjects` y confirmación explícita `consulted`. |
| Interpretación | Guardar una lectura propia diferenciada del texto del autor. Al volver al proyecto, abrir desde el memo el pasaje, su localizador, el documento y la pregunta citada. | `POST /documents/interpretation` con `passage` y `text`. Usar el inspector y comprobar la versión antes de mostrar el texto. |

Las rutas abreviadas de esta tabla y de la siguiente sección llevan el prefijo `/api/projects/{proyecto}`. Una referencia a un objeto contiene su identificador y versión. El endpoint manual admite texto limitado por el contrato existente. La importación masiva de PDF, la extracción y la biblioteca compartida se planifican aparte.

En `frontend/src/`, revisa `main.tsx`, `api.ts`, `views.tsx`, `Inspector.tsx` y `useResource.ts`. Mantén los controles de acceso, los mensajes de error y la recuperación de borradores ante un fallo. Comprueba doble clic y cambio de proyecto con una petición en curso. Registrar una fuente puede dejar una tarea en cola. Distingue visualmente una tarea en cola de una ejecución.

**Criterio de cierre** — En el navegador, una identidad que empieza sin proyectos completa el recorrido. Tras cerrar sesión y volver a entrar puede recuperar la cita exacta desde el memo. Comprueba el aislamiento entre dos proyectos y un conflicto de versión HTTP 409. Ninguna de estas acciones debe ejecutar un agente.

### Cambio 2 · Resolver la revisión de principio a fin

En la prueba local, la [bandeja del servidor](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/54dbaf4c80779b10293e39de8734d361786beee5/review_queue.py#L15-L40) agrupó la propuesta en el campo `proposals` de la fila de tipo `cycle`. [Review.tsx](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/54dbaf4c80779b10293e39de8734d361786beee5/frontend/src/Review.tsx#L78-L121) abre el formulario de evento para una fila de tipo `event`. El [cierre del ciclo](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/54dbaf4c80779b10293e39de8734d361786beee5/adaptive.py#L279-L296) exige resolver las propuestas pendientes. Reproduce el caso con Playwright antes de corregirlo. En el ensayo del ciclo simulado, la plantilla produjo un evento propuesto incluso al enviar `propose=false`. La calibración archivada de OP01 tiene un tratamiento distinto y conservó la sugerencia dentro de la salida.

1. En `AnalyticalOutput`, mostrar las limitaciones generales, del resultado, de cada objeto y de cada propuesta en su contexto. Presentar `recommended_next_actions` como sugerencias. El archivo de OP01 contiene 3, 1, 3 y 1 textos de limitación respectivamente y cuatro sugerencias. Esos recuentos corresponden a este ejemplo. Las demás ejecuciones pueden tener otra estructura.
2. En `DecisionForm`, permitir elegir, editar, quitar y añadir acciones. Enviar solamente las elegidas en `follow_up`. Recuperar la evaluación, el autor y el seguimiento tras recargar, incluso si la ejecución ya salió de la bandeja. Usar `POST /cycles/{id}/evaluate` o `POST /runs/{id}/review` según corresponda. Estas notas no activan nuevas tareas.
3. Distinguir las sugerencias textuales de `run.proposed_knowledge_events` de los eventos registrados y versionados de `active.proposals`. Abrir la revisión de cada evento registrado, incluido el agrupado dentro del ciclo. Usar identificadores únicos de formulario, una decisión por versión y el control de confirmación de incorporación. Mantener el origen simulado visible. Evitar crear, convertir o aceptar propuestas de manera automática.
4. Diferenciar «resultado evaluado», «propuestas pendientes» y «ciclo cerrado». Para cerrar, ofrecer una acción humana explícita y motivada mediante `POST /cycles/{id}/decide` con `action=stop` y la versión actual. Si hay pendientes, mostrar el motivo y cómo llegar a ellos. Respetar HTTP 409, recargar y solicitar revisión del dato que cambió, sin reenviar la petición por cuenta propia.

**Criterio de cierre** — Un caso simulado con propuesta agrupada permite evaluar la operación, volver a leer dos acciones, resolver la propuesta por separado y cerrar. Un caso sin evento registrado permite evaluar la salida sin ofrecer incorporación. Confirmar que la evaluación por sí sola conserva los objetos, eventos, tareas y ejecuciones del ciclo.

### Comprobaciones y entrega

- Ejecuta `python -B -m unittest discover -s tests -v` desde la raíz. Si dispones del diagnóstico adjunto, ejecútalo desde esa raíz indicando su ubicación, por ejemplo `python -B ../TrazaClara_Prueba_local.py .`. El programa importa una copia de confianza del proyecto, levanta un servidor temporal en 127.0.0.1 y limpia la base de prueba al finalizar.
- En `frontend/`, usa las dependencias del proyecto y ejecuta `npm run build` y `npm test`. Añade pruebas Playwright de los dos recorridos con datos ficticios. Comprueba navegación por teclado, pantalla estrecha, permisos, respuestas 409 y recuperación tras recarga. Distingue pruebas ejecutadas, omitidas y fallidas. No condicionar la cobertura principal a contar con la base privada de C01.
- Documenta los dos cambios por separado con archivos modificados, resultados, pendientes y una demostración breve. Informa si la copia local difiere de la referencia. Conserva el control humano sobre OP01, AV01 y C01.

## Después de esta entrega · Primera prueba de memoria

**Pregunta de trabajo** — ¿Qué parte de la hipótesis sobre la previsibilidad de los pagos sigue siendo defendible al recuperar antecedentes que quedaron fuera de la solicitud?

Anclar la primera oración de la [hipótesis archivada de OP01](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/54dbaf4c80779b10293e39de8734d361786beee5/docs/TCE-CAL-001-OP01.json#L104-L123) en `/proposed_objects/2/text`, intervalo `[0,112)` en puntos de código Unicode. Comprobar el texto y la huella del archivo antes de usar ese rango. La referencia pertenece a la hipótesis completa. El respaldo de cada frase requiere un juicio adicional.

**Anclaje verificado el 13 de diciembre de 2026.** La exportación local de [OP01](../TCE-CAL-001-OP01.json) coincide byte a byte con el archivo de `54dbaf4`. SHA-256 `99d78383c627098f1ae0614b259c0bf406d26e021a3c3e24d36e09cc9e756f6a`.

> Una transferencia previsible podría reducir la incertidumbre material y facilitar compromisos a más largo plazo.

Este registro fija la procedencia de la oración para la ficha provisional. La autoría de la lectura, la reconstrucción de antecedentes y el juicio sobre el respaldo de las vías material y psicosocial corresponden a la revisión humana de la prueba de memoria.

| Decisión | Qué debe conservar la ficha provisional |
| --- | --- |
| Distinguir la procedencia | Ejecución, versión o huella, puntero, texto exacto, autor y fecha de lectura. |
| Reconstruir la novedad | Separar solicitud enviada, memoria disponible antes de la ejecución, otras secciones de la misma publicación y literatura revisada después. Registrar cuándo se identificó cada antecedente. |
| Delimitar el respaldo | Diferenciar fundamento conceptual, observación empírica, contraevidencia, dependencia documental y vacío. Exponer por separado la vía material y la psicosocial. |
| Revisar el juicio | Guardar juicio anterior, objeción, acción siguiente y motivo de cambio o estabilidad. Conservar discrepancias. |

Usar OP01 para diseñar la ficha. Reservar casos diferentes para evaluarla con dos revisores, alternando formatos y manteniendo iguales los documentos disponibles. Comparar correcciones justificadas, falsas alarmas y tiempo por caso. Continuar si se corrige una extrapolación con fundamento y se conservan los aciertos de los controles. Una sola comparación exploratoria no acredita eficacia general.

Para el contraste científico de C01, mantener pendientes las decisiones humanas. La API permite proponer OP16 cuando la versión elegida de la triangulación tiene resultados y se encuentra en `pending_review` o `reviewed`. El ensayo local utilizó dos pasajes ficticios de origen común. El caso real C01 compara cuatro publicaciones mediante TR04 y exige su propia evaluación.

## Ficha de memoria implementada · 19 de diciembre de 2026

La implementación local parte de `main` en `feb3f0c`, que ya incluía las dos revisiones de la primera entrega. Se usó la salida de OP01 como ejemplo de diseño. La interpretación científica sigue pendiente.

### Recorrido

1. Con el rol de propietario o revisor, selecciona el proyecto donde quieres conservar la lectura. Abre **Reflexividad → Prueba de memoria · OP01**. El ejemplo puede consultarse en un proyecto de prueba vacío porque los archivos pertenecen al repositorio. La ejecución histórica corresponde a TCE-CAL-001.
2. En **Hipótesis completa y procedencia**, comprueba el contexto y el límite de la oración. Abre **Solicitud enviada** para leer la pregunta y los dos pasajes que recibió el proveedor. Las versiones históricas de las fuentes PMC requieren cotejo antes de cualquier uso nuevo.
3. Pulsa **Crear ficha provisional**. Escribe tu interpretación. Para cada vía, indica qué aporta o qué deja sin resolver cada antecedente, su origen, su función y cuándo lo identificaste. Puedes registrar un vacío sin atribuirle una cita. Los antecedentes del proyecto se abren en el inspector por ID y versión.
4. En cada vía registra juicio, objeción o límite, motivo y acción siguiente. Guarda y vuelve a entrar. El **Historial de lecturas** conserva las versiones de cada persona con su fecha. **Revisar mi ficha** parte de la última versión propia. Si otra sesión ya la modificó, compara el borrador con la versión vigente antes de volver a guardar. El borrador solo se conserva mientras permanezcas en esa vista.

### Procedencia y límites

| Origen | Comprobación |
| --- | --- |
| Solicitud enviada | Coincidencia de ID y versión con uno de los tres registros del [cuerpo archivado](../experiments/LRC-001-A/condicion-a.json). Se cotejan las huellas de solicitud y [salida](../TCE-CAL-001-OP01.json) al leer y guardar. |
| Memoria previa al envío | La versión del proyecto debe existir antes del envío de la [ejecución de calibración](../TCE-CAL-001.md) y quedar fuera de la solicitud. La fecha del registro acredita disponibilidad en la base. Determinar si el antecedente influyó en la investigación corresponde al revisor. |
| Otra sección de la misma publicación | Se exige un pasaje declarado de publicación, con DOI coincidente y texto diferente al enviado. El revisor comprueba la sección, la dependencia documental y el alcance del pasaje. |
| Literatura revisada después | Se elige una fuente o un pasaje del proyecto. La fecha declarada debe ser igual o posterior al día del envío. Cuando coinciden los días, el orden dentro del día queda sujeto a cotejo humano. |

La función de un antecedente expresa el juicio de quien lee. Una fuente pendiente sigue pendiente, y se indica el linaje simulado. Guardar la ficha agrega una versión y una entrada de actividad. Se conservan objetos, decisiones, eventos, tareas, ciclos y ejecuciones.

### Implementación y pruebas locales

- [API](../../server.py) y [reglas de la ficha](../../memory_review.py) en `GET` y `POST /api/projects/{proyecto}/memory/op01`. [SQLite](../../research.py) agrega `memory_reviews` al pasar al esquema 8 durante la apertura. Mantén una copia de la base antes de abrirla con el servidor actualizado si necesitas volver al esquema 7.
- [Formulario e historial](../../frontend/src/MemoryReview.tsx) integrados en [Reflexividad](../../frontend/src/main.tsx). El historial es visible para quienes tienen permiso de revisión en ese proyecto. No ofrece evaluación ciega.
- `python -B -m unittest discover -s tests -v` aprobó 83 pruebas, incluidas [seis de memoria](../../tests/test_memory_review.py). Se probaron la migración desde el esquema 7, dos identidades, el aislamiento entre proyectos, la integridad del anclaje, la procedencia y el conflicto HTTP 409.
- En `frontend/`, pasaron `npm run build` y 25 [casos sintéticos](../../frontend/tests/workspace.spec.ts) de Playwright. El caso opcional omitido en esa pasada se aprobó por separado sobre una copia temporal de la observación. El recorrido nuevo a 390 px recuperó una fuente v1 después de crear la v2, conservó el borrador ante un 409 y recuperó el juicio anterior en la ficha v3. También pasó `node tests/browser.cjs`.
- Coincidieron las huellas SHA-256 de las cinco bases originales antes y después de las pruebas. Los 14 archivos de calibración y LRC-001-A cotejados coinciden byte a byte con `feb3f0c`. Sin nuevos envíos a proveedores ni cambios en el orden experimental.

### Evaluación humana pendiente

Reserva OP01 para el diseño. Para el ensayo con casos nuevos, entrega los mismos documentos a dos revisores y alterna el formato de lectura entre casos. Recoge las respuestas por separado antes de compartirlas. Registra por caso el formato, el tiempo, la extrapolación detectada, la cita que justifica cada corrección, las falsas alarmas y los aciertos conservados. La prueba técnica verifica el registro y la recuperación. La eficacia del instrumento queda por medir.
