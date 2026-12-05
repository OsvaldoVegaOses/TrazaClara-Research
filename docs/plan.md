# Plan de desarrollo independiente — TCE-D

## Motor de capacidades agénticas deterministas, simbólicas e híbridas

- **Versión:** 0.1.0 · **Fecha:** 5 de diciembre de 2026
- **Estado:** propuesta de desarrollo; pendiente de ratificación.
- **Primer incremento:** TCE-D01 — Auditor epistemológico determinista.
**Referencia conceptual:** TrazaClara Research, commit [`1070c422`](https://github.com/OsvaldoVegaOses/TrazaClara-Research/commit/1070c4224d400c233103c327c519952bcde640f6).

> Este documento es un mandato de diseño, implementación incremental y validación para Codex. Debe poder utilizarse en una carpeta o repositorio nuevo. No presupone que TrazaClara Research, TheoGen, Azure ni sus bases de datos estén instalados. Los componentes que se describen como futuros no se consideran implementados por el hecho de aparecer en este plan.

## 1. Propósito y problema de partida

Desarrollar una infraestructura agéntica propia que permita observar estados de conocimiento, aplicar procedimientos analíticos, derivar consecuencias justificadas, recomendar acciones y evaluar sus resultados, sin depender necesariamente de un modelo de lenguaje de gran escala (LLM).

El antecedente es la clase `Simulation` de TrazaClara Research (`orchestrator.py`, líneas 21–52 del commit de referencia). Esta clase reproduce el contrato de entrada y salida de un agente mediante plantillas. Aunque devuelve propuestas estructuradas, no realiza una interpretación del contenido investigado ni deriva sus propuestas de un examen sustantivo del objeto. Su finalidad es instrumental: probar la infraestructura, los permisos, las reservas y la revisión humana.

En cambio, funciones existentes en TrazaClara, como `epistemic.grounding`, el diagnóstico de `adaptive.py` y las comprobaciones de procedencia y vigencia, muestran que existe una base para realizar trabajo analítico efectivo mediante reglas y relaciones estructuradas.

La decisión fundamental es distinguir **simulación**, **procesamiento determinista real** e **inferencia generativa**. La ejecución de una regla sobre registros reales no es una simulación, aunque no utilice un LLM. Tampoco toda comprobación determinista constituye una inferencia sobre la sociedad: algunas solo verifican propiedades de un registro, una relación o un procedimiento.

La primera meta no es crear un agente universal. Es demostrar que un agente especializado puede producir hallazgos reproducibles, dependientes del estado de conocimiento y útiles para una decisión investigativa, sin generar resultados de plantilla ni depender de servicios pagados.

## 2. Independencia y alcance

### 2.1. Decisión de arquitectura

TCE-D es un nombre de trabajo para un proyecto independiente. Su objetivo es convertirse en un núcleo reutilizable de capacidades agénticas, con una primera aplicación en investigación social. Una eventual integración con TrazaClara Research, TheoGen u otras aplicaciones será opcional y posterior, a través de adaptadores y contratos explícitos.

- Instalar, ejecutar y probar el proyecto sin servicios de TrazaClara Research o TheoGen.
- No importar sus módulos, conectarse a sus bases de datos ni requerir sus credenciales.
- No modificar esos repositorios ni sus proyectos históricos.
- Si posteriormente se reutiliza código, revisar primero su licencia, dependencias y adecuación; registrar el origen y la decisión en una ADR.
- Diseñar un núcleo general pequeño, con un paquete de dominio de investigación social; evitar construir una plataforma genérica de agentes antes de validar un caso concreto.

### 2.2. Alcance del primer MVP

El MVP debe permitir cargar un conjunto de objetos y relaciones versionados, ejecutar un auditor determinista sobre una afirmación, registrar hallazgos explicables, proponer acciones de revisión y reconstruir la ejecución. Debe existir una interfaz CLI y un contrato de entrada/salida interoperable.

Fuera de este MVP quedan: entrenamiento de modelos, inferencia generativa real, plataformas multiusuario de producción, despliegue cloud, agentes que actúen autónomamente sobre personas, ontologías generales, motores de simulación social, QCA completa, aprendizaje autónomo de reglas, interfaces gráficas extensas y la integración productiva con otros repositorios.

## 3. Principios epistemológicos y operativos

1. **Separación de capacidades.** Un agente es un rol con propósito, capacidades, límites y un contrato. Una capacidad es una operación ejecutable. Un ejecutor es el mecanismo que la realiza. El orquestador selecciona y coordina; no debe confundirse con el agente ni con el proveedor.
2. **Independencia del LLM.** Las operaciones formalizables se ejecutan mediante código local. La interpretación abierta puede requerir posteriormente un modelo de lenguaje o intervención humana.
3. **Fundamentación trazable.** Cada hallazgo debe indicar la regla, su versión, los registros examinados y las condiciones de aplicación. Un resultado no adquiere autoridad científica por estar correctamente calculado.
4. **Complejidad e incertidumbre.** Conservar diferencias de alcance, evidencia favorable y contraria, dependencias y valores desconocidos. No reducir la calidad o certeza a un índice global.
5. **No forzar avances.** Una ejecución puede terminar sin hallazgos, con información insuficiente o con una recomendación de otra operación. No crear eventos de conocimiento para satisfacer un esquema de salida.
6. **No confundir ausencia de registro con ausencia del fenómeno.** Una dependencia no registrada no acredita independencia; una contraevidencia no registrada no acredita ausencia de objeciones.
7. **No inventar relaciones semánticas.** Los vínculos de respaldo, contradicción y derivación requieren antecedentes explícitos. No deducir causalidad ni contradicciones sociológicas desde una simple coincidencia textual.
8. **Autoridad humana.** Un agente puede detectar, derivar consecuencias dentro de reglas y recomendar. No puede aprobar por sí mismo conocimiento científico, alterar registros originales ni cambiar los criterios que gobiernan su actuación.
9. **Reflexividad.** Las reglas también son mediaciones que abren y cierran posibilidades de observación. Deben ser examinables, versionadas y revisables.
10. **Economía de recursos.** Utilizar la capacidad suficiente menos costosa, atendiendo a su pertinencia y límites. No realizar consultas generativas para tareas que puede resolver una comprobación local.

## 4. Arquitectura objetivo

```mermaid
flowchart TD
    H[Dirección y revisión humana] <--> O[Orquestador de capacidades]
    O <--> R[Registro de agentes y capacidades]
    O --> P[Políticas y permisos]
    O --> D[Ejecutor determinista]
    O -. futuro .-> S[Capacidades simbólico-relacionales ampliadas]
    O -. futuro .-> M[Capacidades matemáticas y estadísticas ampliadas]
    O -. futuro .-> G[Adaptador generativo]
    D --> K[Núcleo de objetos y relaciones versionados]
    S --> K
    M --> K
    G --> K
    D --> A[Resultados, procedencia y auditoría]
    S --> A
    M --> A
    G --> A
    A --> H
```

Las modalidades determinista, simbólico-relacional, matemática y generativa describen familias de capacidades. No requieren cuatro motores independientes ni cuatro microservicios. En particular, el razonamiento simbólico y los cálculos matemáticos pueden ser deterministas.

### 4.1. Componentes lógicos

| Componente | Responsabilidad | Alcance inicial |
|---|---|---|
| AgentRegistry | Definir roles, capacidades autorizadas y políticas | Un auditor activo; otros roles declarados como futuros |
| CapabilityRegistry | Registrar operaciones, versiones, entradas, resultados y requisitos | Capacidades de auditoría local |
| KnowledgeSnapshot | Proporcionar una vista inmutable de los registros examinados | JSON versionado y validado |
| RuleRegistry | Conservar reglas, fundamento, alcance, excepciones y estado | Reglas declaradas en código y metadatos versionados |
| DeterministicExecutor | Ejecutar capacidades sobre una instantánea autorizada | Python local, sin red |
| ResultValidator | Comprobar estructura, referencias, procedencia y límites | Validación determinista |
| Orchestrator | Seleccionar, ejecutar, evaluar y detener | Flujo explícito y acotado; sin worker autónomo inicial |
| ReviewQueue | Agrupar hallazgos y registrar decisiones humanas | Persistencia local; revisión de resultados, no verdad científica |
| AuditLog | Reconstruir entradas, reglas, ejecuciones y decisiones | Registro local persistente |
| ProviderAdapter | Separar ejecutores locales y futuros proveedores | Interfaz diseñada; sin llamadas externas en el MVP |

Reutilizar funciones puras y objetos pequeños antes de crear clases o módulos adicionales. Los nombres anteriores son responsabilidades y contratos, no una exigencia de crear diez servicios.

## 5. Desarrollo de roles agénticos

| Rol | Trabajo local formalizable | Capacidad interpretativa futura |
|---|---|---|
| Bibliotecario | Validar metadatos, localizar faltantes, detectar DOI duplicados y relaciones de dependencia explícitas | Pertinencia temática y evaluación de literatura |
| Analista | Organizar relaciones, patrones de codificación y distinciones registradas | Problematización, interpretación y conceptualización abierta |
| Metodólogo | Comprobar consistencia del diseño declarado, cobertura documentada, dependencias y condiciones de contraste | Pertinencia metodológica y rediseño de estrategias |
| Contradictor | Localizar contraevidencia, conflictos formalizados y límites de generalización declarados | Formular hipótesis rivales y nuevas interpretaciones |
| Auditor epistemológico | Verificar referencias, procedencia, vigencia, exclusiones y dependencias | Evaluar adecuación semántica de la fundamentación |

Solo el auditor debe implementarse como agente funcional en TCE-D01. Los restantes roles constituyen una cartera de desarrollo, no cinco procesos permanentes ni cinco modelos de IA.

## 6. Modelo de dominio mínimo

Implementar estructuras tipadas o esquemas equivalentes; no reproducir la totalidad del modelo de TrazaClara.

| Entidad | Datos esenciales |
|---|---|
| ObjectRef | ID estable, versión, tipo y ámbito/proyecto |
| KnowledgeObject | Referencia, contenido o valor estructurado, estado, procedencia, límites |
| EvidenceRelation | ID y versión, origen, destino, función, polaridad, estado de revisión, método, alcance, justificación y dependencias declaradas |
| DependencyRelation | Referencias vinculadas, tipo de dependencia y antecedente que la acredita |
| KnowledgeSnapshot | Identificador, versión, fecha de referencia, objetos, relaciones y huella del contenido canónico |
| AgentDefinition | ID, versión, propósito, capacidades, permisos, condiciones de activación y detención |
| CapabilityDefinition | ID, versión, método de ejecución, entrada/salida, reglas aplicables, costo y límites |
| RuleDefinition | ID, versión, fundamento, condición, excepciones, información requerida y limitaciones |
| AgentRun | ID, agente/capacidad, versiones, instantánea, reglas, procedencia, estado, resultados y consumo |
| Finding | ID, regla, tipo, referencias, observación, justificación, alcance, incertidumbre y acción recomendada |
| ReviewDecision | Resultado referido, decisión, razones, autor y fecha/versionado |

Los vínculos admitidos inicialmente incluyen `supports`, `contradicts`, `depends_on`, `derived_from` y `supersedes`, con semántica explícita para cada uno. La propagación por relaciones de dependencia no debe confundirse con inferencia lógica transitiva de verdad. El respaldo de una afirmación no se transmite automáticamente a todas las afirmaciones relacionadas.

### 6.1. Procedencia de ejecución

Registrar por separado:

- `simulation`: plantillas o demostraciones; nunca evidencia científica efectiva.
- `deterministic_local`: ejecución de reglas sobre datos suministrados.
- `transport_test`: prueba controlada de un adaptador; nunca inferencia externa.
- `external_provider`: futura ejecución efectivamente recibida de un proveedor.

La procedencia de ejecución y la procedencia de los insumos son dimensiones distintas. Un cálculo real sobre datos sintéticos sigue siendo un cálculo sobre datos sintéticos. La ausencia de costo API no implica ausencia de costos de cómputo o de trabajo humano.

### 6.2. Contrato de ejecución

La solicitud debe contener agente, capacidad y versiones; objetivo; referencia al snapshot y sujeto; selección de relaciones si existe; política autorizada y límites de recursos. El ejecutor no debe tener acceso de escritura al conocimiento de origen.

La respuesta debe permitir `findings_present`, `no_findings_within_scope`, `insufficient_information` o `needs_interpretation`. El estado técnico (`completed`, `failed`, `cancelled`, etc.) se registra aparte del resultado analítico. No se considera fallo que la operación no encuentre problemas. Se pueden devolver hallazgos parciales junto con limitaciones.

Ejemplo ilustrativo de salida (no constituye un resultado de investigación):

```json
{
  "schema_version": "1.0",
  "execution_origin": "deterministic_local",
  "agent": {"id": "epistemic_auditor", "version": 1},
  "capability": {"id": "audit_claim", "version": 1},
  "snapshot_ref": {"id": "fixture-demo", "version": 1},
  "subject": {"id": "claim-1", "version": 3},
  "status": "completed",
  "outcome": "findings_present",
  "findings": [
    {
      "rule": {"id": "AUD-004", "version": 1},
      "type": "shared_dependency",
      "refs": [{"id": "link-a", "version": 1}, {"id": "link-b", "version": 1}, {"id": "source-root", "version": 1}],
      "observation": "Dos relaciones de respaldo declaran una dependencia común.",
      "justification": "Las dos relaciones referencian la misma fuente primaria registrada.",
      "limitation": "No se ha evaluado la independencia de aspectos no registrados.",
      "recommended_action": "Revisar la independencia de los fundamentos."
    }
  ],
  "requires_human_review": true,
  "external_calls": 0,
  "api_cost": {"currency": "USD", "amount_micros": 0}
}
```

Los identificadores, campos y convenciones podrán ajustarse durante la implementación si se mantiene su semántica y se documenta el cambio. No almacenar una justificación inventada: en el ejecutor local debe derivarse de los hechos comprobados y de la regla aplicada.

## 7. TCE-D01 — Auditor epistemológico determinista

### 7.1. Objetivo

Examinar una afirmación versionada y sus relaciones registradas para identificar defectos de trazabilidad, condiciones de revisión y límites de fundamentación. El agente no juzga por sí solo la verdad de la afirmación ni reemplaza la interpretación sociológica.

### 7.2. Reglas iniciales

| ID | Regla | Resultado posible / límite |
|---|---|---|
| AUD-001 | Existencia y resolución de referencias | Referencia ausente o versión no resoluble; no inventar el objeto |
| AUD-002 | Vigencia | Referencia superada por una nueva versión; no invalidar automáticamente la histórica |
| AUD-003 | Procedencia y revisión | Insumo simulado, no verificado o relación pendiente; no utilizarlo como respaldo efectivo |
| AUD-004 | Dependencia común | Dos fundamentos declaran una fuente o antecedente compartido; independencia no acreditada |
| AUD-005 | Fundamentación multivaluada | Identificar respaldo, contraste, coexistencia o indeterminación por grupos de alcance comparable |
| AUD-006 | Selección parcial | Informar relaciones pertinentes excluidas de la selección y su polaridad registrada |
| AUD-007 | Alcance insuficiente o discrepante | Señalar dimensiones ausentes o diferencias explícitas de método/alcance; no resolver comparabilidad semántica automáticamente |
| AUD-008 | Ciclos de dependencia | Detectar ciclos en relaciones que tienen semántica de dependencia dirigida; no asumir que todo ciclo de relación es ilegítimo |
| AUD-009 | Impacto por actualización | Identificar objetos dependientes de un insumo actualizado, con rutas de relación y condición de revisión |
| AUD-010 | Insuficiencia de información | Registrar controles no evaluables y recomendar información adicional en lugar de fabricar un hallazgo |

Cada regla debe definir condiciones verificables, excepciones y una prueba negativa. Si la información requerida falta, devolver `unknown` o `not_evaluable` para ese control. Las relaciones favorables y contrarias de alcances distintos no se consideran automáticamente contradictorias. La comparabilidad inicial será explícita, basada en campos estructurados y declaraciones revisables, no en similitud de palabras.

### 7.3. Caso de prueba integrado

Construir un fixture sintético, etiquetado como tal, con una afirmación, dos publicaciones vinculadas a una misma fuente, una relación de contraevidencia registrada, dos alcances distintos y un antecedente actualizado. El auditor debe localizar únicamente las condiciones que las relaciones y sus versiones permiten acreditar.

Construir una variante del fixture en la que se elimine la dependencia común o se cambie la versión de un insumo. El resultado debe cambiar conforme a los datos. Si el auditor produce la misma advertencia con independencia de los datos, no satisface la finalidad del incremento.

### 7.4. Diferencia respecto de una función aislada

El aporte agéntico debe demostrarse mediante un flujo completo: recibe un objetivo, selecciona controles pertinentes dentro de sus permisos, ejecuta las reglas, evalúa si dispone de información suficiente, devuelve hallazgos con acciones posibles y termina o escala a revisión. Una función pura de comprobación sigue siendo útil; no es necesario llamarla agente si no necesita ese flujo.

## 8. Orquestación y autonomía

Comenzar con un flujo manual/supervisado: observar → diagnosticar → seleccionar capacidad → ejecutar → validar → registrar → recomendar/detener. No incorporar autonomía proactiva en el MVP.

- La selección inicial de capacidades se basa en el tipo de objeto, requisitos de entrada, reglas habilitadas y política del proyecto.
- Reservar la ejecución mediante una identidad idempotente vinculada a snapshot, agente, capacidad, reglas y parámetros. Una repetición deliberada debe tener una identidad de ejecución explícita; no confundirse con reintento.
- Separar resultados analíticos de decisiones y modificaciones del conocimiento.
- Usar una cola persistente solo cuando exista una necesidad efectiva; inicialmente una ejecución CLI síncrona es suficiente.
- Limitar recorridos relacionales por profundidad, cantidad de nodos y tiempo; detectar ciclos y detenerse de manera explícita.
- Cuando una cuestión excede las reglas disponibles, recomendar revisión humana o una capacidad interpretativa posterior. No llamar automáticamente a un LLM.

En una fase posterior, introducir capacidades habilitadas por evento: fuente revisada, nueva contraevidencia, concepto modificado o actualización de una relación. Los eventos podrán disparar diagnósticos, no cambios científicos automáticos. La autonomía delegada requerirá política explícita, presupuestos y mecanismos de pausa/cancelación.

## 9. Tecnología y estructura propuesta de carpeta

Usar Python 3.11 o superior, biblioteca estándar cuando sea suficiente, `dataclasses` o estructuras tipadas, `unittest`, SQLite para historial persistente y JSON como formato de intercambio. Elegir la versión exacta de Python según el entorno disponible y documentarla. No exigir un servidor web, Docker, Neo4j, Redis ni una base vectorial para el MVP. Introducir dependencias externas solo con justificación y versión fijada.

```text
tce-d/
  plan.md
  README.md
  AGENTS.md
  pyproject.toml
  src/tce_d/
    __init__.py
    domain.py
    contracts.py
    registry.py
    executor.py
    orchestrator.py
    storage.py
    cli.py
    agents/
      auditor.py
    rules/
      audit.py
    adapters/
      simulation.py
  schemas/
    snapshot.schema.json
    run.schema.json
  examples/
    synthetic_claim.json
  tests/
    test_contracts.py
    test_audit_rules.py
    test_executor.py
    test_orchestrator.py
    test_provenance.py
    test_persistence.py
  docs/
    ARCHITECTURE.md
    EPISTEMIC_CONTRACT.md
    RULE_CATALOG.md
    ACCEPTANCE_CRITERIA.md
    DEVELOPMENT_STATUS.md
    adr/
      0001-independent-core.md
```

La estructura es una propuesta, no un requisito de crear archivos vacíos o clases sin función. Codex puede simplificarla siempre que preserve la separación entre dominio, reglas, ejecución, persistencia y adaptadores. La modalidad `Simulation` se mantiene como fixture o adaptador explícito de pruebas, nunca como sustituto silencioso de la ejecución determinista.

## 10. Fases de desarrollo

| Fase | Entregable funcional | Condición de salida |
|---|---|---|
| F0 — Arranque | Repositorio independiente, contratos mínimos, ADR, comandos locales | Arranca y ejecuta pruebas sin TrazaClara, TheoGen o credenciales |
| F1 — Auditoría local | Snapshot, registro de reglas y auditor TCE-D01 | Reglas verificadas sobre casos positivos, negativos y desconocidos |
| F2 — Ciclo agéntico | Registro de agentes/capacidades, orquestación acotada, resultado y revisión | Selección justificada, abstención, idempotencia, persistencia y trazabilidad |
| F3 — Razonamiento relacional | Dependencias transitivas declaradas, detección de ciclos y análisis de impacto | Rutas explicables y límites de recorrido; sin inferencias de verdad no justificadas |
| F4 — Otros agentes locales | Bibliotecario y metodólogo; luego contradictor y analista | Cada rol demuestra trabajo efectivo y límites propios |
| F5 — Hibridación | Adaptador generativo y escalamiento según necesidad | Comparaciones reproducibles, autorización externa y control de costos |
| F6 — Reflexividad y adaptación | Evaluación de reglas, estrategias y perspectivas; activación controlada | Resultados de experimentos sustentan las modificaciones de reglas y autonomía |

F0–F2 constituyen el primer mandato. F3–F6 son fases futuras, no autorización para desarrollar toda la hoja de ruta de una vez. Si un caso de F1 necesita un recorrido relacional sencillo, implementarlo localmente sin adelantar un motor general de grafos.

## 11. Validación y criterios de aceptación del primer mandato

| Nº | Prueba | Resultado exigido |
|---|---|---|
| AC01 | Independencia | Ejecución y pruebas sin instalaciones ni credenciales de los proyectos de referencia |
| AC02 | Dependencia de datos | Cambiar un antecedente modifica únicamente los hallazgos afectados |
| AC03 | Reproducibilidad | Mismo snapshot, reglas, parámetros y fecha de referencia producen hallazgos equivalentes y orden canónico estable; IDs y marcas temporales de ejecución pueden variar |
| AC04 | Referencias | Detectar referencias ausentes, antiguas y ajenas al ámbito; no mezclar versiones |
| AC05 | Fundamentación | Conservar respaldo y contraste comparable; separar alcances incompatibles |
| AC06 | Exclusiones | Una selección parcial informa contraevidencia pertinente omitida sin presentarse como revisión exhaustiva |
| AC07 | Dependencias | Reconocer antecedentes compartidos sin afirmar independencia donde no hay información |
| AC08 | Incertidumbre | Datos insuficientes producen controles no evaluables, no falsa certeza |
| AC09 | Abstención y normalidad | Un caso sin problemas produce resultado válido sin hallazgos, no un evento obligatorio |
| AC10 | Aislamiento | Ejecutar no altera el snapshot ni los objetos de origen; revisión humana separada |
| AC11 | Procedencia | Distinguir simulación, datos sintéticos y procesamiento efectivo; el costo API generativa es cero |
| AC12 | Trazabilidad | Cada hallazgo recupera regla versionada, referencias, justificación y límites |
| AC13 | Seguridad | No red, secretos, lecturas externas arbitrarias ni escritura fuera del almacenamiento autorizado; rechazar entradas inválidas |
| AC14 | Recuperación | Repetir una solicitud idempotente no duplica resultados; reinicio conserva historial |
| AC15 | Límites | Recorridos cíclicos o excesivos terminan con un estado y una explicación |
| AC16 | Utilidad | El auditor distingue al menos dos estados contrastantes del fixture y propone acciones pertinentes verificables |

Preparar pruebas unitarias por regla y al menos un recorrido completo CLI. Probar persistencia y reapertura de registros. Los tests deben incluir casos donde no corresponda una advertencia, no solo casos diseñados para activar reglas. No confundir cobertura de pruebas con validación científica.

Comandos orientativos a implementar y documentar:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python -m tce_d.cli audit --snapshot examples/synthetic_claim.json --subject claim-1 --version 3
```

## 12. Programa de investigación reflexiva (posterior al MVP)

Una vez que TCE-D01 tenga resultados reproducibles, diseñar un protocolo independiente que compare auditorías deterministas, generativas e híbridas sobre los mismos casos y contratos. No modificar LRC-001-A de TrazaClara Research ni utilizar sus permisos o presupuestos.

Preguntas: ¿qué condiciones reconocen las reglas?, ¿qué problemas semánticos permanecen invisibles?, ¿qué aporta un LLM al análisis estructurado?, ¿qué omisiones o falsas advertencias introduce cada modalidad?, ¿cuánto esfuerzo humano y computacional exige cada una?

Mantener constante el corpus cuando la pregunta comparativa lo exija; versionar reglas y contexto; definir unidades de análisis y criterios previos; conservar resultados desfavorables, abstenciones y fallos. Examinar fidelidad, trazabilidad, pertinencia, cobertura de hallazgos, falsos positivos, costo y tiempo por separado. No sumar los criterios en un índice universal de inteligencia o validez científica.

La comparación deberá estudiar las reglas del motor determinista como mediaciones sociotécnicas. Cambiar una regla, una clasificación o un umbral puede modificar lo que el sistema identifica como problema. La transparencia de una regla facilita su examen, pero no demuestra su neutralidad.

No ejecutar inferencias externas sin autorización independiente de proveedor, modelo, contexto, recursos y presupuesto. El diseño de un experimento no equivale a su autorización ni a sus resultados.

## 13. Mandato de trabajo para Codex

1. Leer `plan.md` y revisar la carpeta de trabajo. Si existe código, preservar cambios previos y registrar la línea base. Si está vacía, inicializar la estructura mínima necesaria.
2. Establecer el contrato epistemológico, la ADR de independencia y los criterios de aceptación antes de ampliar funcionalidades.
3. Implementar F0 y un corte vertical de TCE-D01: snapshot → auditor → reglas → resultado → registro → revisión.
4. Completar el conjunto inicial de reglas y sus pruebas, sin generar hallazgos artificiales ni usar plantillas como demostración de análisis efectivo.
5. Incorporar la orquestación mínima F2 solo después de verificar el corte vertical. No crear servicios, frameworks ni agentes adicionales sin necesidad comprobada.
6. Ejecutar las pruebas y el recorrido CLI. Registrar versión del entorno, comandos, resultados, fallos, decisiones y limitaciones en `docs/DEVELOPMENT_STATUS.md`.
7. Entregar un resumen de implementación con correspondencia requisito → archivo/función → prueba → resultado. Distinguir implementado y verificado, implementado sin verificar, parcial, diseñado y bloqueado.
8. Detener el primer mandato al alcanzar F2 o si aparece un bloqueo que no pueda resolverse de forma segura. Presentar el siguiente incremento recomendado; no iniciar F3–F6 automáticamente.

Codex puede adoptar decisiones locales reversibles, elegir nombres y simplificar módulos sin solicitar aprobación por cada detalle. Debe solicitar decisión explícita cuando se afecten el propósito epistemológico, las políticas de seguridad, la autoridad científica, los gastos, la transmisión de información, la publicación o modificaciones irreversibles. No realizar llamadas pagadas, desplegar servicios ni modificar repositorios externos dentro de este mandato.

## 14. Entrega esperada y criterio de cierre

La entrega debe incluir código ejecutable, README de instalación y uso, contratos, catálogo versionado de reglas, fixture sintético, suite de pruebas, historial persistente, una salida de auditoría reproducible y la matriz de aceptación.

**TCE-D01 se considera funcionalmente validado cuando un auditor local realiza una operación analítica efectiva y explicable, cambia sus resultados cuando cambian los antecedentes, puede abstenerse y conserva la revisión humana, sin depender de un LLM ni de TrazaClara Research.** Esto no equivale a validar la verdad de sus afirmaciones ni a demostrar inteligencia general.

### Decisiones y límites de esta propuesta

- La independencia del proyecto, Python/SQLite/CLI, las diez reglas iniciales y la secuencia de fases son decisiones de diseño propuestas para ratificación; no estados constatados del código.
- El punto de partida conceptual es la auditoría de la clase `Simulation` y las capacidades formalizadas en TrazaClara Research. Este plan no incluye una copia de ese código ni presupone acceso a sus archivos locales.
- TCE-D es un nombre provisional. Se puede conservar aunque cambie el nombre de la carpeta o del producto, manteniendo identificadores de contrato y versiones.
- La validación de capacidades generativas y el programa LRC de TrazaClara continúan por separado, sujetos a sus propias decisiones y autorizaciones.
