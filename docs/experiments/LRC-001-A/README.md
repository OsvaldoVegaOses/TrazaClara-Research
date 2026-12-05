# LRC-001-A v0.1 · Diseño reproducible

**Fase de diseño.** Se prepararon dos cuerpos de solicitud sin configurar un proveedor ni iniciar ejecuciones. OP01 conserva el estado NO-GO. La condición A archiva una copia exacta de su solicitud de referencia. La autorización de VEE-002 corresponde a esa operación puntual y las seis repeticiones experimentales requieren autorizaciones propias. [Protocolo íntegro](../../contracts/LRC-001-A.md) · [Ficha de OP01](../../TCE-002_PRE_GO.md)

**Pregunta experimental.** ¿Qué cambia en las distinciones, la selección de antecedentes y la fundamentación sociológica de OP01 al sustituir su enumeración de categorías por una instrucción abierta que pide identificar dimensiones desde los mismos insumos?

## Línea base y condiciones constantes

La inspección leyó la copia local de VEE-002 y recreó la previsualización a partir de su candidato de plan. El cuerpo resultante coincidió byte por byte con la solicitud de referencia. La procedencia es el repositorio en `59ea8e23aad25aa29770dca2d849b0fa4c1326e4`, proyecto `piloto-futuro-restringido`, ciclo `f8283e725656483cb3261875ae52ddf6` v6, plan v2 y constitución AU1 v1. La versión v4 conserva la abstención. Se mantienen el archivo original, la autorización y los registros históricos. [Manifiesto experimental](experimento.json)

| Factor | Valor fijo y procedencia |
| --- | --- |
| Operación y observación | Problematización OP01 v1 en ambos cuerpos. OP18 v1 enmarca la observación de las operaciones. |
| Pregunta | `462418dedf1448469ad5ad3f02f0b31b` v1. «¿Cómo transforma la reconfiguración de las funciones sociales del Estado las condiciones materiales, subjetivas y temporales mediante las cuales las personas construyen sus proyectos de vida y sus expectativas de futuro?» |
| Objetivo | «Delimitar la pregunta central y evaluar si los mecanismos sobre transferencias, salud mental y oportunidades exigen distinguir aspiraciones, expectativas y horizonte vital.» |
| Corpus y orden | Pregunta seguida del pasaje conceptual y luego el pasaje empírico del cuadro inferior. Los dos documentos capturados son los candidatos admitidos por el perfil TCE-002. Se seleccionó un pasaje consultado por publicación. El cuerpo contiene esos pasajes y sus referencias, con los documentos completos fuera del alcance de transmisión. |
| Instrucciones | A conserva `TCE-002.1`. B deriva de `TCE-002.1` en LRC-001-A v0.1. La diferencia es la oración mostrada abajo. Se conservan las instrucciones sobre supuestos, mecanismos, alternativas, límites, separación de tipos de evidencia, cautela causal, referencias exactas, abstención, AV01 y revisión humana. |
| Modelo y destino | Azure OpenAI Responses v1. Despliegue y valor de `model` `gpt-6.2-sol`, versión auditada `2026-11-17`, `DataZoneStandard` US en East US. La versión del despliegue fue verificada en TCE-002. En una ejecución futura deberá comprobarse antes de consumir cada permiso. |
| Parámetros | Razonamiento medio, 4.000 tokens de salida con razonamiento incluido, procesamiento `default`, truncamiento deshabilitado, caché explícita sin marcadores, sin herramientas, almacenamiento de respuesta ni ejecución en segundo plano. Sin historial del proveedor ni reutilización de una respuesta anterior. |
| Límites | 6.000 tokens de entrada y 4.000 de salida por repetición, 180 segundos de timeout de E/S, una llamada independiente y cero reintentos automáticos. La cotización nominal conserva los mismos límites para ambas condiciones. |
| Esquema | JSON estricto `tce002_op01`. SHA-256 canónico del esquema `66e32f91a580c5cac8e6e84526e4077db06a13c0579dba60bd0211e4cfbf1ce7`. El JSON de entrada anidado coincide en ambas solicitudes y su huella es `9d4828f5850f3a9392b3d10229ea666ab756c18a9880e92ee23b0e75e0522d88`. |
| Selección y validación | El ciclo selecciona la pregunta versionada y verifica pasajes consultados. El perfil TCE-002 limita el proyecto, OP01 y las dos publicaciones abiertas admitidas. La validación coteja huella, permisos, versiones, esquema, referencias, procedencia y forma de avance o abstención. La evaluación de ambas condiciones usa la misma matriz v0.1. |

| Orden en el cuerpo | Pasaje versionado y fuente | Función en OP01 |
| --- | --- | --- |
| 1, después de la pregunta | `306219f91339465bb239f74737528af1` v2, documento `3b4b78f14a3245bdb0223ac63c20983a` v1, Evans-Lacko y otros, `PMC10579689.1`, subsección «Cash transfer programme characteristics», párr. 1. [DOI 10.1017/gmh.2023.4](https://doi.org/10.1017/gmh.2023.4) | Marco conceptual de mecanismos hipotéticos de programas de transferencias. |
| 2 | `1b0c2733274b4a2f92d43f78c933fcad` v2, documento `0a1c38b287344a5a9802e959f6e98fe4` v1, Wollburg, Steinert, Reeves y Nye, `PMC9946251.1`, sección 3, depresión y ansiedad posintervención, párr. de Fig. 3. [DOI 10.1371/journal.pone.0281283](https://doi.org/10.1371/journal.pone.0281283) | Resultado empírico de alcance limitado a depresión y ansiedad. |

Se conservó la consulta humana y la atribución documental de los dos pasajes. El texto archivado en SQLite registra ambas publicaciones con licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). La preparación reutiliza los extractos exactos ya versionados y conserva los localizadores.

## Previsualizaciones y diferencia exacta

| Condición | Cuerpo canónico UTF-8 | SHA-256 | Bytes | Cota local de entrada |
| --- | --- | --- | ---: | ---: |
| A · Problematización orientada | [condicion-a.json](condicion-a.json) | `ce018c7071c5bff1e06414fc2dc4fcaee2eead98f57f9dca3529fdb0c3b14638` | 5.737 | 5.993 |
| B · Problematización abierta | [condicion-b.json](condicion-b.json) | `f16f82c42a98e4686f9fe0bc3507da9dd50e7b3394e9ba0005062c4c8a5edeef` | 5.711 | 5.967 |

El único campo distinto es `/instructions`, con una sustitución que comienza en el carácter 30 y el byte UTF-8 31 del valor decodificado, ambos contados desde cero. La sustitución comprende «Distingue...» hasta el punto final de la frase enumerativa. El resto del campo coincide. [Diferencia verificable](diferencia-instruccion.json)

```diff
- Distingue protección social, transferencias, condiciones materiales, salud mental, aspiraciones, expectativas, oportunidades efectivas y horizonte vital.
+ Identifica y distingue las dimensiones analíticamente pertinentes del problema investigado a partir de los insumos disponibles.
```

El cuerpo A es idéntico a la solicitud de OP01. El generador verifica contra la huella fijada, escribe los cuerpos sin salto final y rechaza sobrescribir archivos con bytes distintos. Para reproducirlos desde el artefacto archivado, ejecutar desde la raíz:

```powershell
python -B docs/experiments/LRC-001-A/previsualizar.py docs/experiments/LRC-001-A/condicion-a.json
```

El generador también acepta la solicitud original `%TEMP%/trazaclara-tce002-preview-gl6bf7oq/solicitud-op01-azure-v2.json` como línea base. La cota de entrada se calcula localmente como bytes UTF-8 más 256. El consumo efectivo quedará por medir.

## Exposición categorial común

| Campo compartido | Exposición observable |
| --- | --- |
| Pregunta | Condiciones materiales, dimensiones subjetivas y temporales, funciones sociales del Estado, proyectos de vida y expectativas de futuro. |
| Objetivo | Transferencias, salud mental, oportunidades, aspiraciones, expectativas y horizonte vital. «Oportunidades» permanece aun cuando no se enumera la frase «oportunidades efectivas» en B. |
| Resto de las instrucciones | Se menciona horizonte vital en la cautela causal. Se exige distinguir marco conceptual y hallazgos empíricos, examinar mecanismos, límites y alternativas y justificar con versiones autorizadas. |
| Pasajes y localizadores | La evidencia transmitida trata programas de transferencias, salud mental juvenil, depresión y ansiedad. El localizador conceptual menciona `life chances`. |
| Esquema y validación | Los estados de resultado, propuestas, contraevidencia, alternativas, incertidumbres y limitaciones predisponen las formas en que puede expresarse la respuesta. |

B conserva categorías y supuestos en estos elementos comunes. «Protección social» y «oportunidades efectivas» dejan de aparecer literalmente. La pregunta sigue situando el problema en las funciones sociales del Estado, y el objetivo y el localizador conceptual evocan oportunidades y `life chances`. El efecto experimental se refiere a sustituir esa oración en este cuerpo, con su diferencia de redacción y longitud. La comparación debe interpretar el uso y la fundamentación de las categorías, además de su presencia.

## Registro y componentes reutilizables

[experimento.json](experimento.json) es el registro de diseño de `CognitiveExperiment` v1. Contiene el protocolo, la pregunta, H1–H6, el factor intervenido, los factores constantes, las solicitudes versionadas, los seis lugares planificados, las limitaciones y el presupuesto nominal. Los campos de ejecuciones, consumo observado, resultados y evaluaciones humanas se reservan para registros posteriores. La planilla humana se conserva en la [matriz de mediaciones](matriz-mediaciones.md).

| Colección | Datos mínimos por registro |
| --- | --- |
| `executions` | Lugar y condición, permiso de un solo uso, ID y versión de la tarea y del resultado, número de intento, huella enviada, fecha, procedencia, modelo devuelto, identificadores de Azure, estado y recibo de consumo y costo en su moneda. |
| `observed_results` | Referencia versionada a la ejecución, estado de OP01, referencia y huella de la salida, unidades de la matriz, incertidumbres y limitaciones observables. Registrar una abstención o fallo con su estado, aun cuando carezca de unidades analíticas. |
| `human_evaluations` | Alias ciego, versión de la matriz, evaluador, fecha, evaluación por criterio y unidades citadas. Registrar si se levantó el ciego, las discrepancias y las revisiones posteriores sin reemplazar la evaluación previa. |

El manifiesto vincula los registros por ID y versión. El recibo del proveedor y la salida original siguen en `tasks` y `runs`, para cotejar los datos sin rehacer registros operativos.

| Componente | Reutilización prevista |
| --- | --- |
| `operations.CATALOG` y `CognitiveEngine` | Trazar la versión de OP01, su contexto y el validador de salida. OP18 figura en el catálogo como Reflexividad y todavía carece de contrato ejecutable en `operations.CONTRACTS`. La observación experimental de esta fase queda como diseño. |
| `documents.py` y `Research.references` | Reutilizar pasajes consultados, versiones, localizadores, alcance documental y procedencia. El inventario se congela por cada condición. |
| `GuardedProvider`, `Grant` y `OpenAIResponses` | Reusar la huella canónica, la reserva monetaria, la autorización de un solo uso y el recibo. La variante B está previsualizada de forma local. El transporte vigente construye una instrucción fija, por lo que el piloto necesitará una selección gobernada de la instrucción versionada. |
| `ResearchOrchestrator`, `Adaptive` y `planning.py` | Reusar tareas, ejecuciones, idempotencia, límites y revisión. Guardar la correspondencia entre cada repetición, su permiso y su ejecución. El selector incluye el permiso en la identidad de la tarea externa y el adaptador rechaza repetir un permiso ya utilizado. |
| `epistemic.observe`, perfiles CE-004 y `review_queue` | Registrar perspectivas y fuentes de la observación humana, incertidumbres y decisiones. Un marco de segundo orden puede referir a una observación previa. Se conserva la procedencia efectiva de la ejecución y la matriz distingue análisis del resultado de acreditación científica. |
| `Research.audit`, `tasks` y `runs` | Referenciar reservas, idempotencia, consumo, recibos, resultado y revisión. Mantener en el manifiesto referencias versionadas, dejando el dato operativo en su registro de origen. |

### Incremento mínimo posterior

1. Vincular el manifiesto versionado al proyecto y conservar los dos cuerpos aprobados como previsualizaciones inmutables. Introducir una selección explícita de la instrucción experimental desde configuración gobernada y asociarla a `experimento`, `condición`, `repetición`, versión y huella. Conservar la instrucción productiva de OP01 en su ruta ordinaria. Probar el rechazo de huellas y contextos alternativos.
2. Reusar `Grant` y la reserva para cada lugar del piloto. Asignar seis permisos distintos aun cuando una condición tenga el mismo cuerpo en sus tres repeticiones. Mantener el presupuesto experimental aparte del permiso condicional ya registrado para VEE-002. El plan experimental necesita su propio ámbito operativo porque VEE-002 admite una tarea y el mismo ciclo rechaza repetir el candidato.
3. Asociar cada resultado validado al lugar planificado y preservar referencia de ejecución, intento, proveedor, modelo confirmado, consumo, costo, revisión y recibo. Registrar solo `external_provider` como observación de inferencia externa. Las simulaciones y pruebas de transporte sirven para comprobar el flujo. Para el piloto, mantener los resultados en el registro experimental y reservar las decisiones científicas a la revisión humana.
4. Reutilizar las observaciones y perfiles para anotar mediaciones y supuestos desde salidas observables. Habilitar el vínculo OP18 si en una fase posterior se define su contrato operativo. La implementación inicial puede conservar las anotaciones en el manifiesto y la matriz con referencias a registros existentes.

## Piloto y presupuesto nominal

Se proponen tres bloques pareados con el orden **A–B, B–A, A–B**, fijado antes de observar resultados. Esto distribuye el orden lo más equilibradamente que permiten tres bloques. Cada llamada será independiente, con identificador de solicitud y permiso propios, sin conversación previa, caché explícita sin marcadores y cero reintentos automáticos. Registrar hora, modelo devuelto, consumo y costo por lugar. Ante una interrupción incierta, suspender la repetición, registrar el estado original y escalar la reconciliación. Una nueva llamada requeriría decisión humana y otro permiso.

La tarifa pública de referencia ya registrada para Data Zone Standard US es **USD 2,20** por millón de tokens de entrada y **USD 11,00** por millón de salida. Con 6.000 y 4.000 tokens, el máximo nominal por repetición es **USD 0,0572**, por condición **USD 0,1716** y para seis repeticiones **USD 0,3432**. El razonamiento forma parte de la salida y se cuenta una vez. Son estimaciones a tarifa pública. Para habilitar el piloto faltan la tarifa efectiva, un presupuesto experimental aprobado y los seis permisos. [Fuente de la tarifa de referencia](../../TCE-002_HABILITACION.md#verificación-presupuestaria)

## Limitaciones y decisiones pendientes

- La comparación corresponde a una pregunta, un corpus y la versión fijada del modelo. Tres repeticiones por condición sirven para explorar variación y casos, con alcance descriptivo. Una discrepancia individual admite interpretaciones alternativas.
- La sustitución cambia el estímulo completo y su longitud. Las dos condiciones comparten exposición categorial y el esquema limita la expresión de los resultados. Las diferencias pueden involucrar relevancia y significado además de reproducción literal.
- Se propone evaluación humana primero con alias ciegos y después con acceso a las instrucciones para codificar procedencias. La condición puede inferirse por el contenido. Registrar disponibilidad de revisores y luego resolver desacuerdos con sus razones.
- Antes de ejecutar, decidir el ámbito presupuestario separado, validar la ruta controlada de B, reconfirmar el modelo y emitir cada permiso. La matriz se llena solo con resultados reales y revisados para el uso que corresponda.
