# TCE-002 · Implementación y verificación local

Base de partida `dc76d9f608531df27c98468f3ec61f46be83002a`. [Mandato original](TCE-002.md)

## Proveedor y presupuesto

El 4 de diciembre de 2026 se desplegó desde Azure `gpt-6.2-sol` versión `2026-11-17` en `osvaldovegaoses-0940-resource`, región East US, con `DataZoneStandard` y capacidad 1. Azure confirmó `Succeeded` y soporte para Responses API. El endpoint de cuenta es `https://osvaldovegaoses-0940-resource.cognitiveservices.azure.com/`. No se recuperó ni almacenó la clave y no se hizo una llamada de inferencia.

El adaptador usa Azure OpenAI Responses, el deployment `gpt-6.2-sol`, OP01, AU1, razonamiento medio, hasta 6.000 tokens de entrada y 4.000 de salida incluyendo razonamiento, y tope de USD 0,10. Envía la clave `OPENAI_API_KEY` únicamente en el encabezado `api-key`; el endpoint está fijado al recurso aprobado. No usa herramientas, guardado de respuesta ni ejecución en segundo plano. El timeout de E/S es de 180 segundos y la reserva dura al menos 240 segundos. Si la entrega queda incierta, la tarea conserva la reserva monetaria y pasa a revisión sin reenvío automático. [Referencia de Azure Responses](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/responses)

Microsoft publica para `gpt-6.2-sol` en Data Zone Standard (US) y contexto corto USD 2,20 por millón de tokens de entrada y USD 11 por millón de salida. Para un máximo de 6.000 y 4.000 tokens con caché explícita sin marcadores, la referencia es USD 0,0572. La consulta por suscripción no devolvió tarifas. La hoja del perfil Microsoft Customer Agreement se generó y descargó. La extracción no identificó los medidores exactos con importes facturables, por lo que la tarifa efectiva sigue pendiente. La reserva requiere un precio verificable y un máximo autorizado de USD 0,10. [Tarifas publicadas por Microsoft Foundry](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/gpt-6-2-astra-and-gpt-6-2-sol-now-generally-available-in-microsoft-foundry/4574122)

## Contexto candidato y abstención histórica

| Insumo | Localizador candidato | Función y alcance |
| --- | --- | --- |
| Pregunta `462418dedf1448469ad5ad3f02f0b31b` v1 | Constitución AU1 v1 en la copia AT-003 | Pregunta central de **El futuro restringido** sobre funciones sociales del Estado, proyectos de vida y expectativas de futuro. |
| `10.1017/gmh.2023.4` · `PMC10579689.1` | «How might cash transfers influence youth mental health and life chances?» → «Cash transfer programme characteristics», primer párrafo, desde «Cash transfer programmes vary» hasta la frase sobre salud mental juvenil. | Marco conceptual. Monto, frecuencia, duración, condiciones, selección y acceso delimitan mecanismos hipotéticos. [Publicación](https://doi.org/10.1017/gmh.2023.4) |
| `10.1371/journal.pone.0281283` · `PMC9946251.1` | §3 Results, depresión y ansiedad posintervención, pasaje vinculado a la Fig. 3, desde el resultado combinado hasta la estimación de heterogeneidad RVE. | Metaanálisis de un efecto combinado pequeño y heterogéneo. Su alcance corresponde a los desenlaces de salud mental estudiados. [Publicación](https://doi.org/10.1371/journal.pone.0281283) |

Las publicaciones están capturadas. La copia histórica contiene cero fragmentos con consulta humana registrada para esos documentos. El borrador local `%TEMP%/trazaclara-tce002-preview-gl6bf7oq/borrador-sin-autorizacion.json` usa identificadores provisionales. Contiene 5.696 bytes y su SHA-256 es `857fdb62e7093a7e4855adda04044a17893329739431389563b1d78d9a360919`. La comprobación local de entrada da 5.952 con el margen incluido. El permiso de ejecución debe identificar la nueva huella que produzca la aplicación con los pasajes confirmados, sus versiones y el objetivo definitivo.

El investigador confirmó la consulta de los dos pasajes. Se registraron en la copia local `vee002-tce002.sqlite3` mediante el flujo documental de TrazaClara, con el propietario `local` ya existente en la base. El SHA-256 de la copia histórica se mantuvo. El ciclo `f8283e725656483cb3261875ae52ddf6` conserva sus cuatro versiones y el estado `abstained` en la cuarta. VEE-002 sigue pendiente de contraste y revisión científica. [Evidencia VEE-002](contracts/VEE-002.md#continuidad-at-003)

### Solicitud exacta y autorización condicional

- Pregunta `462418dedf1448469ad5ad3f02f0b31b` v1, seguida de `306219f91339465bb239f74737528af1` v1 (conceptual) y `1b0c2733274b4a2f92d43f78c933fcad` v1 (empírico), en ese orden.
- Objetivo «Delimitar la pregunta central y evaluar si los mecanismos sobre transferencias, salud mental y oportunidades exigen distinguir aspiraciones, expectativas y horizonte vital.»
- Previsualización HTTP local en `%TEMP%/trazaclara-tce002-preview-gl6bf7oq/solicitud-op01-azure.json`. El cuerpo tiene 5.734 bytes y su SHA-256 es `1bce35a0d75a74835a002acb8e05f2342698941dd2e140f26aef41d4c4804a25`. La estimación conservadora local es 5.990, con el margen incluido. El cuerpo para repetir la previsualización en TrazaClara está en `entrada-trazaclara-op01.json` en el mismo directorio.
- El investigador autorizó una sola ejecución para esa huella con tope de USD 0,10, condicionada a verificar la tarifa efectiva. La solicitud sigue sin enviarse. La constitución AU1 de la copia conserva su versión 1. El presupuesto monetario se registrará cuando se cumpla la condición.

## Operación supervisada

1. Use `python -B server.py --tce002-config <config-local.json>` y seleccione la base mediante `TRAZACLARA_DB`. Un JSON con `{"grants":[]}` habilita la previsualización con permisos de gobernanza. El arranque habitual conserva la simulación.
2. En **Fuentes**, registre la consulta de cada pasaje y su localizador con la identidad humana que aprobará OP01. Vincule los pasajes a la pregunta central AU1.
3. Use `POST /api/projects/piloto-futuro-restringido/cognitive/preview` con `subject` (ID y versión de la pregunta), `operation` (`OP01`), `objective` e `inputs` (IDs y versiones de los pasajes, en orden). La respuesta entrega `canonical_json` con las instrucciones, el esquema, los parámetros y el contexto exacto, además de `digest`, el inventario y la comprobación local de entrada.
4. Configure `OPENAI_API_KEY` en el entorno local con una clave del recurso Azure, sin guardarla en el repositorio ni en el JSON de autorización. La decisión humana debe aprobar la huella y los topes en la constitución y en el permiso local. El archivo acepta `tariff` con `verified_at`, `expires`, `usd_per_million_input` y `usd_per_million_output`. Las fechas ISO requieren zona horaria y un intervalo máximo de 24 horas. Cada elemento de `grants` requiere `id`, `project`, `owner`, `provider` (`azure-openai`), `model` (`gpt-6.2-sol`), `operation` (`OP01`), `context_digest`, `currency` (`USD`), `max_cost_micros`, `max_input_tokens`, `max_output_tokens`, `expires` y `charter_version`.
5. Con el permiso efectivo, use `POST /api/projects/piloto-futuro-restringido/cognitive` con el mismo cuerpo de previsualización y el ID en `grant`. La ruta `tasks/{id}/run` del proyecto ejecuta la tarea. El registro conserva cuerpo, huella, insumos, exclusiones observables, orden, instrucciones y versión, recibo y resultado. La decisión sobre conocimiento corresponde a la revisión humana.

La comprobación local usa bytes UTF-8 del JSON completo más un margen de 256. El proveedor informa la tokenización efectiva al responder. La aplicación verifica esos datos antes de admitir el resultado. La reserva, el permiso de un solo uso y el límite de salida se verificaron localmente. La equivalencia del conteo local con la tokenización efectiva sigue pendiente de inferencia.

## Verificación y brechas

| Criterio TCE-002 | Evidencia |
| --- | --- |
| Solicitud exacta y límites | La prueba HTTP local compara bytes y huella, bloquea cambios de objetivo y orden, rechaza tarifa ausente o superior al tope y verifica consumo. |
| Referencias y salida inválida | Las pruebas rechazan versiones fuera del contexto y un modelo distinto. El conocimiento permanece en su estado anterior. |
| Abstención y revisión | Una operación puede terminar sin evento. El ciclo VEE-002 conserva la abstención histórica y registra una versión posterior de preparación documental. |
| Procedencia | La reserva y el resultado registran simulación, prueba de transporte o inferencia externa. Una prueba de transporte queda fuera de la cola científica, carece de `KnowledgeEvent` y no satisface dependencias del ciclo. |
| Primera inferencia | La clave del perfil de Windows se verificó con la ficha de Azure y el investigador confirmó los pasajes. La autorización condicional está registrada. La primera respuesta externa sigue pendiente. |

El cierre experimental parte de `c75bf0f924922419967bcc007efad79b3fdf87cb`. Las 46 pruebas Python incluyen el alias y la versión aprobada, la medición declarada, la recuperación de `apim-request-id` y el cercado de una prueba de transporte tanto en la revisión independiente como dentro del plan adaptativo. También se verificaron la sintaxis JavaScript y Chromium. GitHub Actions queda pendiente.

## Preparación adaptativa y compatibilidad

En `vee002-tce002.sqlite3`, el ciclo pasó a `awaiting_analysis` en la versión 5. El plan 1 contiene OP01 y OP05 sin dependencias registradas y permite una tarea de ciclo dentro del límite de 30 tareas de proyecto. El cuerpo de OP01 reproducido desde el candidato coincide con la huella autorizada. La preparación sin permiso activo fue rechazada y dejó cero reservas externas. Quedan por hacer el análisis y el contraste. [Continuidad VEE-002](contracts/VEE-002.md#preparación-de-op01-con-tce-002)

Azure informa capacidad 1, una solicitud por minuto y 1.000 tokens por minuto en el despliegue. La suscripción tiene capacidad libre para el mismo SKU en East US. El ajuste a 10 unidades cubriría la cota local de 5.990 y el máximo de salida de 4.000. La cuota se aplica al consumo de tokens. La cota local se usa para preparar el experimento y el consumo efectivo se verificará con el recibo. [Cuotas de Azure OpenAI](https://learn.microsoft.com/azure/foundry/openai/how-to/quota)

La ficha de Azure devuelve `gpt-6.2-sol-2026-11-17`. Las pruebas locales comprueban el contrato de `service_tier`, consumo, razonamiento, caché y salida estructurada con el alias y la versión aprobada. La compatibilidad efectiva de los campos y parámetros se comprobará con la primera inferencia. Los resultados de prueba llevan `execution_origin=transport_test`.

## Preparación de TCE-003 y LRC-001

- Mantener en el transporte el endpoint, la autenticación local, el envío, el timeout y la normalización de recibos. Extraer en un incremento posterior la política documental y la proyección del contexto específicas de TCE-002.
- Versionar la configuración experimental con recurso y versión del modelo, límites, modalidad y condiciones de detención. Conservar en el perfil general OP01 sus instrucciones, esquema y validación, con la versión de la operación.
- Mantener en el orquestador y el núcleo las reglas de selección, permisos, presupuesto y aprobación. Reutilizar la construcción de contexto con políticas explícitas por proyecto.
- La primera inferencia externa aportará a LRC-001 el cuerpo exacto, la huella, las condiciones de producción, el inventario de insumos, su selección y orden, las exclusiones observables, los identificadores, el consumo, el costo, el resultado y la revisión. Una ejecución aislada valida TCE-002. VEE-002 requiere además el contraste y una decisión científica humana.
