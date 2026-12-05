# TCE-002 · Ficha previa a GO de OP01

**OP01 sigue en NO-GO.** El investigador autorizó la huella corregida. La tarifa efectiva del perfil Azure sigue pendiente. Se verificó en memoria cómo revalidar el plan al registrar el presupuesto. No se creó un permiso activo, una reserva externa ni un KnowledgeEvent. No se llamó al modelo.

[Informe de habilitación Azure y candidato anterior](TCE-002_HABILITACION.md)

## Candidato sometido a revisión

| Campo | Valor |
| --- | --- |
| Recurso y región | `osvaldovegaoses-0940-resource`, East US |
| Modelo y versión | `gpt-6.2-sol`, `2026-11-17` |
| Modalidad | Azure Responses API, Data Zone Standard (US), `service_tier=default`. El ajuste anterior se verificó en 10.000 TPM. |
| Operación y plan | OP01 v1, AU1, ciclo VEE-002 `f8283e725656483cb3261875ae52ddf6` v6, plan v2. |
| Pregunta | `462418dedf1448469ad5ad3f02f0b31b` v1. «¿Cómo transforma la reconfiguración de las funciones sociales del Estado las condiciones materiales, subjetivas y temporales mediante las cuales las personas construyen sus proyectos de vida y sus expectativas de futuro?» |
| Objetivo | «Delimitar la pregunta central y evaluar si los mecanismos sobre transferencias, salud mental y oportunidades exigen distinguir aspiraciones, expectativas y horizonte vital.» |
| Huella original | `1bce35a0d75a74835a002acb8e05f2342698941dd2e140f26aef41d4c4804a25` · 5.734 bytes |
| Nueva huella SHA-256 | `ce018c7071c5bff1e06414fc2dc4fcaee2eead98f57f9dca3529fdb0c3b14638` · 5.737 bytes |
| Controles de generación | Razonamiento medio, máximo de 4.000 tokens de salida con razonamiento incluido, sin herramientas, almacenamiento ni ejecución en segundo plano. Esquema JSON estricto. Caché explícita sin marcadores. |
| Cota de entrada | 5.993 por comprobación local, a partir de 5.737 bytes UTF-8 más margen de 256. El límite de autorización es 6.000 tokens. El conteo real solo se conoce tras la respuesta de Azure. |

El JSON exacto es `%TEMP%/trazaclara-tce002-preview-gl6bf7oq/solicitud-op01-azure-v2.json`. La misma carpeta conserva `solicitud-op01-azure.json` con su huella original, `diferencias-op01-localizadores-v2.json` con los cambios exactos y `entrada-trazaclara-op01-v2.json` para repetir la previsualización. El cuerpo incluye la pregunta, el objetivo, los dos fragmentos literales y sus referencias, las instrucciones y el esquema de salida. La previsualización de la aplicación, a partir del candidato del plan, coincide byte por byte con el JSON corregido.

## Integridad documental

| Orden | Publicación y pasaje | Localizador anterior | Localizador corregido |
| --- | --- | --- | --- |
| 1 | DOI `10.1017/gmh.2023.4`, `PMC10579689.1`, fragmento `306219f91339465bb239f74737528af1` v2. Características de los programas como posibles mecanismos. | `How might cash transfers influence youth mental health and life chances? / Cash transfer programme characteristics, p?rr. 1` | `How might cash transfers influence youth mental health and life chances? / Cash transfer programme characteristics, párr. 1` |
| 2 | DOI `10.1371/journal.pone.0281283`, `PMC9946251.1`, fragmento `1b0c2733274b4a2f92d43f78c933fcad` v2. Metaanálisis sobre depresión y ansiedad tras la intervención. | `?3 Results / Depression and anxiety post-intervention, p?rr. de Fig. 3` | `§3 Results / Depression and anxiety post-intervention, párr. de Fig. 3` |

El primer signo al final de la pregunta inglesa pertenece al encabezado original. En el primer localizador se corrigió un `?` por `á`. En el segundo se corrigieron `?` por `§` al comienzo y `?` por `á` en «párr.». La sección 3 y la figura 3 identifican el pasaje empírico en PLOS. La subsección de características del programa y su primer párrafo identifican el pasaje conceptual en Cambridge. Una nueva consulta de PubMed Central confirmó ambos DOI, ambas versiones y la coincidencia de cada pasaje. [Publicación de Cambridge](https://www.cambridge.org/core/journals/global-mental-health/article/potential-mechanisms-by-which-cash-transfer-programmes-could-improve-the-mental-health-and-life-chances-of-young-people-a-conceptual-framework-and-lines-of-enquiry-for-research-and-policy/14DA948E403648292F288C3777317C7D) · [Publicación de PLOS](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0281283)

La comparación estructural del cuerpo comprobó tres sustituciones de caracteres en dos localizadores y dos referencias de fragmento de v1 a v2. La nueva versión conserva el texto de ambos pasajes y sus documentos de origen, así como la pregunta, el orden, el objetivo, las instrucciones y los parámetros. Se preservan el signo original de interrogación, la solicitud v1 y sus referencias históricas.

## Presupuesto y vigencia

- **Tarifa pública comprobada:** USD 2,20 por millón de tokens de entrada y USD 11,00 por millón de tokens de salida. Para 6.000 y 4.000 tokens, el máximo estimado es **USD 0,0572**. El tope sigue en **USD 0,10** por una ejecución. [Tarifa pública de Microsoft](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/gpt-6-2-astra-and-gpt-6-2-sol-now-generally-available-in-microsoft-foundry/4574122)
- **Tarifa efectiva pendiente.** Azure Cost Management devolvió HTTP 200 al generar la hoja del perfil. En la revisión del `2026-12-04T23:41:31Z` se recorrieron los 39 archivos JSON del ZIP y la búsqueda no identificó filas atribuibles a los medidores de entrada y salida de GPT-6.2 Sol para este despliegue. La referencia pública se mantiene separada del precio contractual aplicable. La constitución AU1 v1 conserva su estado previo sin presupuesto monetario real registrado. [Hoja de precios de Azure por perfil](https://learn.microsoft.com/en-us/rest/api/cost-management/price-sheet/download-by-billing-profile?view=rest-cost-management-2025-03-01)
- **Autorización registrada.** Una sola ejecución de OP01 para `ce018c7071c5bff1e06414fc2dc4fcaee2eead98f57f9dca3529fdb0c3b14638`, con tope de USD 0,10 y sujeta a la tarifa efectiva vigente. Registro técnico en UTC `2026-12-04T23:23:01Z`. La ventana propuesta vence como máximo el `2026-12-05T23:23:01Z` o al vencer la tarifa verificada, lo que ocurra primero. El permiso operativo sigue sin emitirse. Toda modificación del cuerpo exige cotejar y aprobar su nueva huella.

## Estado de VEE-002

La base original `vee002-tce002.sqlite3` conserva v4 `abstained` y v5 `awaiting_analysis`. La copia de revisión `%TEMP%/trazaclara-tce002-preview-gl6bf7oq/vee002-tce002-v6.sqlite3` mantiene esas versiones y añade v6 `awaiting_analysis`, con plan v2 y los mismos candidatos, presupuesto operativo y dependencias. El plan mantiene una tarea por ciclo dentro de 30 de proyecto y ninguna dependencia registrada para OP01 u OP05. La ruta adaptativa rechazó encolar OP01 sin permiso y quedaron cero reservas externas y cero inferencias.

Una prueba en memoria confirmó que registrar presupuesto crea una constitución v2 y que la comprobación de vigencia rechaza el plan ligado a v1 con estado 409. La prueba revalidó el mismo ciclo como v7 con plan v3 bajo la constitución v2. Conservó las dependencias, el presupuesto operativo, las versiones v4 a v6 y el cuerpo exacto autorizado. La prueba dejó ambas bases intactas. El plan operativo sigue en v2 hasta registrar la tarifa efectiva y el presupuesto real. Pasaron las 46 pruebas Python.

La ejecución futura se hará desde VEE-002, con una sola llamada y cero reintentos automáticos. La aplicación registrará consumo, costo, procedencia y resultado. OP01 puede terminar sin KnowledgeEvent. El contraste y la incorporación científica quedan bajo decisión humana.
