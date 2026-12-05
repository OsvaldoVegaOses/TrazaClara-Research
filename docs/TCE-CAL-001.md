# TCE-CAL-001 · Calibración del proveedor cognitivo

**Primera inferencia de calibración realizada el 5 de diciembre de 2026.** OP01 devolvió una salida válida con resultado `advance`, pendiente de revisión humana. La autorización excepcional quedó consumida. LRC-001-A permanece en NO-GO. La referencia local de partida es `1070c4224d400c233103c327c519952bcde640f6`. Las secciones 1–6 conservan la preparación previa. La sección 7 registra la ejecución.

## 1. Evidencia del despliegue

Lectura por Azure CLI del plano de administración. La suscripción activa respondió `Enabled` en `AzureCloud`. Se proyectaron únicamente los campos de configuración pertinentes.

| Campo de Azure | Valor observado |
| --- | --- |
| Grupo, cuenta y ubicación de la cuenta | `new`, `osvaldovegaoses-0940-resource`, `eastus` |
| Deployment, formato, modelo y versión | `gpt-6.2-sol`, `OpenAI`, `gpt-6.2-sol`, `2026-11-17` |
| Modalidad | `DataZoneStandard`, zona US, capacidad `10` |
| Límites de tasa del deployment | `10` solicitudes y `10000` tokens por período de `60` s |
| Estado y capacidad de API | `Succeeded`, `properties.capabilities.responses="true"` |
| Política de actualización | `properties.versionUpgradeOption=OnceNewDefaultVersionAvailable` |
| Otros campos consultados | `spilloverDeploymentName=null` y `dynamicThrottlingEnabled=null`. Se conserva el valor devuelto. |

Comandos reproducibles de solo lectura. [API de administración de despliegues](https://learn.microsoft.com/en-us/rest/api/aiservices/accountmanagement/deployments/get?view=rest-aiservices-accountmanagement-2024-10-01)

```powershell
az cognitiveservices account list --only-show-errors --query "[?name=='osvaldovegaoses-0940-resource'].{name:name,group:resourceGroup,location:location}" -o json
az cognitiveservices account deployment show --resource-group new --name osvaldovegaoses-0940-resource --deployment-name gpt-6.2-sol --only-show-errors --query "{deployment:name,model:properties.model,sku:sku.name,capacity:sku.capacity,upgrade:properties.versionUpgradeOption,state:properties.provisioningState,limits:properties.rateLimits,responses:properties.capabilities.responses}" -o json
```

La versión configurada se acredita directamente, en el instante de lectura, mediante `properties.model.name` y `properties.model.version`. La política permite que Azure actualice el deployment al publicarse una nueva versión predeterminada. Antes de enviar OP01, repetir la lectura y suspender si cambia un dato de la ficha. Después de la respuesta, repetirla y cotejar `model`, los identificadores de la llamada y, cuando Azure los proporcione, `etag`, `systemData.lastModifiedAt` y el historial de cambios pertinente. [Política de versiones de Azure](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/working-with-models) · [Referencia de Azure Responses](https://learn.microsoft.com/en-us/rest/api/microsoft-foundry/azureopenai/responses)

| Acreditación para una respuesta | Criterio |
| --- | --- |
| Directa | `model=gpt-6.2-sol-2026-11-17` en la respuesta correlacionada, o un registro oficial que vincule inequívocamente esa solicitud con la versión. El criterio ejecutable de E01 sigue exigiendo el modelo versionado en la respuesta. |
| Indirecta | Azure devuelve solo `gpt-6.2-sol`, pero las lecturas antes y después coinciden, los identificadores corresponden a la solicitud y la evidencia disponible no muestra cambios durante la ventana. La política automática deja una incertidumbre residual. La calibración puede registrar esta clasificación bajo revisión humana. |
| Indeterminada | Falta una lectura, la respuesta carece de identificación suficiente, las lecturas discrepan o hubo cambios alrededor de la llamada. Una versión explícita diferente es incompatibilidad con la versión autorizada. |

## 2. Matriz de incertidumbres técnicas

| Incertidumbre | Verificación y estado | Resolución o consecuencia |
| --- | --- | --- |
| Modelo configurado y modelo que genera | Configuración confirmada. Identificación por respuesta aún indeterminada. El transporte ordinario acepta el alias o la versión exacta. E01 exige la versión exacta. | Clasificar la evidencia por solicitud tras la calibración. Un alias no habilita E01. |
| Conteo previo en el deployment | La referencia pública de Azure Responses consultada no documenta `POST /responses/input_tokens` ni un parámetro de tope de entrada de 6.000 tokens. Documenta el uso devuelto. OpenAI directo documenta su propio endpoint, cuya aplicabilidad a Azure sigue sin comprobarse. | Solicitar evidencia de un método válido para este deployment y API. El endpoint de otro proveedor queda fuera del destino de la ficha. [Referencia Azure Responses](https://learn.microsoft.com/en-us/rest/api/microsoft-foundry/azureopenai/responses) · [Conteo en OpenAI directo](https://developers.openai.com/api/reference/resources/responses/subresources/input_tokens/methods/count) |
| Tokenizador local y entrada completa | El entorno carece de `tiktoken`, `tokenizers`, `transformers` y `sentencepiece`. El mapa oficial de `tiktoken` consultado no incluye GPT-6.2 Sol. Tampoco se encontró una especificación de cómo reproducir el empaquetado de Azure de instrucciones, entrada y esquema. | Mantener el conteo previo como desconocido. Aceptar una futura estimación como cota solo con evidencia de compatibilidad y del tratamiento de los componentes del envío. [Mapa de modelos de tiktoken](https://github.com/openai/tiktoken/blob/main/tiktoken/model.py) |
| Medida local histórica | El candidato ocupa `5737` bytes UTF-8. El cálculo `bytes + 256` da `5993` bytes en el transporte ordinario, cuyo campo histórico lo llama cota de tokens. La cuota ARM mide tasa y carece de valor probatorio para el conteo previo de este cuerpo. | Usar ese cálculo solo como control de tamaño. Mantener 6.000 tokens como criterio de aceptación. El riesgo residual es recibir y posiblemente pagar un uso superior antes de detectarlo. [Cuota de Azure OpenAI](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/quota) |
| Parámetros, formato, latencia y facturación efectiva | Responses está habilitado administrativamente. No hay observación de una respuesta de este deployment al cuerpo exacto. | Verificar `service_tier`, forma estricta y uso, incluso en respuestas incompletas. Medir latencia de envío a recepción sobre un reloj monotónico. |
| Precio y medidores de la cuenta | Tarifa pública comprobada. Perfil MCA activo en USD. Medidores contractuales y precio efectivo sin acreditar. | Obtener hoja aplicable y conciliar contra el uso real. La alternativa excepcional requiere una decisión explícita y conserva el riesgo económico. |

Una calibración supervisada puede observar `usage.input_tokens` de este cuerpo y comparar el dato con una estimación futura. Esa única observación no acredita un método previo, una cota prospectiva ni la entrada de B. El máximo `max_output_tokens=4000` cubre la salida incluyendo el razonamiento. Se conserva la cota de 6.000 de entrada como criterio de aceptación y se pone en revisión técnica cualquier exceso. [Tokens de razonamiento y tope de salida](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning#control-costs)

## 3. Verificación tarifaria

Los medidores de consumo esperados son **entrada ordinaria** y **salida, incluido el razonamiento**, para GPT-6.2 Sol Data Zone Standard US, contexto corto. Los medidores de lectura en caché y escritura de caché de 30 min o 12 h son categorías separadas. El cuerpo fija caché explícita sin marcadores, de modo que se esperan cero lecturas y escrituras. Si aparecen, conservar el dato y revisar la cotización. El catálogo también publica un tramo de contexto largo con precios distintos. [Tarifa pública de Foundry](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/gpt-6-2-astra-and-gpt-6-2-sol-now-generally-available-in-microsoft-foundry/4574122) · [Caché explícita en Azure](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/prompt-caching#configure-prompt-cache-breakpoints)

| Dato | Estado y procedencia |
| --- | --- |
| Tarifa pública | **USD 2,20 por millón de tokens de entrada y USD 11,00 por millón de salida**, contexto corto US, consultada el 5 de diciembre de 2026 UTC. |
| Tarifa contractual | **Desconocida.** Azure Billing confirmó un perfil MCA activo en USD. La lectura de hoja antigua por suscripción devolvió HTTP 404 con la versión solicitada. La revisión anterior del ZIP del perfil recorrió 39 archivos JSON sin identificar los medidores esperados. `meterId`, `unitOfMeasure` y `unitPrice` aplicables siguen pendientes de confirmación. |
| Costo estimado | **USD 0,0572** a tarifa pública, condicionado a 6.000 tokens de entrada y 4.000 de salida. La diferencia aritmética respecto de USD 0,10 es USD 0,0428. Ninguna de estas cifras controla el cargo del proveedor. |
| Uso y costo observados | Pendientes. El recibo aportará uso. El importe informado por el proveedor se conservará si lo hay. Un cálculo por tokens y tarifa se identificará según su fuente, contractual o de referencia. |
| Costo conciliado | Pendiente. Corresponde a los detalles de consumo y facturación identificados de forma verificable tras una llamada. |

La consulta minorista inicial devolvió HTTP 429. La búsqueda pública por `6.2 Sol` en `skuName` devolvió cero filas. La búsqueda ampliada por `6.2` en `skuName` o `meterName`, con `priceType=Consumption`, recorrió dos páginas de 1.000 y 800 filas sin localizar un `skuName` con «Sol» y «Zone». El resultado documenta el alcance de la consulta y deja pendientes los identificadores de medidor. Sus precios son minoristas. [API de precios minoristas de Azure](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)

### Vía ordinaria

Obtener para el perfil MCA y período de uso las filas de consumo de entrada y salida, normalizar la unidad a USD por millón de tokens y confirmar vigencia, producto, tramo, SKU US y región del medidor. Conservar `meterId`, `productOrderName`, `meterName`, `unitOfMeasure`, `unitPrice`, moneda y vigencia. Si la hoja ofrece filas genéricas o sin correspondencia verificable, solicitar el mapeo oficial al responsable de facturación o a Microsoft. Conciliar después con recurso, fecha y medidores de Cost Management usando `effectivePrice`, cantidad y costo en USD. Si hay otro tráfico en el mismo recurso sin identificación por solicitud, etiquetar como agregado y dejar el costo individual sin conciliar. [Hoja de precios MCA](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/mca-understand-pricesheet) · [Identificación de medidores MCA](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/migrate-cost-management-api) · [Esquema de consumo MCA](https://learn.microsoft.com/en-us/azure/cost-management-billing/dataset-schema/cost-usage-details-mca)

### Alternativa excepcional para una sola calibración

Se propone una decisión independiente y escrita, ligada al cuerpo de la ficha, para reconocer el estimado público de USD 0,0572 como referencia y el tope de USD 0,10 como presupuesto propuesto. La excepción debe indicar si el investigador acepta el riesgo residual de cobro sin tarifa contractual y la verificación de tokens solo después del envío. El proveedor puede cobrar por una respuesta incompleta o técnicamente rechazada. El número de intentos se fija en uno y el de reintentos en cero.

El control de TrazaClara compara una cotización contra el presupuesto y valida el uso después de la respuesta. Carece de un mecanismo de Azure que imponga el tope monetario por solicitud. Si USD 0,10 es un límite estricto de exposición, se requiere una cota previa de costo sustentada y compatible con el límite de entrada, o se mantiene NO-GO. El transporte ordinario vigente exige tarifa comprobada. Adoptar la excepción requeriría aprobar primero un tratamiento explícito y acotado a esta calibración. La tarifa pública queda como referencia de estimación y los controles de E01 permanecen vigentes.

## 4. Ficha de autorización propuesta

| Campo | Valor propuesto |
| --- | --- |
| Proyecto y operación | `piloto-futuro-restringido`, OP01 v1, AU1, por la ruta ordinaria de VEE-002. |
| Ciclo y plan de referencia | `f8283e725656483cb3261875ae52ddf6` v6 `awaiting_analysis`, plan v2 y constitución v1. Una futura aprobación de presupuesto a través de la ruta ordinaria requiere revalidar el plan ligado a la nueva versión de constitución y comprobar que el cuerpo sigue idéntico. |
| Deployment autorizado propuesto | `osvaldovegaoses-0940-resource/gpt-6.2-sol`, modelo `gpt-6.2-sol` versión `2026-11-17`, East US, Data Zone Standard US, Azure Responses v1, `service_tier=default`. |
| Solicitud exacta | Archivo histórico `solicitud-op01-azure-v2.json`. La ruta ordinaria lo reprodujo en una copia temporal de VEE-002 y coincide byte por byte con el cuerpo A archivado. Ambos tienen **SHA-256 `ce018c7071c5bff1e06414fc2dc4fcaee2eead98f57f9dca3529fdb0c3b14638`** y 5.737 bytes. La coincidencia del cuerpo no transfiere el permiso de un ámbito a otro. |
| Contexto transmisible | Pregunta `462418dedf1448469ad5ad3f02f0b31b` v1, objetivo del candidato, dos pasajes públicos consultados con versiones y localizadores, y las instrucciones y el esquema ya presentes en el cuerpo exacto. [Cuerpo íntegro](experiments/LRC-001-A/condicion-a.json) · [Contexto y localizadores](TCE-002_PRE_GO.md#integridad-documental) |
| Parámetros y límites | Razonamiento medio, entrada con criterio de aceptación de 6.000 tokens, máximo de salida de 4.000, caché explícita sin marcadores, JSON estricto, sin herramientas, truncamiento deshabilitado, `store=false` y `background=false`. Una llamada, cero reintentos, tiempo máximo de E/S de 180 s. **USD 0,10** de presupuesto propuesto. |
| Estado de la autorización previa | Registro condicional del `2026-12-04T23:23:01Z` ligado a la misma huella y sujeto a tarifa efectiva. Al revisar, su fecha máxima `2026-12-05T23:23:01Z` aún no había llegado. La condición tarifaria sigue insatisfecha. No consta un permiso operativo emitido y la constitución v1 sigue sin presupuesto monetario real. |
| Nueva decisión requerida | Indicar responsable, modalidad ordinaria o excepcional, huella, versión, contexto, moneda, presupuesto, una sola llamada, cero reintentos y vigencia UTC. Cualquier excepción, cambio material o aprobación posterior al vencimiento requiere una nueva decisión. En vía ordinaria, limitar la nueva ventana a los vencimientos del permiso, evidencia y tarifa. |

**Texto para decidir una vez cerradas las condiciones.** «Autorizo una única calibración OP01 desde VEE-002, fuera de LRC-001-A, para la huella y el deployment de esta ficha, con presupuesto de USD 0,10, cero reintentos y vigencia hasta [fecha y hora UTC]. Elijo [vía ordinaria / excepción]. Para la vía excepcional, dejo constancia de mi decisión sobre el riesgo tarifario y de tokens y del límite de exposición que debe poder garantizarse». La ficha conserva el estado pendiente.

## 5. Registro previsto y decisión posterior

Antes de una llamada autorizada, comprobar que el registro de calibración pueda conservar los datos siguientes sin modificar la solicitud.

1. Guardar los bytes de la solicitud y su huella, plan, versiones del contexto, autorización, cotización y lecturas de Azure antes y después de la llamada.
2. Registrar latencia, hora de envío y recepción, correlación local, identificador de solicitud de Azure, identificador de respuesta, campo `model`, versión acreditable y nivel de servicio. Conservar la salida estructurada original y el objeto `usage` junto con los datos normalizados. Preservar la procedencia de cada valor y la decisión de revisión humana.
3. Guardar por separado costo estimado, uso observado, costo informado o calculado con su tarifa, y costo conciliado. Una interrupción conserva los datos disponibles, incluida la reserva, y queda sin reintento automático.
4. Clasificar como **incompatibilidad técnica** cualquier discrepancia de modelo, estructura, parámetros, recibo o límites. Registrar una **abstención cognitiva** cuando la salida válida justifique insuficiencia, necesidad de otra operación o ausencia de cambio. Una **propuesta científicamente evaluable** exige validación técnica y control humano. El contraste y la decisión científica de VEE-002 son pasos posteriores.

La ruta ordinaria conserva cuerpo, huella, recibo normalizado y propuesta validada, con identificadores del proveedor cuando llegan. La calibración incorporó captura acotada de latencia, uso original y salida observable previa a la normalización. La sección 7 registra el resultado.

Tras una calibración, cotejar el recibo con E01 por separado. La versión directa puede sustentar el control de versión para esa llamada. El alias, aun acompañado de lecturas coincidentes, requiere revisión metodológica para cualquier cambio futuro del criterio experimental. Una medición posterior de A no demuestra una cota de entrada previa para A ni B. La tarifa y conciliación deben verificarse para el piloto antes de autorizar sus seis lugares. Cualquier reformulación se registra prospectivamente y se somete a decisión humana.

## 6. Verificación local y preservación

La previsualización ordinaria se regeneró en una copia temporal y confirmó los mismos bytes y SHA-256. El intento local de autorizar sin permiso fue rechazado con 403 antes de enviar. La preparación inicial validó 56 pruebas Python. Los cuerpos A y B, el manifiesto v2, la matriz y el orden B–A, A–B, B–A conservan su estado. El historial original de VEE-002 mantiene v4 `abstained` y v5 `awaiting_analysis`. La copia histórica de revisión conserva esos estados y v6 `awaiting_analysis`. Ambas bases históricas se consultaron en solo lectura y conservan sus huellas. La observación se guardó en una copia operativa propia. La comparación con Git confirmó la integridad de E01.

## 7. Observación empírica autorizada

### Autorización y procedencia

La autorización explícita de esta sesión se registró el `2026-12-05T04:11:52Z` con vigencia máxima hasta `2026-12-06T04:11:52Z`, permiso `tce-cal001-20261205-041152z`, un solo uso y cero reintentos. El investigador aceptó la incertidumbre por tarifa contractual y conteo previo desconocidos y autorizó una reserva nominal de USD 0,10. El permiso quedó ligado exclusivamente a OP01, VEE-002, plan v3 y huella `ce018c7071c5bff1e06414fc2dc4fcaee2eead98f57f9dca3529fdb0c3b14638`. Se conservó el cuerpo congelado, de 5.737 bytes, y un límite de salida de 4.000 tokens. El conteo previo de entrada quedó nulo.

La ejecución pasó por la constitución AU1 v2, el plan adaptativo v3, el motor cognitivo, `GuardedProvider` y la reserva de TrazaClara. La copia original y la de revisión histórica quedaron intactas. La copia operativa añadió v7 para revalidar, v8 para encolar y v9 `awaiting_human_review` para registrar el resultado. La tarea conserva tres versiones, un intento y una sola reserva. Los registros de KnowledgeEvent coinciden con los de la base histórica.

### Resultado técnico y uso

| Dato | Resultado observado |
| --- | --- |
| Identidad de reserva y ejecución | `8956a158ced84898bb208dd91acba83b` |
| Reserva, envío y recepción en UTC | `13:32:31.850995`, `13:32:46.344941`, `13:33:08.836319` del 5 de diciembre de 2026 |
| Lecturas ARM anterior y posterior | `13:32:46.334879Z` y `13:33:18.207571Z`. Mismo deployment, región, modalidad, versión configurada, política y ETag. |
| Despliegue efectivo observado en ARM | `gpt-6.2-sol`, versión configurada `2026-11-17`, East US, `DataZoneStandard`, 10.000 TPM, ETag `ada0643d-e8fb-4567-ad3a-4c869bb15d60`. Se mantuvo la actualización automática. |
| HTTP y latencia | **200**, `status=completed`, `service_tier=default`, 22.500 ms medidos localmente |
| Identificadores de Azure | Solicitud `2e6eb3ae-d817-47a7-881b-2ac2145635aa`. Respuesta `resp_0ba9e2ac3059b51a016b14127fa238819588368f70199b7c5e`. |
| Modelo devuelto | `gpt-6.2-sol`, únicamente el alias. Acreditación **indirecta** de la versión configurada mediante las lecturas coincidentes. El campo de versión devuelta quedó nulo. |
| Uso informado | **1.183** tokens de entrada, **1.856** de salida, **3.039** totales. Azure informó cero tokens de razonamiento, lectura de caché y escritura de caché. |
| Costo | **USD 0,0572** estimados para los límites de la ficha. **USD 0,023019** calculados a tarifa pública sobre el uso informado. Tarifa contractual, cargo observado y costo conciliado siguen nulos. |
| Validaciones | Huella autorizada, identidad y vigencia, despliegue, esquema, referencias, consumo y límite nominal de referencia comprobados. Clasificación `valid_cognitive_output`, procedencia `external_provider`. |
| Huellas de la respuesta | Cuerpo HTTP de 20.047 bytes, SHA-256 `64af37d65715dd4486e521b95bb17616b4254fcf2b2861a7d57820298d3c8093`. Texto de salida del asistente, SHA-256 `2507cf42bd9c21e3778638795e7f925f51ce816ce92e8918b9a075e463a5fdff`. |

El registro SQLite local `tce-cal001-observation.sqlite3` conserva en `tasks` v3 la solicitud exacta, las lecturas y `calibration_evidence` v1. El objeto incluye el uso original, el recibo normalizado, el contenido observable del asistente y el JSON analítico. La reserva registra el commit de partida y las huellas de los archivos efectivos, incluidas las modificaciones locales. Esta base está excluida por `.gitignore` y no se incluye en la publicación. Tras guardar la respuesta, la consola de Windows falló al imprimir un signo menos Unicode. La lectura SQLite confirmó el cierre y recuperó la salida. No se repitió la llamada.

La conciliación queda pendiente de la disponibilidad de filas de facturación atribuibles a la solicitud. Microsoft indica que los datos MCA suelen publicarse en 8–24 horas. La reserva nominal no se registra como cargo. [Disponibilidad de datos de Cost Management](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/understand-cost-mgt-data)

### Lectura sociológica preliminar

La salida `advance` propone una subpregunta sobre el diseño de las transferencias y conserva la pregunta amplia sobre las funciones sociales del Estado. Distingue aspiraciones, expectativas, oportunidades efectivas y alcance temporal de los planes. Registró tres objetos propuestos, un AV01, tres alternativas y tres incertidumbres. Su contenido íntegro queda en el registro. La siguiente exportación conserva los valores del JSON recibido con formato legible. [Salida OP01](TCE-CAL-001-OP01.json)

| Aspecto | Lectura de la salida frente al cuerpo autorizado |
| --- | --- |
| Fidelidad a los pasajes | Separa las características hipotéticas del programa del metaanálisis. Conserva el efecto agrupado −0,102, el intervalo informado y la heterogeneidad I² = 50,11 %. Limita el hallazgo a síntomas de depresión y ansiedad. |
| Problematización y categorías | Reproduce las ocho categorías de la instrucción y les asigna funciones distintas. Delimita las transferencias como instrumento de protección social, y lo deseado, lo esperado, lo realizable y el plazo de planificación como dimensiones analíticas. |
| Transformación y emergencia relativa | Introduce una trayectoria ilustrativa de estudios hasta la graduación y articula dos vías hipotéticas de previsibilidad. Son aportes relativos al contexto observado. La única condición ejecutada impide estimar el efecto de la instrucción o sostener originalidad general. |
| Supuestos y alternativas | La hipótesis supone acceso a los pagos y que su regularidad se traduzca en previsibilidad. Considera vías a través del malestar y de la capacidad de financiar compromisos, y admite cambios en una dimensión sin cambios en las demás. |
| Contraevidencia y omisiones | El arreglo de contraevidencia está vacío. La heterogeneidad se usa como límite y se menciona la medición posterior a la intervención. Queda pendiente contrastar variantes institucionales y evidencia longitudinal pertinente. |
| Consecuencia de investigación | Evaluar si la subpregunta y los indicadores separados permiten distinguir vías materiales y de salud mental. La propuesta queda disponible para decisión humana. |

### Bloqueos posteriores y decisión humana

- **Versión de modelo para E01.** El alias observado no satisface su criterio de respuesta versionada. La comprobación administrativa respalda una atribución indirecta para esta calibración. Corresponde obtener una acreditación oficial de la versión por solicitud o someter cualquier cambio del criterio a decisión metodológica prospectiva.
- **Entrada y facturación para E01.** Los 1.183 tokens son una observación posterior sobre A. Sigue pendiente un método previo verificable para ambos cuerpos. La tarifa contractual y la conciliación permanecen pendientes de evidencia de facturación.
- **Revisión de VEE-002.** La calibración produjo una propuesta evaluable. El investigador debe decidir el alcance de la subpregunta, si procede el AV01 y qué evidencia se requiere para contrastar las vías. La ejecución queda fuera de las seis repeticiones de LRC-001-A.

La suite final aprobó **63 pruebas Python**, incluidas siete de calibración con transporte de prueba. También se verificó sintaxis JavaScript y la integridad de las cargas, los artefactos de E01 y las bases históricas.
