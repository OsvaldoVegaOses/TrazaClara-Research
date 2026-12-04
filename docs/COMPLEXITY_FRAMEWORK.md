# Complejidad, contingencia e incertidumbre

En **Complejidad** se puede perfilar un objeto, registrar incertidumbres y observaciones, proponer relaciones complejas, y pedir una recomendación. El estado operativo del perfil, el estatuto, el fundamento, la suficiencia, las controversias y la autorización humana se consultan como dimensiones distintas. El perfil conserva la autorización observada al guardarlo. La vista también consulta la vigencia actual en la proyección del núcleo.

| Operación | Entrada y efecto |
| --- | --- |
| `POST /epistemic` | Guarda un perfil para una versión del objeto. Acepta alcances social, territorial y temporal, perspectivas, alternativas, observaciones y condiciones de revisión. |
| `POST /epistemic/sufficiency` | Registra la decisión humana de suficiencia para el perfil vigente. Conserva aparte la autorización de KnowledgeEvent. |
| `POST /observations` | Registra o versiona una observación y su marco. |
| `POST /links` | Conserva vínculos tipados con justificación, versiones, alcance, procedencia y estatuto. Revisar su pertinencia conserva el estatuto hipotético de una relación causal propuesta. |
| `POST /complexity/recommend` | Guarda recomendaciones justificadas de ampliar, diferenciar, integrar, conservar o reducir, o registra abstención. Identifica insumos, consecuencias y criterios de detención. |
| `POST /complexity/{id}/archive` | Archiva una alternativa secundaria en una nueva versión del plan. |
| `POST /events` | Permite describir los avances de complejidad mediante `complexity_advances` y reutiliza los tipos AV existentes. |

Se comparan únicamente relaciones con el mismo método, alcance, base y dimensiones declaradas. Dentro de cada grupo se distingue ausencia, evidencia favorable, contraria y coexistente. Si los grupos tienen posturas distintas, la síntesis depende del alcance y conserva ambos conjuntos. El perfil histórico permanece disponible tras un cambio de evidencia. La alerta queda en auditoría para que el investigador revise. La suficiencia explícita se evalúa aparte y la incorporación de conocimiento requiere su propia decisión.

| Avance CE-004 | Tipo AV |
| --- | --- |
| Nueva interdependencia | AV05 |
| Contradicción relevante | AV06 |
| Diferenciación de una categoría | AV02 |
| Condiciones contextuales | AV04 |
| Explicaciones alternativas | AV04 |
| Delimitación de incertidumbres | AV07 |
| Reformulación de modelo causal | AV08 |

La integración con OP16 requiere un caso CE-002 con resultados. Cualquier recomendación queda en revisión, con su operación potencial y los insumos requeridos. Un grafo puede contener aristas inversas sin generar tareas. [ADR 0005](adr/0005-modelado-de-complejidad.md).
