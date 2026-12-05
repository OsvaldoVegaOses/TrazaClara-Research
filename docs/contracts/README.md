# Registro de contratos

La línea base de referencia es `10131d97602c8c32c6a28f8e7da6242e3560af5f`. Git conserva las versiones de los textos implementados en las rutas que indica este índice. Los originales del investigador, cuando se aporten, se conservan con su fecha y versión junto con las referencias de implementación. [Matriz de verificación](../CONTRACT_STATUS.md).

| Contrato | Texto disponible | Procedencia y estado |
| --- | --- | --- |
| CE-001 | [Contrato epistemológico](../EPISTEMOLOGICAL_CONTRACT.md) y [aceptación](../ACCEPTANCE_CRITERIA.md) | Documentación del repositorio en la línea base. Falta identificar el texto normativo original y su versión. |
| CE-002 | [Modelo de evidencia](../EVIDENCE_MODEL.md) y [protocolo de triangulación](../TRIANGULATION_PROTOCOL.md) | Textos implementados en la línea base. Pendiente cotejo con original fechado. |
| CE-003 | [Operaciones](../EPISTEMIC_OPERATIONS.md), [formación conceptual](../CONCEPT_FORMATION_PROTOCOL.md) y [análisis abductivo](../ABDUCTIVE_ANALYSIS_PROTOCOL.md) | Textos implementados en la línea base. Pendiente cotejo con original fechado. |
| CE-004 v1.0.0 · Complejidad, contingencia e incertidumbre | [Texto íntegro](CE-004.md) | Copia idéntica de `docs/CE-004.md`. Pendiente de ratificación. [Cierre funcional](../CONTRACT_STATUS.md#cierre-funcional-ce-004-v100). |
| CE-005 v1.0.0 · Capacidad adaptativa y autonomía investigativa | [Texto íntegro](CE-005.md) | Copia idéntica de `docs/CE-005.md`. Pendiente de ratificación. [Auditoría de las 21 secciones](../CE-005_AUDIT.md). |
| AT-001 | [ADR 0003](../adr/0003-reserva-y-vigencia.md) | Evidencia histórica de implementación. Falta el texto original de auditoría. |
| AT-002 | [Segunda auditoría](AT-002.md) | Texto recibido del investigador el 3 de diciembre de 2026. |
| AT-003 | [Consolidación cognitiva y adaptativa](../AT-003.md) | Texto de auditoría del 4 de diciembre de 2026. [Implementación y LRC-001](../AT-003_IMPLEMENTATION.md). |
| VEE-001 | [Protocolo de lectura y contraste](VEE-001.md) | Reconstrucción operativa a partir del piloto local y sus fuentes originales. |
| VEE-002 | [Protocolo y ejecución parcial](VEE-002.md) | Flujo pedido en AT-002 y alcance observado en aplicación. |
| LRC-001-A v0.2 | [Protocolo íntegro](LRC-001-A.md) | Diseño preregistrado sobre OP01 con OP18 como referente conceptual. [Previsualizaciones, matriz y propuesta](../experiments/LRC-001-A/README.md). |

Para recuperar una versión de línea base, por ejemplo, use `git show 10131d97:docs/EVIDENCE_MODEL.md`.
