# TCE-002 · Implementación y verificación local

Base de partida `dc76d9f608531df27c98468f3ec61f46be83002a`. [Mandato original](TCE-002.md)

## Proveedor y presupuesto

El 4 de diciembre de 2026 se desplegó desde Azure `gpt-6.2-sol` versión `2026-11-17` en `osvaldovegaoses-0940-resource`, región East US, con `DataZoneStandard` y capacidad 1. Azure confirmó `Succeeded` y soporte para Responses API. El endpoint de cuenta es `https://osvaldovegaoses-0940-resource.cognitiveservices.azure.com/`. No se recuperó ni almacenó la clave y no se hizo una llamada de inferencia.

El adaptador usa Azure OpenAI Responses, el deployment `gpt-6.2-sol`, OP01, AU1, razonamiento medio, hasta 6.000 tokens de entrada y 4.000 de salida incluyendo razonamiento, y tope de USD 0,10. Envía la clave `OPENAI_API_KEY` únicamente en el encabezado `api-key`; el endpoint está fijado al recurso aprobado. No usa herramientas, guardado de respuesta ni ejecución en segundo plano. El timeout de E/S es de 180 segundos y la reserva dura al menos 240 segundos. Si la entrega queda incierta, la tarea conserva la reserva monetaria y pasa a revisión sin reenvío automático. [Referencia de Azure Responses](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/responses)

La tarifa efectiva de Azure para este deployment aún debe verificarse y registrarse antes de autorizar una ejecución. La reserva se rechaza si excede el tope aprobado de USD 0,10. El costo final se calcula a partir del consumo informado y debe conciliarse con la facturación de Azure.

## Contexto candidato y abstención histórica

| Insumo | Localizador candidato | Función y alcance |
| --- | --- | --- |
| Pregunta `462418dedf1448469ad5ad3f02f0b31b` v1 | Constitución AU1 v1 en la copia AT-003 | Pregunta central de **El futuro restringido** sobre funciones sociales del Estado, proyectos de vida y expectativas de futuro. |
| `10.1017/gmh.2023.4` · `PMC10579689.1` | «How might cash transfers influence youth mental health and life chances?» → «Cash transfer programme characteristics», primer párrafo, desde «Cash transfer programmes vary» hasta la frase sobre salud mental juvenil. | Marco conceptual. Monto, frecuencia, duración, condiciones, selección y acceso delimitan mecanismos hipotéticos. [Publicación](https://doi.org/10.1017/gmh.2023.4) |
| `10.1371/journal.pone.0281283` · `PMC9946251.1` | §3 Results, depresión y ansiedad posintervención, pasaje vinculado a la Fig. 3, desde el resultado combinado hasta la estimación de heterogeneidad RVE. | Metaanálisis de un efecto combinado pequeño y heterogéneo. Su alcance corresponde a los desenlaces de salud mental estudiados. [Publicación](https://doi.org/10.1371/journal.pone.0281283) |

Las publicaciones están capturadas. La copia histórica contiene cero fragmentos con consulta humana registrada para esos documentos. El borrador local `%TEMP%/trazaclara-tce002-preview-gl6bf7oq/borrador-sin-autorizacion.json` usa identificadores provisionales. Contiene 5.696 bytes y su SHA-256 es `857fdb62e7093a7e4855adda04044a17893329739431389563b1d78d9a360919`. La comprobación local de entrada da 5.952 con el margen incluido. El permiso de ejecución debe identificar la nueva huella que produzca la aplicación con los pasajes confirmados, sus versiones y el objetivo definitivo.

El ciclo histórico `f8283e725656483cb3261875ae52ddf6` conserva cuatro versiones, con estado `abstained` en la cuarta. VEE-002 sigue pendiente de contraste y revisión científica. [Evidencia VEE-002](contracts/VEE-002.md#continuidad-at-003)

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
| Abstención y revisión | La respuesta local sin avance queda revisable sin generar evento. El ciclo histórico mantiene la abstención. |
| Procedencia | La API distingue el modo y registra el identificador, modelo, consumo y costo cuando están disponibles. Los resultados de prueba pertenecen a bases temporales. |
| Primera inferencia | Pendiente de `OPENAI_API_KEY` local, tarifa Azure verificada, consulta humana y aprobación del cuerpo definitivo. |

Los cambios están en `openai_transport.py`, `provider.py`, `cognitive.py`, `orchestrator.py`, `server.py` y `tests/test_tce002.py`. Pasaron 42 pruebas Python en el repositorio y en una copia aislada con hashes comprobados. La sintaxis de ambos JavaScript y el recorrido Chromium también pasaron. La copia usó Python 3.11.7 en un entorno virtual sin dependencias de aplicación y Node 22.16.0. GitHub Actions no se ejecutó para este incremento.
