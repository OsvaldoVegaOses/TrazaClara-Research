# Revisión de la memoria de OP01 · 19 de diciembre de 2026

La implementación parte de `main` en `1b9b91a`. Se conservaron el [informe original](TrazaClara_Revision_OP01_1b9b91a.md) y su [paquete de diagnóstico](TrazaClara_Pruebas_OP01_1b9b91a.zip). La ficha sigue vinculada al ejemplo archivado de TCE-CAL-001. Las decisiones científicas sobre OP01, AV01 y C01 siguen pendientes.

## Cómo registrar la lectura

En **Reflexividad → Prueba de memoria · OP01**, abre **Solicitud enviada → Instrucciones literales de OP01**. El encargo ya incluía la cautela sobre extrapolar causalidad al horizonte vital. Para atribuir una lectura a ese encargo, elige **Instrucciones de la solicitud**. Se conserva el puntero `/instructions` y la huella del cuerpo enviado. La pregunta y los dos pasajes se citan por separado en **Solicitud enviada**.

| Si encuentras… | Cómo registrarlo |
| --- | --- |
| Una copia o un recorte íntegramente incluido en un pasaje enviado | Elige **Relectura de material enviado**. Se compara el texto aunque el identificador sea nuevo. El inspector abre la versión seleccionada con su propio localizador. |
| Una coincidencia parcial | Compara el texto resaltado con el pasaje del envío. Explica qué aporta el contexto adicional. Este requisito también se aplica a un pasaje de respaldo. |
| Otra sección de una publicación enviada | Selecciona un pasaje de publicación consultado con el mismo DOI. Verifica la sección y su relación con el pasaje original. |
| Un resumen del investigador o una interpretación guardada como memo | Elige **Interpretación propia posterior**. La lectura conserva su origen y la fecha de identificación declarada. El inspector permite consultar la autoría del registro. |
| Un resultado empírico atribuido a una interpretación o ficha bibliográfica | Enlaza un pasaje de publicación de la solicitud o una versión consultada en el proyecto. Una nota, un registro simulado o una ficha bibliográfica por sí solos son insuficientes. La cita de un pasaje pendiente conserva ese estado. |

El [servidor](../../memory_review.py) entrega las opciones válidas por versión y vuelve a calcularlas al guardar. El [formulario](../../frontend/src/MemoryReview.tsx) consume esa lista. Para las coincidencias completas se normalizan Unicode NFC, mayúsculas y espacios. En las parciales se buscan bloques de al menos tres palabras consecutivas o dos palabras que sumen 16 caracteres o más. Este umbral de diseño reduce coincidencias triviales y puede omitir coincidencias breves. Se conservan los intervalos sobre el texto original en puntos de código Unicode. La comparación literal puede pasar por alto paráfrasis, traducciones y cambios de puntuación. La contribución y la independencia de las fuentes las evalúa el revisor.

Se mantiene el esquema SQLite 8. Las versiones históricas conservan lo declarado en su momento. Al editar una versión antigua puede ser necesario seleccionar otra categoría y justificar de nuevo un solapamiento. Una nueva lectura agrega una versión y actividad. No evalúa la operación, modifica la fuente ni incorpora conocimiento.

## Práctica opcional en pareja

El historial normal se comparte desde la primera ficha. Para ensayar primeras lecturas independientes, usa un proyecto de práctica **sin lecturas de OP01 previas**.

1. El propietario prepara los antecedentes y comprueba que haya dos identidades distintas con permiso de revisión. Puede participar el propietario.
2. En **Preparar práctica con dos personas**, el propietario elige la pareja antes de registrar cualquier ficha. La selección queda fija en el proyecto. Si un participante pierde acceso, la práctica queda pendiente hasta que recupere su permiso.
3. Cada participante trabaja con su sesión. Registra su interpretación, ambas vías, como mínimo una cita y el tiempo empleado en segundos. La primera versión se conserva sin cambios. Hasta que ambas personas terminen, la API solo entrega a cada una su propia lectura.
4. Tras guardar la segunda lectura, pulsa **Actualizar datos** en la otra sesión. El historial queda disponible para los miembros con permiso de revisión. En versiones posteriores se pueden indicar por vía los motivos de revisión, entre ellos nueva evidencia, relectura y discusión entre revisores.

`POST /api/projects/{proyecto}/memory/op01/pair` registra la pareja y el último número de secuencia de los objetos disponibles. `GET` y `POST` de `/memory/op01` aplican ese corte durante las dos entregas iniciales, incluidos los respaldos. Las otras vistas del proyecto siguen operativas. La actividad registra quién guardó y cuándo, sin incluir su juicio. El tiempo es autodeclarado. El ejercicio separa las primeras respuestas en la aplicación y no proporciona anonimato ni aislamiento del resto del proyecto.

### Evaluación científica por realizar

Reserva OP01 para familiarización. Prepara expedientes separados para casos nuevos con idénticos documentos versionados por caso. Alterna entre dos personas el formato habitual y la ficha, invirtiendo la asignación en el siguiente caso. Incluye extrapolaciones y controles defendibles. La aplicación aún está vinculada a OP01. Para otros casos, usa esta pauta en expedientes separados y conserva los primeros registros antes de abrir la discusión.

| Caso y versión | Revisor y formato | Juicio inicial y cita exacta | Segundos | Juicio posterior y motivo | Corrección justificada, falsa alarma o acierto conservado |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

Comprueba con el pasaje citado si la corrección está justificada. Registra falsas alarmas cuando se objete sin fundamento un juicio defendible. Compara también los controles preservados y el tiempo por caso. La prueba con identidades ficticias solo verifica el comportamiento de la aplicación.

## Evidencia de la copia local

| Comprobación | Resultado |
| --- | --- |
| Diagnóstico del ZIP con `probar_memoria.py --exigir` | Antes de corregir, código 1 por los tres hallazgos. Después, código 0. El recorte de 140 caracteres de Wollburg, la copia completa como literatura posterior y el resumen propio en categoría incorrecta recibieron HTTP 400. El pasaje distinto con el mismo DOI recibió 200. |
| `prueba_interfaz.py` y `navegador.ts` | Chrome reprodujo las opciones incorrectas antes del cambio. En la repetición se mostraron las instrucciones y quedaron excluidas la copia, el recorte y el resumen de las categorías cuestionadas. El guion termina al comprobar la exclusión. El recorrido nuevo del repositorio cubre el guardado y la recuperación. |
| `probar_migracion.py` | Partiendo de `3bd882d`, dos aperturas conservaron 23 tablas y 17 filas sintéticas al pasar del esquema 7 al 8. |
| `cotejar_copia.py` | Las copias temporales de la observación de calibración y de C01, ambas con esquema 6, conservaron sus huellas. En ambas, las citas v2 de Evans-Lacko y Wollburg remiten a fuentes v1 con verificación explícita pendiente. |
| [Pruebas de API](../../tests/test_memory_review.py) | `python -B -m unittest discover -s tests -v` aprobó 87 pruebas, incluidas 10 de memoria. |
| [React y Chrome](../../frontend/tests/workspace.spec.ts) | `npm run build` aprobado. `npm test` aprobó 26 recorridos sintéticos. El caso opcional omitido pasó aparte con una copia temporal de OP01. Pasaron la sintaxis de JavaScript y `node tests/browser.cjs`. |
| Integridad | Las cinco bases originales conservaron sus huellas. Coincidieron con Git los 14 archivos de calibración y LRC-001-A comparados. El ZIP mantiene SHA-256 `ce5a88365288e4e7a0df02c9a5502c3a82a0b3d3d10dfa3d122015c61eb14d32`. |

La comprobación fue local. No se ejecutaron inferencias pagadas ni se alteraron los cuerpos o el orden experimental.
