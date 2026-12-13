# TrazaClara Research · Revisión de la primera entrega

13 de diciembre de 2026 · [Versión examinada](https://github.com/OsvaldoVegaOses/TrazaClara-Research/tree/87fabe81d040f558ac2ae098c4e2c971ceafc787) · [Criterios acordados](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/docs/13_12/TrazaClara_Proxima_entrega.md)

**Recomiendo usar la entrega en un piloto controlado y corregir primero la procedencia documental.** Ya se puede escribir una interpretación, recuperar su origen y tomar por separado las decisiones sobre un resultado y una propuesta. Sigue abierta una vía por la cual una lectura propia puede convertirse en insumo externo verificado.

## 1. La vía de captura cambia el valor que se asigna a la evidencia

**Prioridad alta.** En una base temporal registré una sola fuente pendiente. Mantuve la misma pregunta, usuario, versión de fuente, texto completo, localizador y confirmación de consulta. La frase ficticia fue «El formulario consigna una renuncia». También añadí un resumen propio con una afirmación que el documento original omitía.

| Registro | Procedencia del pasaje | Evaluación documental del ciclo |
| --- | --- | --- |
| Frase del TXT importado | Pendiente | HTTP 400. Exige procedencia verificable. |
| Misma frase pegada manualmente | Verificada | HTTP 200. Habilita OP01 como candidata. |
| Resumen propio «Mi lectura es que se trató de una decisión libre» | Verificada | HTTP 200. Habilita OP01 como candidata. |

La fuente siguió pendiente. La prueba terminó con cero ejecuciones y cero eventos. Se demostró la admisión de un insumo, sin llegar a inferir ni incorporar una conclusión. En un estudio sobre decisiones voluntarias importa poder reconstruir quién atribuyó la voluntariedad, en qué momento y con qué respaldo.

[Registro de pasajes](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/documents.py#L240-L272) guarda el origen en el pasaje solo si hay una sección de archivo. [Clasificación](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/research.py#L232-L240) asigna verificación externa cuando el origen documental difiere de `local_file`, incluso si falta el campo. [Selección de insumos](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/adaptive.py#L151-L180) usa esa clasificación para admitir el pasaje. La [guía de Biblioteca](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/docs/BIB-001.md#L29-L35) permite registrar resúmenes humanos.

**Corrección propuesta.** Registrar siempre el origen de la captura. Distinguir la coincidencia literal con el documento guardado, la verificación de la fuente y la autoría del texto. Separar el resumen publicado del resumen elaborado por el equipo. Conservar las consultas humanas y permitir referenciarlas en el Cuaderno. Revisar las capturas manuales históricas mediante una lista de casos, sin cambiar sus versiones de forma automática.

**Aceptación.** El mismo pasaje de la misma versión de una fuente pendiente recibe el mismo tratamiento al pegarse y al importarse. La prueba propuesta exige una verificación explícita antes de admitirlo como evidencia externa para OP01. Añadir un control positivo con fuente verificada y otro con resumen propio de esa misma fuente. Este último debe conservar la autoría del investigador incluso cuando la publicación ya esté verificada.

## 2. Los reintentos pueden duplicar registros

**Prioridad alta.** En Chromium dejé que el servidor guardara y descarté únicamente la respuesta antes de que llegara al formulario. Reintenté sin cambiar el contenido. Pasé de uno a dos identificadores distintos en cada caso, tanto en proyecto como en pregunta y memo. Las pruebas del repositorio ya contemplan la interrupción previa al guardado y el fallo posterior del listado. Falta cubrir el intervalo entre la escritura y la recepción de su confirmación.

[Creación del proyecto](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/frontend/src/NewProjectDialog.tsx#L33-L53) · [Cuaderno](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/frontend/src/NewQuestionDialog.tsx#L60-L78) · [Mecanismo actual para fuentes](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/server.py#L161-L180)

**Aceptación.** Generar una clave por intento de creación y conservarla si se reintenta el mismo envío. El servidor debe reconocer la identidad, el proyecto cuando corresponda, la operación y el contenido. Al repetir el envío se recupera el mismo ID con un único registro de creación. Un envío deliberadamente nuevo debe permitir un título idéntico. Probar también dos peticiones simultáneas y un cambio de contenido con la misma clave.

## 3. Una propuesta devuelta queda sin salida en React

**Prioridad media.** Probé una propuesta independiente. Tras seleccionar «Solicitar reformulación», la versión 2 quedó en la bandeja con el aviso «Esta versión carece de una transición disponible en este espacio». Al reenviarla por la API con argumento, transformación y motivo, la versión 3 volvió a propuesta.

[Formulario de revisión](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/frontend/src/Review.tsx#L91-L106) · [Transición disponible](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/research.py#L370-L389)

**Aceptación.** Dar acceso al reenvío desde React para la identidad autorizada. Al recargar se recuperan la versión y su justificación. Una versión desactualizada recibe 409 y conserva el borrador. Comprobar también una propuesta agrupada y mantener separada la evaluación previa de la operación.

## 4. La recaptura manual puede perder el localizador y las condiciones de uso

**Prioridad media.** Registré el mismo texto en la misma fuente y nivel, cambiando «Línea 1» a «Línea 7» y «Material propio» a «Solo uso interno». El servidor devolvió la primera ficha, misma versión y datos anteriores, sin indicar duplicado. La interfaz usa «Documento registrado» cuando falta ese aviso. La comprobación de la respuesta fue por HTTP y la del mensaje, por lectura del código.

[Comparación de capturas](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/documents.py#L109-L137) · [Confirmación visual](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/frontend/src/Library.tsx#L101-L106)

**Aceptación.** Conservar ambas ubicaciones o informar la diferencia y pedir una decisión explícita. Mantener la versión de origen de cada cita. Es compatible guardar una sola copia física e identificar por separado las capturas documentales.

## Comprobaciones y límites

| Comprobación | Resultado de esta revisión |
| --- | --- |
| Escritura y recuperación | Desde una sesión vacía se crea un proyecto, una pregunta, un memo, la fuente, el texto, un pasaje y una interpretación. Se recupera la versión citada después de volver a entrar. Se verifican permisos, conflicto 409 y conservación del borrador. |
| Evaluación simulada | Dos acciones seleccionadas quedan registradas. Se rechaza el cierre con una propuesta pendiente y se admite después de la decisión separada. También se recupera una evaluación independiente sin evento registrado. |
| Python, compilación y navegador anterior | 72 de 72 pruebas aprobadas con pypdf 7.2.0. Compilaron TypeScript y Vite. Pasaron la comprobación sintáctica y la regresión de la interfaz anterior. Pasó el diagnóstico independiente TrazaClara_Prueba_local.py. |
| React y Chromium | Primera pasada con 18 aprobadas, 1 fallo del filtro del Cuaderno y 1 omitida. El filtro pasó 6 repeticiones aisladas. Segunda pasada con 19 aprobadas y 1 omitida. La prueba omitida requiere una copia privada de OP01. |
| OP01 archivado | Comprobé la huella, la oración original en el intervalo [0, 112) y el componente React con el JSON. Aparecen 3 limitaciones generales, 1 del resultado, 3 de objetos, 1 de la sugerencia y 4 acciones. La revisión de la base privada sigue fuera del alcance de esta comprobación. |
| Integración continua | La [ejecución en GitHub](https://github.com/OsvaldoVegaOses/TrazaClara-Research/actions/runs/49121983028) figura fallida sin pasos o registros disponibles para determinar la causa. El [flujo actual](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/.github/workflows/ci.yml#L18-L31) omite la compilación y las pruebas de React. |

La causa del fallo intermitente del [filtro](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/87fabe81d040f558ac2ae098c4e2c971ceafc787/frontend/tests/workspace.spec.ts#L618-L620) queda abierta. Conviene comprobar si el cambio de página limpia el aviso de guardado y vuelve a montar el campo mientras se escribe. Añadir el flujo de React con datos sintéticos a la integración continua.

## Siguiente decisión

Corregir primero la clasificación de las fuentes y los reintentos. Después, completar el reenvío y la recaptura. Para la prueba de memoria, conservar la oración de OP01 y separar en la ficha el pasaje original, la interpretación y el fundamento que permite sostener o revisar cada parte de la hipótesis. La procedencia exacta de la oración ya está comprobada. Su respaldo sigue sujeto a evaluación humana.

Trabajo realizado en copias y bases temporales. Se conservaron el repositorio remoto, las decisiones de la investigación y el protocolo LRC-001-A. La revisión no requirió nuevas llamadas de inferencia.

## Implementación en la copia local

| Hallazgo | Resultado |
| --- | --- |
| Procedencia documental | Un pasaje guarda el origen de captura, la autoría, el cotejo con el texto y la verificación de la versión citada de la fuente. El mismo texto pegado o importado desde una fuente pendiente queda fuera de la evaluación documental de OP01. Ambos recorridos se admiten cuando el texto es de la publicación y la versión de fuente está verificada. Un resumen propio conserva el registro interno y su autor incluso si cita una fuente verificada. Biblioteca muestra las capturas manuales históricas que requieren revisión, con enlaces a sus versiones y pasajes. |
| Reintentos de creación | React conserva la clave de la solicitud durante el reintento del mismo contenido. SQLite registra el recibo junto con el proyecto, la pregunta o el memo. Dos solicitudes simultáneas devuelven el mismo ID. Reusar la clave con otro contenido devuelve HTTP 409 y una clave nueva permite crear otra entrada con el mismo título o texto. |
| Reformulación | La identidad revisora puede corregir argumento y transformación, motivar el reenvío y recuperar la versión y su motivo al volver a entrar. El caso concurrente devuelve HTTP 409, conserva el borrador y permite consultar la versión vigente. El reenvío de una propuesta agrupada conserva la evaluación anterior de la operación. |
| Recaptura manual | Cambiar el localizador o las condiciones de uso conserva otra captura. La cita anterior sigue resolviendo su propio documento y versión. Una repetición exacta muestra la confirmación de captura existente. |
| Filtro de Cuaderno y CI | La notificación de guardado dejó de remontar el campo de búsqueda. La consulta escrita permanece mientras se registra una entrada. El flujo de GitHub Actions instala el Chromium de Playwright y ejecuta compilación y pruebas sintéticas de React, además de la interfaz anterior. La ejecución remota queda por verificar. |

Pasaron 75 pruebas Python, la compilación, la regresión de la interfaz anterior y 23 casos Playwright con datos ficticios. El recorrido del filtro pasó otras seis repeticiones. El caso de OP01 se omitió en la suite sintética y pasó por separado con una copia temporal de la observación archivada. Las cuatro bases históricas comparadas conservaron sus huellas. Durante el trabajo, la base de la instancia local activa pasó al esquema 7, que añade los recibos de creación.

### Ficha provisional para la prueba de memoria

| Campo | Registro |
| --- | --- |
| Pasaje original | «Una transferencia previsible podría reducir la incertidumbre material y facilitar compromisos a más largo plazo.» OP01, `/proposed_objects/2/text`, intervalo `[0,112)`. [Anclaje y huella](TrazaClara_Proxima_entrega.md#después-de-esta-entrega--primera-prueba-de-memoria). |
| Interpretación | Pendiente. Registrar la lectura propuesta, la identidad revisora y la fecha. |
| Fundamento | Pendiente. Citar los antecedentes versionados de cada vía, material y psicosocial, e indicar qué observación, contraevidencia o falta de datos sostiene cada juicio. |
| Revisión | Pendiente. Conservar el juicio anterior, la objeción y el motivo por el que cada parte de la hipótesis se sostiene o requiere reformulación. |
