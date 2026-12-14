# TrazaClara Research · Segunda revisión de la implementación

13 de diciembre de 2026 · [Versión 3bd882d](https://github.com/OsvaldoVegaOses/TrazaClara-Research/tree/3bd882d28b1a704c1b01cd6f687e5202d58d5c80) · [Cambios desde 87fabe8](https://github.com/OsvaldoVegaOses/TrazaClara-Research/compare/87fabe81d040f558ac2ae098c4e2c971ceafc787...3bd882d28b1a704c1b01cd6f687e5202d58d5c80)

**Los cuatro casos originales pasaron.** Puede continuar el piloto con material nuevo. Antes de volver a usar pasajes históricos de PubMed Central en OP01, conviene comprobar las versiones de sus fuentes. También recomiendo alinear las reglas de cierre de la API con las de React.

## Qué cambió en la práctica

| Caso anterior | Comprobación independiente | Resultado |
| --- | --- | --- |
| Un texto pegado adquiría más valor probatorio que el mismo TXT | Repetí la prueba anterior y crucé dos formas de ingreso, dos estados de verificación y tres declaraciones de autoría. | Los 12 casos dieron el resultado esperado. |
| Una respuesta perdida duplicaba el registro | Dejé que el servidor guardara y descarté la respuesta antes de reintentar. | Quedó un único identificador para cada proyecto, pregunta y memo. |
| Una propuesta devuelta quedaba sin salida | Comprobé el formulario y los recorridos de propuesta independiente y agrupada. | React permite el reenvío. La prueba de edición concurrente conserva el borrador tras un conflicto de versión. |
| Una nueva captura manual descartaba cambios | Registré «Línea 7» y «Solo uso interno» sobre el mismo texto y fuente. | Se creó otra captura. La cita anterior conserva su propio documento. |

Para la frase «El formulario consigna una renuncia», la admisión documental de OP01 quedó así. Cada fila se probó al pegar el texto y al subirlo como TXT.

| Autoría declarada | Fuente pendiente | Versión de fuente verificada |
| --- | --- | --- |
| Texto de la publicación | Pendiente. Excluido. | Verificado. Admitido. |
| Resumen del investigador | Interno. Excluido. | Interno. Excluido. |
| Autoría por comprobar | Pendiente. Excluido. | Pendiente. Excluido. |

La lectura ficticia «Interpreto que fue una decisión libre» conservó la identidad del investigador al registrarse como resumen propio. La plataforma distingue la autoría declarada, el cotejo literal con la captura y la verificación de la fuente. La declaración de autoría sigue siendo un juicio humano. El control permite evaluar la procedencia del insumo, sin establecer si la renuncia fue voluntaria.

## 1. Prioridad alta · Dos criterios para una misma cita histórica

Generé una base SQLite con la versión anterior, usando XML ficticio con la estructura de PubMed Central (PMC) y una única fuente pendiente. Al abrir la base con la versión actual pasó del esquema 6 al 7. Los registros anteriores quedaron intactos. Registré otra vez el mismo pasaje del mismo documento, vinculado a la misma versión de fuente y pregunta.

| Cita evaluada con la versión actual | Respuesta de OP01 |
| --- | --- |
| Cita manual histórica con fuente pendiente | HTTP 400. Excluida. |
| Cita PMC creada antes de la migración, fuente pendiente | HTTP 200. Admitida. |
| Cita idéntica creada después de migrar, misma fuente pendiente | HTTP 400. Excluida. |
| Control con la versión de fuente verificada | HTTP 200. Admitida. |

La diferencia se repitió en un ciclo creado después de la migración. La cita antigua permitió preparar OP01 y dejarla en cola de simulación. La prueba terminó sin ejecutar la tarea.

**Causa.** [La lectura de registros históricos](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/3bd882d28b1a704c1b01cd6f687e5202d58d5c80/research.py#L194-L205) conserva la verificación previa cuando el origen es PMC. [El registro nuevo](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/3bd882d28b1a704c1b01cd6f687e5202d58d5c80/documents.py#L276-L287) exige que la versión citada figure verificada. La [regla documentada](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/3bd882d28b1a704c1b01cd6f687e5202d58d5c80/docs/BIB-001.md#L35-L39) pide verificación explícita.

**Alcance.** La [calibración de OP01](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/3bd882d28b1a704c1b01cd6f687e5202d58d5c80/docs/TCE-CAL-002.md#L17-L25) cita pasajes de Evans-Lacko y Wollburg. Los identificadores PMC justifican revisar su procedencia. Falta comprobar en la base privada el origen de la captura y la versión exacta de cada fuente. El ensayo sintético no acredita un problema en esas publicaciones ni en la inferencia archivada.

**Criterio de aceptación.** Mantener la cita y el resultado históricos intactos. Calcular la admisión para un uso nuevo consultando la versión de la fuente citada. Aplicar el mismo criterio al diagnóstico, la evaluación, la preparación de la tarea y el inspector. Comprobar con una base migrada que ambas citas pendientes queden excluidas y que una captura vinculada a la versión verificada sea admisible.

## 2. Prioridad alta · Puede cerrarse un ciclo sin evaluar la operación

En una simulación rechacé la propuesta de conocimiento y pedí el cierre por la API. El ciclo pasó a `stopped` sin evaluación de la operación. El intento posterior de evaluarla devolvió HTTP 409. [React exige una evaluación](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/3bd882d28b1a704c1b01cd6f687e5202d58d5c80/frontend/src/Review.tsx#L285-L294). [El servidor](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/3bd882d28b1a704c1b01cd6f687e5202d58d5c80/adaptive.py#L287-L302) solo aplica esa exigencia cuando la operación carece de propuestas registradas.

**Criterio de aceptación.** Un cierre ordinario de un resultado pendiente de revisión requiere su propia evaluación, incluso después de rechazar una propuesta. Verificar que primero se reciba 409, se conserve el estado de revisión y, después de evaluar, se pueda cerrar con motivo. Mantener diferenciada la cancelación explícita.

En otro recorrido de navegador, con la operación evaluada, pude solicitar reformulación, cerrar el ciclo y reenviar la propuesta. La bandeja recuperó el evento como propuesta independiente y el ciclo siguió cerrado. La evaluación se conservó. Recomiendo indicar que la propuesta continuará abierta al cerrar el ciclo, o bloquear el cierre si el equipo exige resolverla antes.

## 3. Prioridad media · Archivos repetidos con metadatos diferentes

Al subir los mismos bytes con otra ubicación, condición de uso o nivel de contenido, la aplicación avisa que el archivo existe y devuelve los datos anteriores. En Chromium, incluso al solicitar una fuente nueva con otro título, quedó una sola ficha. La [detección de duplicados](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/3bd882d28b1a704c1b01cd6f687e5202d58d5c80/documents.py#L156-L194) compara la huella y ciertos campos de asociación. Esta limitación corresponde a archivos importados. La recaptura manual pasó.

**Criterio de aceptación.** Conservar una sola copia física y permitir crear otra ficha o captura cuando cambien los datos documentales. Si se requiere una decisión humana, mostrar las diferencias antes de descartar lo ingresado.

## Verificación y límites

- Se contrastaron los 27 archivos cambiados con sus huellas de GitHub. Pasaron las 75 pruebas Python, la compilación de React y la regresión de la interfaz anterior.
- Playwright completó 23 casos sintéticos. El filtro del Cuaderno pasó además seis repeticiones aisladas. Se omitió la prueba que requiere la base privada. Se comprobó por separado la huella del JSON de OP01, su oración inicial y la presentación de ocho limitaciones y cuatro acciones en React.
- Pasó el paquete independiente de los cuatro hallazgos. El guion anterior de diagnóstico general presuponía que una ficha pendiente habilitaba el análisis. Actualicé sus datos ficticios para declarar la autoría publicada y verificar la fuente. El recorrido completo pasó.
- El [flujo de GitHub Actions](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/3bd882d28b1a704c1b01cd6f687e5202d58d5c80/.github/workflows/ci.yml#L28-L42) ya incluye React. GitHub no devolvió una ejecución asociada a esta revisión al consultar el commit.
- La ficha de memoria sigue [en etapa provisional](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/3bd882d28b1a704c1b01cd6f687e5202d58d5c80/docs/13_12/TrazaClara_Revision_87fabe8.md#L80-L87). La interpretación y la fundamentación siguen pendientes de juicio humano.

Se usaron copias aisladas, datos ficticios y simulaciones. Se preservaron el repositorio remoto, las decisiones científicas y las bases originales. El paquete de pruebas incluye un auditor de lectura local para identificar versiones históricas que requieren revisión.

## Implementación y comprobación en la copia local

| Hallazgo | Comportamiento comprobado |
| --- | --- |
| Pasajes PMC históricos | El diagnóstico, la evaluación documental, la preparación de OP01 y el inspector consultan la versión de fuente enlazada en la captura y citada por el pasaje. La API conserva los registros originales y expone por separado la procedencia para un uso nuevo. En una base migrada de 6 a 7, tanto la cita antigua como la idéntica recién registrada dieron HTTP 400. Un plan previo que contenía la cita pendiente dio HTTP 409 antes de encolar una tarea. La captura vinculada a la versión de fuente verificada dio HTTP 200. |
| Cierre del ciclo | Rechazar una propuesta conserva la operación pendiente de evaluar. La API devuelve HTTP 409 si se intenta cerrar o reabrir el ciclo antes de evaluarla. Después de registrar la evaluación, el cierre motivado conserva el historial. La cancelación explícita mantiene su propia transición. React avisa que una propuesta en reformulación seguirá abierta en la bandeja tras el cierre. |
| Archivos reimportados | Cada cambio en localizador, condiciones de uso o nivel de contenido genera otra captura. Otra ficha bibliográfica también conserva su propia asociación. Los bytes originales se guardan una sola vez por SHA-256 y una repetición exacta devuelve la captura existente. Las citas previas conservan sus referencias versionadas. |

### Evidencia del paquete complementario

Se incorporó [TrazaClara_Pruebas_3bd882d.zip](TrazaClara_Pruebas_3bd882d.zip), SHA-256 `a2f349273b262f6deed3b2bba30ec34bc5268b0fbc54b17f5d8dadddd2c2004d`. El informe incluido coincide con la revisión original. El ZIP se conservó tal como se recibió.

| Guion | Resultado |
| --- | --- |
| `contraste.py` | Pasó la migración desde una copia de `87fabe8`, los 12 controles de procedencia, las tres variaciones de captura y el control de ficha nueva. Confirmó el HTTP 409 antes de evaluar y el reenvío de la propuesta con el ciclo cerrado y su evaluación conservada. El primer intento dejó abierta una conexión SQLite al efectuar la limpieza en Windows. Se cerraron explícitamente las conexiones en una copia temporal del guion y se repitió el contraste. |
| `recorrido_v7.py` | Pasaron la escritura y recuperación versionadas, la evaluación simulada, el cierre y la preparación ficticia de OP16. Coincidieron la huella, el rango de la oración archivada de OP01 y los recuentos de limitaciones y acciones. |
| `prueba_interfaz.py` y `navegador.ts` | Pasaron los dos recorridos adicionales en Chromium. La reformulación siguió abierta tras el cierre evaluado. Dos importaciones con los mismos bytes conservaron fichas distintas, el segundo localizador y sus condiciones de uso. |
| `revisar_pmc.py` | En sendas copias de la observación de calibración y de C01, identificó las cuatro versiones históricas de las dos citas PMC. Las dos citas v2 atribuidas a Evans-Lacko y Wollburg enlazan versiones de fuente v1, ambas pendientes y sin verificación explícita. Las copias conservaron sus huellas tras el examen. |

El cotejo de las dos fuentes sigue siendo una decisión humana para cualquier uso nuevo. La observación archivada conserva sus citas y su resultado. Pasaron 77 pruebas Python, 24 casos sintéticos de Playwright, la comprobación opcional de OP01 en una copia temporal, la compilación y la regresión de la interfaz anterior. Coincidieron las huellas SHA-256 de las cinco bases SQLite locales antes y después de las pruebas. La ejecución remota de CI queda por verificar.
