# TCE-CAL-001 — Primera observación empírica del motor cognitivo
## TrazaClara Research

Referencia GitHub: 1070c4224d400c233103c327c519952bcde640f6.

## 1. Objetivo prioritario

Obtener evidencia empírica del funcionamiento real de TrazaClara Research mediante una única ejecución de OP01.

La finalidad de este incremento es experimental. No desarrollar nuevas funcionalidades salvo las modificaciones mínimas indispensables para registrar y aplicar una autorización excepcional, preservar los controles existentes y capturar evidencia.

## 2. Preservación

Mantén intactos LRC-001-A v0.2, E01, el manifiesto, las condiciones A y B, el orden preregistrado y sus huellas.

LRC-001-A permanece en NO-GO.

Preserva todas las versiones históricas de VEE-002.

No integres TCE-D ni TheoGen en este incremento.

## 3. Solicitud de calibración

Utiliza la solicitud ordinaria OP01 cuya huella es:

ce018c7071c5bff1e06414fc2dc4fcaee2eead98f57f9dca3529fdb0c3b14638

Conserva exactamente el cuerpo autorizado.

Comprueba que corresponde al deployment Azure GPT-6.2 Sol, versión 2026-11-17, East US, Data Zone Standard.

Verifica la configuración efectiva antes de ejecutar.

No cambies el modelo, objetivo, instrucciones, pasajes, esquema de salida ni parámetros de generación.

## 4. Incertidumbres aceptables para la calibración

La ausencia de tarifa contractual efectiva y de tokenización previa acreditada constituye una incertidumbre técnica que puede estudiarse mediante una ejecución excepcional.

Prepara una autorización que distinga:

- Tarifa pública de referencia.
- Tarifa contractual desconocida.
- Tamaño en bytes.
- Estimación previa de tokens.
- Consumo observado.
- Reserva monetaria nominal.
- Riesgo económico residual.

No registres valores estimados como valores comprobados.

La excepción debe tener alcance exclusivo TCE-CAL-001, vigencia limitada y un solo uso.

Requiere aprobación humana explícita.

## 5. Condiciones económicas propuestas

- Una sola llamada.
- Reserva nominal máxima: USD 0,10.
- Entrada: contexto exacto congelado.
- Salida máxima: 4.000 tokens, incluyendo razonamiento.
- Costo de referencia: USD 0,0572 para 6.000 tokens de entrada y 4.000 de salida.
- Cero reintentos automáticos.
- Sin herramientas externas.
- Sin contratación de capacidad adicional.

La autorización debe reconocer que la facturación efectiva podría diferir de la estimación.

No aumentes automáticamente los límites.

Si el investigador no acepta el riesgo residual, conserva NO-GO.

## 6. Ejecución desde TrazaClara

Reutiliza el motor cognitivo, GuardedProvider, el orquestador y los mecanismos de reserva existentes.

No eludas la infraestructura mediante una llamada directa no gobernada.

Verifica nuevamente permisos, huella y configuración antes de la transmisión.

Realiza una sola llamada cuando exista una autorización válida.

Si la entrega resulta incierta, conserva la reserva y detén la ejecución.

## 7. Captura de evidencia

Conserva localmente:

- Fecha y hora de ejecución.
- Commit y versiones de componentes.
- Configuración del deployment antes y después.
- Solicitud exacta.
- Huella.
- Identificador de reserva.
- Identificadores de Azure.
- Estado HTTP.
- Respuesta observable del proveedor y salida analítica disponible.
- Modelo y versión devueltos.
- Consumo original y normalizado.
- Latencia.
- Costo estimado.
- Costo calculado a partir del consumo.
- Costo conciliado, cuando esté disponible.
- Resultado de cada validación.
- Errores y limitaciones.

Preserva la evidencia de respuestas inválidas, incompletas o rechazadas antes de descartar su contenido analítico.

No almacenes credenciales ni solicites acceso a razonamientos privados del modelo.

## 8. Evaluación técnica

Distingue:

- Solicitud rechazada antes de la inferencia.
- Entrega incierta.
- Respuesta incompatible.
- Inferencia externa con salida inválida.
- Inferencia externa con resultado cognitivo válido.

Registra cada caso con su procedencia efectiva.

No confundas una respuesta HTTP exitosa con una validación epistemológica.

## 9. Evaluación sociológica

Cuando exista una salida analítica evaluable, examina:

- Fidelidad documental.
- Problematización de la pregunta.
- Reproducción de categorías introducidas.
- Transformaciones conceptuales.
- Emergencia relativa de distinciones.
- Supuestos.
- Contraevidencia y alternativas.
- Omisiones.
- Consecuencias investigativas.

Conserva el resultado fuera de las seis observaciones de LRC-001-A.

No incorpores automáticamente KnowledgeEvents.

## 10. Entrega prioritaria

Genera docs/TCE-CAL-001.md y un registro local versionado de evidencia.

El informe debe presentar:

1. Condiciones previas.
2. Autorización efectiva.
3. Resultado de la llamada, si fue autorizada y realizada.
4. Evidencia tecnológica.
5. Salida cognitiva íntegra disponible.
6. Limitaciones observadas.
7. Evaluación de los bloqueos de LRC-001-A.
8. Próxima decisión humana.

No inicies otro incremento arquitectónico.

Si existe un bloqueo material, documenta exactamente cuál es, qué evidencia lo acredita y qué decisión permite resolverlo.

El criterio de éxito es obtener evidencia verificable del comportamiento real de la plataforma, incluso cuando revele una incompatibilidad o limitación.