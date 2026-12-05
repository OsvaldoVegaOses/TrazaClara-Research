# LRC-001-E01 · Ejecución experimental gobernada

**Estado actual: NO-GO.** Este protocolo de ejecución complementa el diseño exploratorio v0.2. El manifiesto v2, la matriz, los cuerpos y el orden de asignación se conservan tal como quedaron en el commit `c7e4df588202fff3bf39ad8bea49635d7ec43780`. [Diseño v0.2](../../contracts/LRC-001-A.md) · [Preregistro](experimento.json)

## Perfiles congelados

La aplicación comprueba la huella canónica del manifiesto y las huellas de ambos cuerpos. Reconstruye la condición A desde las versiones autorizadas del proyecto mediante el constructor de contexto de TCE-002 y exige coincidencia byte por byte antes de seleccionar A o B. La condición proviene del lugar preregistrado. La interfaz de ejecución recibe únicamente el lugar y, al autorizar, el identificador del permiso configurado localmente.

| Bloque | Primer lugar | Segundo lugar |
| --- | --- | --- |
| 1 | R01 · B | R02 · A |
| 2 | R03 · A | R04 · B |
| 3 | R05 · B | R06 · A |

- A conserva `ce018c7071c5bff1e06414fc2dc4fcaee2eead98f57f9dca3529fdb0c3b14638`.
- B conserva `f16f82c42a98e4686f9fe0bc3507da9dd50e7b3394e9ba0005062c4c8a5edeef`.

Cada permiso liga proyecto, responsable, proveedor, modelo, versión del modelo, OP01 v1, constitución, experimento, versión del protocolo, condición, lugar, huella, límites monetarios y de tokens, moneda y vigencia. La pregunta, objetivo, pasajes, documentos, localizadores, orden y esquema se cotejan contra el perfil congelado. Cada llamada se construye desde esos insumos. Las salidas de las repeticiones y la memoria del proveedor quedan fuera de las solicitudes posteriores.

## Ámbitos y registro

| Ámbito | Registro |
| --- | --- |
| Calibración TCE-002 / VEE-002 | El alcance de calibración y la referencia al ciclo permanecen en su ruta ordinaria. Cualquier primera inferencia de VEE-002 queda fuera de los seis lugares y de su presupuesto. |
| Operaciones científicas ordinarias | Mantienen el orquestador, el presupuesto del proyecto, sus permisos y su cola de revisión. |
| Piloto LRC-001-A | Los lugares, reservas y salidas se almacenan en un ámbito privado de las tablas versionadas existentes. Los permisos del proyecto autorizan las acciones. La API general del proyecto no expone esos registros. |
| Simulaciones y transporte de prueba | La simulación sigue su ruta ordinaria. Una prueba de transporte experimental usa un registro separado y conserva `execution_origin=transport_test`. No puede ocupar un lugar del registro de inferencias externas ni adquirir autoridad científica. |

## Presupuesto y control de entrada

La política preparada fija **USD 0,10 por repetición** y **USD 0,60 en total**, en millonésimos de USD. Prevé una llamada por lugar y cero reintentos automáticos. La autorización verifica la tarifa vigente del despliegue y debe tener vigencia igual o inferior a la aprobación del presupuesto. La reserva de cada lugar se decide dentro de una transacción exclusiva y la operación del proveedor se ejecuta una vez fuera de ella. El débito de un resultado válido usa el costo informado y validado. Ante un resultado dudoso, se conserva como mínimo la cota reservada y se registra cualquier costo informado superior.

El tamaño UTF-8 y su margen solo comprueban bytes. El límite operativo se mantiene en 6.000 tokens de entrada y 4.000 de salida. Para procedencia externa, la implementación exige un registro local de verificación del despliegue asociado a cada huella, con método, versión, referencia, vigencia y cota de tokens. Un conteo de prueba o de un tokenizador local sin envoltorio verificado sirve únicamente para pruebas de transporte. Actualmente falta evidencia de que exista un conteo previo compatible y verificable para este despliegue. Si no puede acreditarse la cota, el piloto permanece bloqueado sin usar una llamada pagada como prueba preliminar.

El recibo conserva los campos de uso normalizado, el objeto de uso original cuando llega del proveedor, identificadores, versión devuelta, nivel de servicio y costo. El razonamiento ya incluido en salida se factura una sola vez. El perfil mantiene las comprobaciones de consumo y caché de TCE-002 y exige que la respuesta identifique el modelo versionado. Si Azure devuelve únicamente el alias, la ejecución pasa a revisión técnica con su recibo.

## Estados y recuperación

| Estado | Efecto |
| --- | --- |
| `planned` | Lugar preregistrado sin permiso asociado. |
| `authorized` | Un responsable vinculó un permiso válido. Antes de reservar se vuelven a comprobar ámbito, contexto, vigencias y presupuesto. |
| `reserved` | Lugar y permiso consumidos para un único intento. Las solicitudes concurrentes recuperan el registro existente. |
| `completed` | Respuesta con esquema y referencias válidos y recibo aceptado. La abstención cognitiva es un resultado de esta clase. La evaluación humana queda pendiente. |
| `interrupted` | Entrega incierta, excepción del proveedor o caducidad de la reserva. Se preserva el lugar, la procedencia, el débito y el recibo disponible. Una respuesta tardía puede agregarse sin reabrir el lugar. |
| `review_required` | Fallo técnico, salida inválida o consumo sin verificar. Se conserva el uso disponible y el piloto queda detenido. |

Las salidas estructuradas conformes al esquema se conservan completas y se hashean en JSON canónico, incluso si después fallan la validación de referencias. Las propuestas de KnowledgeEvent permanecen en el resultado experimental. La evaluación humana solo registra juicios sobre ese resultado. La implementación no habilita saltos, reposiciones ni nuevos lugares. Cualquier repetición adicional exige una decisión explícita, su documentación como desviación y un procedimiento posterior autorizado.

## Evaluación con cegamiento parcial

El responsable custodia la correspondencia y genera una sola vez el paquete al finalizar el piloto o quedar detenido con algún resultado válido. El paquete incluye alias independientes, salidas válidas en otro orden y pregunta, objetivo y corpus comunes. Excluye los permisos, huellas, identificadores de ejecución, orden original, instrucciones específicas, datos de consumo y etiquetas de condición. Se emplea una identidad revisora distinta de la custodio. El contenido de una salida puede permitir inferir su condición.

Cada evaluación conserva valores `0`, `1`, `2` o `NE` por criterio, justificaciones y unidades con puntero JSON, rango y texto literal verificable. Una omisión sin literal se justifica con el alcance observado y los antecedentes en el criterio. Antes de la revelación se registra la conjetura, confianza y justificación. La custodia solo se abre cuando al menos una persona revisora ha evaluado cada alias. Las rectificaciones conservan versión, motivo y procedencia instructiva. La matriz se interpreta descriptivamente por criterio, sin índice agregado. [Matriz v0.2](matriz-mediaciones.md)

## Interfaz de la aplicación

Ruta base `/api/projects/piloto-futuro-restringido/experiments/LRC-001-A`. Los POST operan únicamente sobre identidades autenticadas.

| Método y ruta relativa | Acción |
| --- | --- |
| GET en la base | El responsable consulta el plan y el estado de sus lugares. |
| POST `/{lugar}/authorize` | Vincula un permiso local mediante el campo `grant`. |
| POST `/{lugar}/run` | Pide la reserva y ejecución del lugar. Recibe un objeto JSON vacío. |
| GET `/{lugar}/result` | Consulta de custodia de la salida y recibo. |
| POST / GET `/packet` | La custodia genera el paquete y la identidad revisora lo exporta. |
| POST `/evaluations/{alias}`, GET `/evaluations` | Registra evaluación o rectificación y recupera el historial del revisor. |
| POST `/reveal`, GET `/conditions` | El responsable documenta la revelación. El revisor accede a condiciones e instrucciones después de ese acto. |

La opción de servidor `--lrc001-config` lee un archivo local fuera de la interfaz pública. Sus campos son `budget` (responsable, referencias de aprobaciones, vigencia y tope agregado), `tariff` (tarifa efectiva vigente compatible con TCE-002), `input_checks` (verificaciones por huella) y `grants` (permisos individuales con campo `experiment`). La configuración de calibración se mantiene en `--tce002-config`. Esta entrega no incluye un archivo de activación ni emite permisos.

[Registro de implementación, aceptación y ficha de GO](LRC-001-E01_IMPLEMENTATION.md)
