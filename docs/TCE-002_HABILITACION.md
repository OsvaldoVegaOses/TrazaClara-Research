# TCE-002 / VEE-002 · Informe de habilitación de OP01

**Estado al 4 de diciembre de 2026. Habilitación técnica verificada. NO-GO operativo.** Azure confirmó el ajuste de capacidad. Sigue pendiente verificar la tarifa efectiva para la cuenta o contar con una base de costo contractual verificable. El investigador debe adoptar la decisión final para este cuerpo exacto. Hay cero reservas externas, cero inferencias y ningún cargo de generación por esta preparación.

Se revisó la implementación local a partir de `59ea8e23aad25aa29770dca2d849b0fa4c1326e4`. El ajuste se limitó al plano de administración de Azure. [Implementación y procedencia](TCE-002_IMPLEMENTATION.md)

## Controles verificados

| Configuración | Antes · 22:16:21 UTC | Después · 22:16:25 UTC |
| --- | --- | --- |
| Recurso / despliegue | `osvaldovegaoses-0940-resource` / `gpt-6.2-sol` | Mismo recurso y despliegue |
| Modelo / versión / formato | `gpt-6.2-sol` / `2026-11-17` / `OpenAI` | Igual |
| Región del recurso / modalidad | East US / `DataZoneStandard` (US) | Igual |
| Estado / Responses API | `Succeeded` / habilitada | Igual |
| Capacidad asignada | 1 unidad | 10 unidades |
| Límite de tokens por minuto | 1.000 | 10.000 |
| Límite de solicitudes por minuto | 1 | 10 |
| Filtro de contenido y política de versión | `Microsoft.DefaultV2` / `OnceNewDefaultVersionAvailable` | Igual |
| Autenticación local / acceso de red pública | Habilitada / habilitado | Igual |

La cuota de la suscripción para `OpenAI.DataZoneStandard.gpt-6.2-sol` en East US era de 3.333 unidades, con 1 asignada y 3.332 libres. Se necesitaban 9 unidades adicionales. Azure recibió un solo `PATCH` con cuerpo `{"sku":{"name":"DataZoneStandard","capacity":10}}` y respondió HTTP 200. Identificador de solicitud `3b833284-e9a5-42b2-b081-36fc67754c39`. Identificador de correlación `7f3795ae-cb80-4f3c-87f2-7ccf7fc1d803`. La lectura posterior confirmó los límites y coincidieron el modelo, los demás campos de configuración del despliegue comprobados y los controles de cuenta comprobados, incluidos autenticación, identidad y red. Evidencia local en `%TEMP%/trazaclara-tce002-azure-evidence-_894ui38/capacidad.json`. [API de actualización de despliegues](https://learn.microsoft.com/en-us/rest/api/aiservices/accountmanagement/deployments/update?view=rest-aiservices-accountmanagement-2024-10-01)

El ajuste redistribuye cuota en la modalidad existente, de pago por tokens y procesamiento dentro de la zona US. No se compraron PTU ni reservas y el ajuste no incorporó compromisos fijos. El único cambio enviado fue la capacidad del SKU existente. No se hicieron operaciones de modificación de credenciales, permisos, filtros ni condiciones de procesamiento. [Modalidades y facturación de Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/foundry-models/concepts/deployment-types?view=foundry-classic)

## Verificación presupuestaria

| Concepto | Valor |
| --- | --- |
| Modelo / versión | `gpt-6.2-sol` / `2026-11-17` |
| SKU / región del recurso | Data Zone Standard (US) / East US |
| Procesamiento | `service_tier=default`, contexto corto |
| Moneda / unidad | USD por millón de tokens |
| Entrada pública | USD 2,20 |
| Salida pública | USD 11,00 |
| Razonamiento | Se factura como salida y comparte con el texto visible el máximo de 4.000. No se suma por separado. |
| Caché | Modo explícito sin marcadores. La documentación de Azure indica que esta configuración prescinde de lecturas y cargos por escritura de caché. |
| Máximo estimado a tarifa pública | `(6.000 × 2,20 + 4.000 × 11,00) / 1.000.000` = **USD 0,0572** |
| Tope de la decisión | **USD 0,10** por una ejecución. Margen frente a la estimación pública de USD 0,0428. |

La tabla oficial de Microsoft Foundry se publicó el 17 de noviembre de 2026 y se consultó el 4 de diciembre de 2026. La hoja del perfil Microsoft Customer Agreement se obtuvo en la verificación anterior, pero la extracción no identificó los medidores facturables de este modelo y modalidad. La cifra pública sirve para estimar. La tarifa contractual aplicable sigue sin verificarse y no se registró como tarifa efectiva en la aplicación. [Tarifa oficial de GPT-6.2 Sol](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/gpt-6-2-astra-and-gpt-6-2-sol-now-generally-available-in-microsoft-foundry/4574122) · [Facturación de razonamiento](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning) · [Caché explícita](https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/prompt-caching)

## Candidato definitivo

- **Ciclo y plan.** `f8283e725656483cb3261875ae52ddf6` v5, plan v1 del ciclo, constitución AU1 v1, operación OP01 v1. El plan permite una tarea de ciclo y hasta 30 de proyecto. OP01 no tiene dependencias registradas. OP05 sigue como alternativa del plan.
- **Pregunta v1.** «¿Cómo transforma la reconfiguración de las funciones sociales del Estado las condiciones materiales, subjetivas y temporales mediante las cuales las personas construyen sus proyectos de vida y sus expectativas de futuro?» Identificador `462418dedf1448469ad5ad3f02f0b31b`.
- **Objetivo exacto.** «Delimitar la pregunta central y evaluar si los mecanismos sobre transferencias, salud mental y oportunidades exigen distinguir aspiraciones, expectativas y horizonte vital.»
- **Cuerpo exacto.** `%TEMP%/trazaclara-tce002-preview-gl6bf7oq/solicitud-op01-azure.json`, 5.734 bytes UTF-8. Regenerar desde el plan de TrazaClara produjo los mismos bytes y SHA-256 `1bce35a0d75a74835a002acb8e05f2342698941dd2e140f26aef41d4c4804a25`. El JSON contiene las instrucciones, el contexto literal y el esquema completo que recibiría Azure.

| Orden | Pasaje confirmado | Localizador y función |
| --- | --- | --- |
| 1 | `306219f91339465bb239f74737528af1` v1, DOI `10.1017/gmh.2023.4`, `PMC10579689.1` | Sección sobre transferencias, salud mental juvenil y oportunidades, subsección «Cash transfer programme characteristics», primer párrafo. Características de la transferencia como mecanismos hipotéticos. [Artículo](https://doi.org/10.1017/gmh.2023.4) |
| 2 | `1b0c2733274b4a2f92d43f78c933fcad` v1, DOI `10.1371/journal.pone.0281283`, `PMC9946251.1` | Sección 3 «Results», depresión y ansiedad posintervención, párrafo asociado a la figura 3. Efecto combinado pequeño y heterogeneidad entre estudios. [Metaanálisis](https://doi.org/10.1371/journal.pone.0281283) |

El contexto transmisible es la pregunta, el objetivo, los dos fragmentos literales en ese orden, sus versiones, DOI y localizadores, y las instrucciones y el esquema de OP01. La aplicación proyecta ese contexto desde las referencias confirmadas. La base completa, el historial restante, los documentos completos, datos privados y credenciales quedan fuera del cuerpo. El inventario de esta solicitud contiene los dos documentos de referencia y ambos están seleccionados por pasaje.

**Parámetros del cuerpo.** `model=gpt-6.2-sol`, Responses v1, `reasoning.effort=medium`, `max_output_tokens=4000`, `service_tier=default`, `tool_choice=none`, arreglo de herramientas vacío, `background=false`, `store=false`, `truncation=disabled`, caché explícita sin marcadores y esquema JSON estricto `tce002_op01`. La cota local de entrada es **5.990** (5.734 bytes más margen de 256), por debajo del límite autorizado de 6.000. El conteo real del proveedor sigue pendiente. El máximo de preparación combinado es 10.000 tokens. La ejecución se limita a una llamada, cero reintentos y 180 segundos de timeout de E/S. [Referencia de Responses](https://learn.microsoft.com/en-us/azure/foundry/reference/rest/create-response)

## Evaluación, abstención y evidencia de implementación

1. Evaluar qué distinciones mejoran la pregunta. Separar mecanismos hipotéticos de resultados empíricos y separar depresión y ansiedad de aspiraciones, expectativas, oportunidades efectivas y horizonte vital. Las fuentes aportan un marco y un contraste acotado para OP01.
2. Exigir referencias a los IDs y versiones autorizados, justificaciones examinables, alternativas y limitaciones. Una consecuencia causal sobre el horizonte vital requiere evidencia adecuada al alcance de esa proposición.
3. Registrar `advance` con propuesta AV01 solo ante una transformación justificada. Admitir `no_substantive_change`, `insufficient_evidence`, `needs_another_operation` o `insufficient_categories`. Toda propuesta y todo resultado siguen sujetos a revisión humana.
4. Si el proveedor devuelve un modelo o nivel de servicio incompatible, uso sin validar, salida incompleta o referencias ajenas, conservar la traza disponible, pasar a revisión y evitar reenvíos automáticos. No usar la comprobación de transporte como resultado científico.

En la base local se conservaron VEE-002 v4 `abstained` y v5 `awaiting_analysis`, el plan v1 y los tres eventos que ya existían. La lectura posterior confirmó cero nuevas reservas externas y cero ejecuciones externas. Pasaron 46 pruebas Python, las dos comprobaciones JavaScript y el recorrido Chromium. Las pruebas verifican que una respuesta local de transporte queda fuera de la acreditación científica y no satisface dependencias. El incremento solo documenta TCE-003 y conserva su propuesta. [Continuidad VEE-002](contracts/VEE-002.md#preparación-de-op01-con-tce-002)

## Pendientes, riesgos residuales y decisión humana

- Confirmar un límite económico aplicable al perfil del despliegue. Contrastarlo con USD 0,10 antes de registrar tarifa, presupuesto y permiso en el sistema. El máximo público de USD 0,0572 sigue siendo una estimación.
- Confirmar por lectura de metadatos, antes de cualquier GO, que se mantiene la versión `2026-11-17`. La política automática de versión del despliegue sigue activa. El contrato de respuesta real, el consumo y los identificadores del primer resultado siguen pendientes.
- Los localizadores del JSON aprobado contienen signos `?` literales donde el texto legible usa «párr.» y «§3». Los DOI, las versiones, los pasajes y su orden coinciden. Se preservaron los bytes aprobados. Cualquier corrección del JSON produce una nueva huella para revisión.
- La decisión humana final debe identificar explícitamente la huella, la única llamada, el contexto y el tope de USD 0,10. Si se modifica el cuerpo o cambia el modelo autorizado, volver a previsualizar y revisar. En esta preparación no se creó permiso activo ni reserva externa.

La habilitación de cuota y las pruebas locales dejan listo el candidato para decisión. VEE-002 continúa abierto hasta contar con el análisis, el contraste y una decisión científica humana. La línea base experimental LRC-001 seguirá pendiente hasta la primera inferencia externa.
