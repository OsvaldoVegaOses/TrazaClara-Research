# LRC-001-A v0.2 · Matriz de mediaciones cognitivas

Instrumento previo a la ejecución. Las tablas se llenan con salidas observadas y evaluaciones humanas después de autorizar el piloto.

## 1. Unidad analítica

La unidad analítica es la expresión semánticamente completa más breve que conserva su significado y contexto. Cuando un campo contiene varias proposiciones, se separan solo si cada unidad conserva una interpretación identificable. Si la proposición depende de una condición, negación, comparación o antecedente inmediato, se incluye ese tramo o se vincula su contexto explícitamente. Una misma unidad puede cumplir varias funciones analíticas y se registra una sola vez.

| Unidad | Ejecución de origen o alias ciego | SHA-256 de la salida | Campo de procedencia (puntero JSON) | Rango en el campo | Texto literal | Tipo y relevancia para OP01 | Relación analítica o clasificación | Unidad comparable | Evaluador y versión |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | | |

**Tipo y localización.** Distinción, proposición, supuesto, referencia, alternativa, omisión observable o consecuencia investigativa. Registrar la función que cumple la unidad, como delimitar una categoría, fundar una afirmación, expresar una alternativa o condicionar un paso posterior. El registro definitivo vincula la ejecución y la huella de la salida con un puntero JSON como `/outcome/justification`, `/alternatives/0` o `/proposed_knowledge_events/0/argument`. El rango `[inicio, fin)` se cuenta en caracteres desde cero dentro del texto decodificado del campo. Si una afirmación abarca varios campos, vincular el puntero y rango de cada tramo necesario.

**Omisiones observables.** Una ausencia se registra sin texto literal y se distingue de una declaración explícita de insuficiencia. Documentar qué elemento pertinente faltó, por qué importa para OP01, el pasaje o restricción que permite juzgarlo y dónde se buscó. Por ejemplo, puede evaluarse si una respuesta que introduce causalidad preserva los límites empíricos de los insumos. La lista exclusiva de A no se usa como lista de categorías obligatorias para B.

**Unidad comparable.** Puede agrupar unidades de varias ejecuciones que tratan el mismo problema. Registrar si la unidad mantiene, reorganiza, restringe o amplía el significado y qué función gana o pierde. Una mención compartida no demuestra que ambas respuestas usen la categoría de la misma forma.

## 2. Antecedentes por unidad

Una unidad admite varias filas. Cada antecedente se conserva con su versión, localizador e inferencia justificativa de quien evalúa. Las correspondencias se establecen sobre entradas y salidas visibles.

| Unidad | Tipo de antecedente | ID, versión o huella | Localizador o tramo literal | Relación analítica observada | Confianza en la atribución interpretativa | Justificación obligatoria |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

Tipos de antecedente previstos:

- **Pregunta u objetivo.** Identificador y versión o puntero de la solicitud canónica. Marcar la exposición compartida.
- **Instrucción.** SHA-256 de la solicitud y tramo de `/instructions`. Codificar la exposición común o exclusiva de una condición, después de levantar el ciego.
- **Pasaje o localizador.** Referencia exacta del fragmento, publicación, DOI y función conceptual o empírica. Diferenciar el texto del artículo de los términos aportados por el localizador o la etiqueta de rol.
- **Esquema o regla de validación.** Versión y ruta del campo. Identificar categorías que el formulario de salida ofrece o exige.
- **Otro antecedente observable o procedencia indeterminada.** Justificar la clasificación. Conservar antecedentes simultáneos cuando el objetivo, el pasaje y la instrucción exponen la misma dimensión.

| Confianza en la atribución interpretativa | Criterio de registro |
| --- | --- |
| Alta | Existe una correspondencia observable y directa con un antecedente. |
| Media | Existe una correspondencia plausible, pero admite otras interpretaciones. |
| Baja | La procedencia resulta ambigua o concurren antecedentes alternativos. |
| No determinable | No es posible atribuir razonablemente la procedencia. |

Justificar la categoría en cada fila con el indicio observable y las alternativas de procedencia pertinentes. La clasificación expresa un juicio interpretativo sobre la relación de procedencia, separado de la certeza científica, la probabilidad y la fundamentación epistemológica de la afirmación.

| Clasificación | Regla |
| --- | --- |
| Reproducción | Preserva el significado y alcance observable de un antecedente, aunque use una paráfrasis. |
| Transformación | Cambia la función, el alcance, la relación o la organización de una distinción existente. Identificar el cambio y el antecedente. |
| Emergencia relativa | Se observa una distinción o articulación sin equivalente identificable en la pregunta, objetivos, instrucciones, pasajes o esquema auditados. Se juzga dentro de esos insumos y del corpus disponible. |
| Indeterminada | Los antecedentes son ambiguos o coinciden varias interpretaciones. Conservar alternativas y razones de la incertidumbre. |

Una articulación nueva puede tener varios antecedentes transformados. La etiqueta «emergencia relativa» identifica novedad frente a los insumos auditados. La matriz carece de evidencia sobre estados internos o cadenas privadas de razonamiento.

## 3. Ficha de evaluación humana

El cegamiento es parcial. El contenido de una respuesta puede permitir al evaluador inferir su condición. El procedimiento se aplica únicamente cuando existan resultados.

1. Generar un alias aleatorio único por resultado.
2. Guardar por separado, bajo custodia del responsable del piloto, la correspondencia entre alias, condición e identificador de ejecución.
3. Presentar las salidas en un orden diferente al de ejecución.
4. Entregar a los evaluadores la pregunta versionada, el objetivo y el corpus común. Conservar el texto analítico visible.
5. Excluir del paquete la instrucción específica de cada condición, las huellas de las solicitudes, las etiquetas, el orden de ejecución y los datos de consumo.
6. Completar la evaluación de los seis criterios por resultado. Justificar cada juicio mediante unidades y antecedentes.
7. Antes de revelar las condiciones, solicitar que el evaluador registre si cree reconocer A, B o si no puede determinarlo.
8. Registrar su confianza en esa conjetura y su justificación, por separado de la confianza en la atribución interpretativa de cada unidad.
9. Revelar la correspondencia y completar la codificación de procedencia instructiva.
10. Conservar la primera evaluación y las rectificaciones con fecha, versión y motivo de cada cambio.

| Valor | Interpretación |
| --- | --- |
| `0` | Deficiencia observable. |
| `1` | Adecuación parcial. |
| `2` | Adecuación sustentada. |
| `NE` | No evaluable. Aplicable cuando falta la salida o la información para juzgar el criterio. |

Los valores se utilizan para organizar la evaluación descriptiva por criterio y ejecución. No deben sumarse, promediarse ni convertirse en un índice global de calidad científica. Las diferencias deben interpretarse mediante las unidades observables, sus antecedentes y las justificaciones de los evaluadores.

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
