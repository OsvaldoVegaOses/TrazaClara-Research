# LRC-001-E01 · Registro de implementación

Referencia local `c7e4df588202fff3bf39ad8bea49635d7ec43780`. El alcance es infraestructura de ejecución y evaluación. El protocolo v0.2, manifiesto v2, matriz, cuerpos, huellas, esquema y orden B–A, A–B, B–A conservan su contenido verificado. La abstención y los planes históricos de VEE-002 permanecen fuera del piloto.

| Componente | Implementación |
| --- | --- |
| Perfiles y ejecución | `experimental.py` verifica el preregistro, reconstruye el contexto, selecciona el cuerpo, autoriza lugares y registra reservas, salidas y consumos fuera de la investigación ordinaria. |
| Autorización y transporte | `provider.py` incorpora la vinculación experimental de un `Grant` y comparte la generación de reservas con `orchestrator.py`. `openai_transport.py` y `cognitive.py` conservan el uso original que entregó el proveedor. |
| Evaluación | `experimental_review.py` crea paquetes con alias, custodia la correspondencia y conserva evaluaciones y rectificaciones versionadas. |
| Interfaz y pruebas | `server.py` incorpora las rutas del piloto y su configuración independiente. `tests/test_lrc001.py` usa una base temporal, tráfico de bucle local y un transporte inyectado. |

## Matriz de aceptación local

| Nº | Criterio | Evidencia |
| ---: | --- | --- |
| 1 | Cuerpos reproducibles byte por byte | Generador archivado y `test_frozen_bodies_and_randomization`. Huellas coincidentes. |
| 2 | Solo cambia la oración prevista | La sustitución reconstruye B canónicamente en `test_frozen_bodies_and_randomization`. |
| 3 | Misma validación y autorización de A y B | `test_distinct_permits_exact_context_and_independent_bodies` envía las seis cargas exactas al transporte local. `test_invalid_output_keeps_metering_and_stays_out_of_review_packet` verifica el rechazo de referencias ajenas. |
| 4 | Permiso de A no autoriza B | Se rechazan condición, repetición, huella y ámbito incorrectos. La autorización ordinaria y la experimental son independientes. |
| 5 | Permiso y lugar de un solo uso | Segundo POST recupera el lugar consumido. La prueba concurrente observa una sola reserva y una sola llamada inyectada. |
| 6 | Orden preregistrado | Se rechaza R02 antes de completar R01. La semilla reproduce B–A, A–B, B–A. |
| 7 | Independencia respecto de resultados previos | Todas las cargas capturadas coinciden con los bytes congelados después de registrar resultados anteriores. |
| 8 | Propuestas confinadas al registro experimental | La salida conserva propuestas. El proyecto principal tiene cero tareas, ejecuciones, decisiones y eventos del piloto. |
| 9 | Interrupción con procedencia y presupuesto | Se conserva el débito, se bloquea el siguiente lugar y se guarda por separado el recibo tardío. También se verifica el tope agregado y la abstención válida. |
| 10 | Suite y compatibilidad | 56 pruebas Python aprobadas, incluidas 10 nuevas. La sintaxis de `web/app.js` y `tests/browser.cjs` es válida. La prueba de navegador pasó con Chromium y Playwright locales. |
| 11 | Paquete sin etiquetas directas | `test_blinded_packet_and_versioned_human_assessment` comprueba alias, orden, separación de custodia, permisos, revelación y rectificaciones. |
| 12 | Prueba local separada de inferencia externa | `test_live_config_rejects_fixture_evidence_and_never_submits_on_load` distingue registros y demuestra que cargar el perfil no llama al proveedor. Las ejecuciones de la suite quedan etiquetadas como `transport_test`. |

## Ficha de preparación para GO

| Condición | Estado |
| --- | --- |
| Protocolo y perfiles inmutables | Verificado localmente. Huella y lugar son parte de cada autorización. |
| Permisos, concurrencia, costo y revisión | Verificados con pruebas locales. Los importes de prueba no son consumos reales ni presupuestos aprobados. |
| Despliegue y versión de respuesta | Pendiente confirmar el despliegue autorizado y que la respuesta permita acreditar `gpt-6.2-sol-2026-11-17`. Las pruebas comprueban el rechazo del alias solo. |
| Tarifa y cota de entrada | Pendientes la tarifa efectiva, su vigencia y la verificación previa de tokens por huella para ambos cuerpos. |
| Presupuesto y permisos | USD 0,10 individual y USD 0,60 agregado preparados. Faltan aprobación humana del presupuesto y los seis permisos independientes. |
| Cegamiento | Preparado y verificado localmente. Falta confirmar la identidad revisora y quién custodia la correspondencia. La inferencia de condición por el contenido sigue siendo posible. |
| Activación | **LRC-001-A y OP01 permanecen en NO-GO.** Se requiere una decisión explícita antes de cualquier llamada externa. |

La aplicación impide continuar tras un fallo técnico de un lugar. Si el investigador decide reponerlo o cambiar el diseño, la decisión debe documentarse fuera de la secuencia original antes de implementar cualquier desviación. La incorporación científica de una propuesta queda bajo una decisión humana independiente.

La validación se hizo con `python -B -m unittest discover -s tests -v`, `node --check` y `node tests/browser.cjs` con ejecutables ya disponibles. El generador local comprobó las cargas archivadas y Git confirmó la integridad de los artefactos del diseño frente al commit de referencia. Cero llamadas a proveedores externos. Las pruebas no constituyen ejecuciones experimentales ni acreditan la configuración de Azure.
