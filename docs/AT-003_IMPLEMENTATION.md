# Implementación de AT-003

La implementación parte de `d2d77d6cf41378c0bed8b740ae8dc774ded02c8b`. [Texto de auditoría](AT-003.md).

| Apartado | Resultado |
| --- | --- |
| 1 · Contrato cognitivo | OP01 y OP05 admiten avance, ausencia de transformación sustantiva, evidencia insuficiente, necesidad de otra operación y categorías insuficientes. Cada salida explícita conserva justificación, referencias, limitaciones y consecuencias. Las salidas sin avance concluyen normalmente, pasan a revisión humana y carecen de eventos propuestos. Se conserva el contrato anterior de propuestas válidas mediante normalización. |
| 2 · Movimientos | La finalidad de CE-004 se registra aparte de la operación. Cada movimiento conserva la primera recomendación y ofrece otras operaciones autorizadas por el perfil metodológico. |
| 3 · Comparabilidad | La selección explícita siempre se identifica como parcial. Se enumeran los vínculos pertinentes revisados que quedaron fuera, con su polaridad y alcance. La selección automática cubre los vínculos registrados para esa afirmación y versión, con los requisitos de procedencia vigentes. La coincidencia textual de método, alcance, base y dimensiones permite agrupar registros. La comparabilidad metodológica requiere juicio investigador. |
| 4 · CE-005 | El plan queda versionado con dependencias y una instantánea de los insumos, relaciones, perfiles y constitución utilizados. Se vuelven a comprobar vigencia, permisos y presupuesto antes de ejecutar. La aplicación admite pausa, reanudación, detención, cancelación y reapertura supervisadas, recuperación de búsquedas vencidas y evaluación estructurada. La bandeja reúne decisiones de ciclos, resultados, propuestas y vínculos. |
| 5 · Proveedor | El puerto desacoplado admite un transporte configurado por el operador, con previsualización del contenido exacto, autorización de un solo uso, presupuesto y medición. La simulación sigue siendo el arranque normal. Las pruebas de transporte son locales. |
| 6 · VEE-002 | Se verificó la captura de dos publicaciones abiertas en una copia de El futuro restringido. Se conserva la abstención histórica. La consulta localizada y su pertinencia, el análisis cognitivo real, el contraste y la revisión científica siguen pendientes. |
| 7 · LRC-001 | Se registró una propuesta experimental que reutiliza marcos de observación, perfiles, ejecuciones y auditoría. |
| 8 · Verificación | Suite local y entorno aislado documentados en el estado de desarrollo. El job conocido de GitHub Actions para la línea base quedó bloqueado por facturación. |
| 9 · Documentación | Este informe, el índice y la matriz mantienen el texto de auditoría separado de los resultados de implementación. |

## Ejecución supervisada y límites

`POST /cycles/{id}/plan` conserva una nueva versión de dependencias sin sustituir planes anteriores. Una dependencia exige una ejecución completada y una evaluación humana favorable del resultado. La evaluación se registra en `POST /cycles/{id}/evaluate`. Aceptar el resultado para continuar el plan es una decisión diferente de incorporar un KnowledgeEvent.

Los topes operativos cuentan tareas cognitivas por ciclo y proyecto. La cola conserva su límite de tres intentos simulados por tarea y el presupuesto de intentos del proyecto. Detener o cancelar una tarea en cola conserva sus versiones. La pausa impide reservar la ejecución. Una llamada ya iniciada mantiene su reserva hasta cerrar o vencer. La recuperación de una búsqueda vencida devuelve el ciclo a revisión sin realizar una llamada nueva.

El propietario puede previsualizar la carga mediante `POST /cognitive/preview`. Un transporte externo debe declarar proveedor y modelo, contar tokens localmente, cotizar el máximo y cumplir el tope, la fecha de vencimiento y el identificador de idempotencia. El operador registra un `Grant` con proyecto, propietario, operación, versión de constitución, huella de la carga, límites de entrada y salida, moneda y monto. La reserva monetaria se comprueba por proyecto y ciclo. Una interrupción con consumo desconocido mantiene la reserva y requiere revisión. Las credenciales pertenecen al transporte localmente configurado.

OpenAI GPT‑6.2‑sol, Gemini «carbon» y modelos chinos de características comparables quedaron registrados como candidatos mencionados por el investigador. La compatibilidad API, el proveedor inicial, el identificador exacto del modelo, el contexto autorizado y el presupuesto de la ejecución real deben confirmarse antes de habilitar el transporte.

## Propuesta experimental LRC-001

El protocolo comparará dos ejecuciones revisables de una misma operación y conservará las versiones del objetivo, instrucciones, contexto permitido y carga efectivamente enviada cuando haya recibo de ejecución. La previsualización ofrece una huella verificable de la carga. Una reserva sin recibo deja el envío y consumo como inciertos.

- Registrar el universo de insumos candidatos, los insumos seleccionados y exclusiones observadas en el registro del plan.
- Comparar dos resultados por referencias, supuestos, límites, tratamiento de contraevidencia y categoría insuficiente.
- Usar ObservationFrame para documentar la perspectiva del revisor y EpistemicProfile para conservar incertidumbres y condiciones de revisión.
- Registrar alternativas retrospectivas como propuestas analíticas nuevas, con su fecha y autor. Limitar el protocolo a entradas, salidas y decisiones observables.

[Evidencia VEE-002](contracts/VEE-002.md) · [Estado de verificación](DEVELOPMENT_STATUS.md).
