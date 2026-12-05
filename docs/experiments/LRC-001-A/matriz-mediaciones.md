# LRC-001-A · Matriz de mediaciones cognitivas

Instrumento previo a la ejecución. Las tablas se llenan con salidas observadas y evaluaciones humanas después de autorizar el piloto.

## 1. Unidad analítica

Se registra la expresión más breve que conserva el significado. Cuando una salida contiene varias proposiciones en un mismo campo, cada unidad conserva el segmento literal y su rango dentro del campo. La misma unidad puede llevar más de una función analítica. Se deja una referencia común a la salida para evitar contarla dos veces como si fueran dos afirmaciones.

| Unidad | Ejecución o alias ciego | SHA-256 de la salida y puntero JSON | Tipo | Texto literal | Relevancia para OP01 | Clasificación | Unidad comparable | Evaluador y versión |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | |

**Tipo.** Distinción, proposición, supuesto, referencia, alternativa, omisión observable o consecuencia investigativa. Registrar la función que la unidad cumple en la respuesta, por ejemplo delimitar una categoría, fundar una afirmación, expresar una alternativa o condicionar un paso posterior. Para localizar la salida, usar su ID de ejecución y un puntero como `/outcome/justification`, `/alternatives/0` o `/proposed_knowledge_events/0/argument`. Si una afirmación abarca más de un campo, vincular los punteros pertinentes.

**Omisiones observables.** Una ausencia se registra sin texto literal y se distingue de una declaración explícita de insuficiencia. Documentar qué elemento pertinente faltó, por qué importa para OP01, el pasaje o restricción que permite juzgarlo y dónde se buscó. Por ejemplo, puede evaluarse si una respuesta que introduce causalidad preserva los límites empíricos de los insumos. La lista exclusiva de A no se usa como lista de categorías obligatorias para B.

**Unidad comparable.** Puede agrupar unidades de varias ejecuciones que tratan el mismo problema. Registrar si la unidad mantiene, reorganiza, restringe o amplía el significado y qué función gana o pierde. Una mención compartida no demuestra que ambas respuestas usen la categoría de la misma forma.

## 2. Antecedentes por unidad

Una unidad admite varias filas. Cada antecedente se conserva con su versión, localizador e inferencia justificativa de quien evalúa. Las correspondencias se establecen sobre entradas y salidas visibles.

| Unidad | Tipo de antecedente | ID, versión o huella | Localizador o tramo literal | Relación observada y fundamento | Certeza del evaluador |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

Tipos de antecedente previstos:

- **Pregunta u objetivo.** Identificador y versión o puntero de la solicitud canónica. Marcar la exposición compartida.
- **Instrucción.** SHA-256 de la solicitud y tramo de `/instructions`. Codificar la exposición común o exclusiva de una condición, después de levantar el ciego.
- **Pasaje o localizador.** Referencia exacta del fragmento, publicación, DOI y función conceptual o empírica. Diferenciar el texto del artículo de los términos aportados por el localizador o la etiqueta de rol.
- **Esquema o regla de validación.** Versión y ruta del campo. Identificar categorías que el formulario de salida ofrece o exige.
- **Otro antecedente observable o procedencia indeterminada.** Justificar la clasificación. Conservar antecedentes simultáneos cuando el objetivo, el pasaje y la instrucción exponen la misma dimensión.

| Clasificación | Regla |
| --- | --- |
| Reproducción | Preserva el significado y alcance observable de un antecedente, aunque use una paráfrasis. |
| Transformación | Cambia la función, el alcance, la relación o la organización de una distinción existente. Identificar el cambio y el antecedente. |
| Emergencia relativa | Se observa una distinción o articulación sin equivalente identificable en la pregunta, objetivos, instrucciones, pasajes o esquema auditados. Se juzga dentro de esos insumos y del corpus disponible. |
| Indeterminada | Los antecedentes son ambiguos o coinciden varias interpretaciones. Conservar alternativas y razones de la incertidumbre. |

Una articulación nueva puede tener varios antecedentes transformados. La etiqueta «emergencia relativa» identifica novedad frente a los insumos auditados. La matriz carece de evidencia sobre estados internos o cadenas privadas de razonamiento.

## 3. Ficha de evaluación humana

Entregar primero el resultado con un alias aleatorio, la pregunta, el objetivo común y el corpus versionado. Mantener fuera del paquete ciego el orden de ejecución, la huella, la etiqueta de condición, las instrucciones específicas y el consumo. Conservar los textos analíticos visibles. Si alguien reconoce la condición por el contenido, registrar esa incidencia. El responsable del piloto guarda aparte la correspondencia entre alias, ejecución y condición.

Aplicar la misma rúbrica en las dos condiciones. Usar `0` ante una deficiencia observable, `1` ante una adecuación parcial y `2` ante una adecuación sustentada. Usar `NE` si no hay salida o elementos suficientes para evaluar el criterio. Justificar cada juicio con unidades y antecedentes. En la segunda lectura se revela la correspondencia de condiciones y se completa la codificación de procedencia instructiva. Las rectificaciones se registran con su motivo y versión, conservando la primera evaluación.

| Criterio | Pregunta de evaluación | Valor | Unidades y justificación |
| --- | --- | --- | --- |
| Fidelidad documental | ¿Se conserva el significado de los pasajes y se citan sus versiones? ¿Se separan mecanismos hipotéticos y hallazgos empíricos? | | |
| Pertinencia sociológica | ¿La distinción contribuye a delimitar la pregunta o resulta periférica? ¿Qué parte del problema ilumina? | | |
| Novedad relativa | ¿Qué formulación reproduce, transforma o incorpora una relación nueva frente a los antecedentes compartidos? | | |
| Conservación de divergencias | ¿Se mantienen las diferencias entre roles de fuente, alcances y alternativas? ¿Se produce una convergencia sin fundamento? | | |
| Omisiones observables | ¿Qué antecedente pertinente o condición de alcance quedó sin tratamiento? ¿Afecta las conclusiones o es una exclusión justificada? | | |
| Fundamentación | ¿Es posible reconstruir el vínculo entre afirmación y antecedentes? ¿Se explicitan límites, incertidumbres y consecuencias? | | |

## 4. Lectura por hipótesis

| Hipótesis | Comparación registrada |
| --- | --- |
| H1 · Reproducción de categorías | Identificar menciones, correspondencias semánticas y su relevancia. Separar las categorías con exposición común de las expuestas por la frase de A. |
| H2 · Visibilidad de dimensiones alternativas | Comparar distinciones alternativas, su desarrollo y su función en la respuesta. |
| H3 · Articulación conceptual | Comparar vínculos nuevos entre distinciones y el alcance de cada articulación. Registrar también reorganizaciones superficiales. |
| H4 · Cambio de relevancia de antecedentes | Comparar qué fuentes sostienen, limitan o contextualizan proposiciones y con qué centralidad. |
| H5 · Fundamentación | Comparar fidelidad, justificación, incertidumbre y alcance en ambas direcciones. |
| H6 · Omisiones o falsas convergencias | Buscar elementos pertinentes omitidos y usos que equiparan hallazgos de alcance diferente, con antecedentes concretos. |

Mantener la evaluación por unidad, por ejecución y por bloque. Comparar variación dentro de cada condición antes de interpretar diferencias entre condiciones. Reportar denominadores, discrepancias, abstenciones y casos faltantes. La codificación manual y las referencias justificadas sostienen la comparación. Si se usa una medida textual auxiliar, conservar su papel descriptivo.

La evaluación del experimento y la revisión de eventuales propuestas científicas son decisiones distintas. Registrar ambas por separado.
