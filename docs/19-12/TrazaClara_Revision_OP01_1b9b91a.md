# TrazaClara Research · Revisión de la ficha de memoria de OP01

19 de diciembre de 2026 · [Versión publicada en main](https://github.com/OsvaldoVegaOses/TrazaClara-Research/commit/1b9b91af7795ff9f0cfd6bacf53541b7f1287bef) · [Cambios desde la revisión anterior](https://github.com/OsvaldoVegaOses/TrazaClara-Research/compare/3bd882d28b1a704c1b01cd6f687e5202d58d5c80...1b9b91af7795ff9f0cfd6bacf53541b7f1287bef)

**La ficha funciona para reconstruir y discutir lecturas de OP01. Antes de medir si ayuda a corregir inferencias, conviene resolver cómo se identifica lo que el modelo ya recibió.** La prueba de dos revisores sigue pendiente.

GitHub muestra dos cambios desde la revisión del 13 de diciembre. El primero corrigió los tres hallazgos de aquella entrega. El segundo corresponde a la ficha del 19 de diciembre a las 16:07 de Chile. Su identificador abreviado es `1b9b91a`.

## Qué demostró la prueba técnica

Se puede recuperar la hipótesis y su oración de referencia, reconstruir la entrada enviada, evaluar por separado las vías material y psicosocial, justificar el juicio y leer las versiones de cada persona. En el ensayo adicional guardé siete versiones de prueba. Cada una conservó el juicio anterior. Registrar esas lecturas dejó intactos los objetos, las relaciones, los eventos, las ejecuciones, las tareas, los ciclos, las decisiones y la bandeja.

| Comprobación | Resultado independiente |
| --- | --- |
| Python | 83 pruebas aprobadas, incluidas las seis de memoria. |
| React y Playwright | Compilación correcta y 25 casos sintéticos aprobados. El caso opcional con la base privada quedó omitido. |
| Interfaz anterior | Pasaron la revisión sintáctica y la regresión en Chromium. |
| SQLite | Abrí dos veces con el servidor actual una base temporal creada con el esquema 7. Las 23 tablas y sus 17 filas sintéticas se conservaron. Se añadió la tabla de fichas en el esquema 8. |
| Procedencia y cierre anteriores | En la migración del esquema 6 al 8, las dos citas con fuente pendiente quedaron excluidas. El control verificado fue admitido. El cierre sin evaluación devolvió 409. Las reimportaciones con datos distintos conservaron nuevas capturas. |
| Calibración y LRC-001-A | Los 14 archivos comparados entre `feb3f0c` y `1b9b91a` coinciden byte a byte. Coincidieron también las huellas de la solicitud y la salida de OP01. |

## Hallazgos que afectan la interpretación de los resultados

### 1. Una frase ya enviada puede contarse como material omitido

Tomé el pasaje de Wollburg incluido en la solicitud. Registré una copia con el mismo DOI y localizador, primero completa y luego limitada a su primera oración. La API y el navegador se comportaron así.

| Prueba con «Otra sección de la misma publicación» | Resultado |
| --- | --- |
| Pasaje completo de 298 caracteres | La interfaz lo excluyó y la API respondió 400. |
| Primeros 140 caracteres, íntegramente incluidos en el pasaje anterior | La interfaz los ofreció y la API guardó la ficha con respuesta 200. |
| Texto distinto de control, con el mismo DOI | La API admitió el registro. |

El control actual compara igualdad del texto completo. La [API](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/1b9b91af7795ff9f0cfd6bacf53541b7f1287bef/memory_review.py#L57-L83) normaliza espacios y el [selector de React](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/1b9b91af7795ff9f0cfd6bacf53541b7f1287bef/frontend/src/MemoryReview.tsx#L97-L110) compara las cadenas directamente. Una lectura más precisa de una frase conocida podría atribuirse por error a la recuperación de evidencia ausente.

**Corrección prioritaria.** Si el texto está íntegramente dentro del pasaje ya enviado, ofrecer su registro como relectura de esa solicitud. Para solapamientos parciales, mostrar los dos pasajes, señalar la coincidencia y pedir que se identifique qué agrega el nuevo contexto. Conservar el localizador y usar el mismo criterio en la API y el formulario.

### 2. El origen de una lectura propia puede confundirse con literatura posterior

Un resumen propio quedó correctamente excluido de «Otra sección». Pude seleccionarlo en «Literatura revisada después», marcarlo como «Observación empírica» y guardar la ficha. Al volver a entrar, permanecía visible la etiqueta «Registro interno». También pude registrar la copia completa del pasaje ya enviado bajo literatura posterior con un identificador nuevo.

**Alcance.** La ficha conserva el origen interno y el juicio provisional del revisor. El ensayo no convirtió el resumen en evidencia externa verificada ni incorporó conocimiento. El riesgo aparece al reconstruir qué respaldo nuevo aportó la revisión.

**Corrección.** Separar el origen del texto, la fecha de lectura y la función que le atribuye el revisor. Ofrecer «Interpretación propia posterior» y «Relectura de material enviado». Si una lectura afirma un resultado empírico, enlazar el pasaje de la publicación que lo sustenta. [Regla para literatura posterior](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/1b9b91af7795ff9f0cfd6bacf53541b7f1287bef/memory_review.py#L78-L83).

### 3. Falta la instrucción que recibió el modelo

La huella está bien calculada sobre el archivo íntegro. El [servidor](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/1b9b91af7795ff9f0cfd6bacf53541b7f1287bef/memory_review.py#L32-L41) entrega el contenido de `input`. El [formulario](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/1b9b91af7795ff9f0cfd6bacf53541b7f1287bef/frontend/src/MemoryReview.tsx#L61-L71) muestra el objetivo, la pregunta y los dos pasajes. Queda fuera `instructions`.

La [solicitud original](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/1b9b91af7795ff9f0cfd6bacf53541b7f1287bef/docs/experiments/LRC-001-A/condicion-a.json) ya pedía «Evita extrapolar causalidad al horizonte vital». Para atribuir novedad a la cautela de la respuesta, el revisor necesita conocer ese antecedente.

**Corrección.** Mostrar las instrucciones en un bloque desplegable y permitir citarlas como parte de la solicitud. Conservar separados el encargo, la literatura y la interpretación posterior.

## Condiciones para una evaluación con dos personas

Con la segunda identidad recuperé las siete versiones de la primera por la API antes de registrar un juicio. En una prueba separada comprobé la misma visibilidad en el navegador. La [guía](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/1b9b91af7795ff9f0cfd6bacf53541b7f1287bef/docs/13_12/TrazaClara_Proxima_entrega.md#L125-L137) describe correctamente el historial compartido. Es apropiado para debatir discrepancias. Para obtener primeras lecturas independientes propongo este recorrido.

1. Usar OP01 para familiarizarse con la ficha. La implementación actual está vinculada a esa ejecución. Para evaluar otros casos habrá que parametrizar la referencia archivada o preparar expedientes separados.
2. Entregar a ambos revisores los mismos antecedentes por caso. Alternar el formato de lectura entre personas y casos. Incluir ejemplos con una extrapolación y controles cuyo juicio inicial sea defendible.
3. Recoger por separado el primer juicio, su cita y el tiempo empleado. Conservar esa versión antes de abrir el historial compartido. Una sesión separada en el mismo proyecto deja visible el historial.
4. Comparar correcciones justificadas, falsas alarmas, aciertos conservados y tiempo por caso. Registrar por separado los cambios motivados por nueva evidencia, por relectura y por discusión entre revisores.

## Límites de esta revisión

El [registro del equipo](https://github.com/OsvaldoVegaOses/TrazaClara-Research/blob/1b9b91af7795ff9f0cfd6bacf53541b7f1287bef/docs/13_12/TrazaClara_Revision_3bd882d.md#L86-L88) informa que las dos citas v2 de la calibración enlazan fuentes v1 pendientes. No tuve acceso a las cinco bases originales para repetir ese cotejo, comprobar sus huellas ni ejecutar el caso privado. El paquete incluye un lector compatible con los esquemas 6 a 8. El auditor anterior se detenía en el esquema 8.

La consulta de GitHub no devolvió una ejecución remota de Actions para este commit. Las comprobaciones descritas se hicieron localmente con bases temporales. No hubo llamadas de inferencia, cambios en el repositorio remoto ni decisiones sobre OP01, AV01, C01 o LRC-001-A.
