# ADR 0003 · Reserva de tareas y vigencia del conocimiento

La cola conserva los intentos como versiones de una tarea. La reserva identifica el intento, el vencimiento, el contexto y el adaptador. El proveedor se ejecuta fuera de la transacción. El cierre verifica que el intento siga vigente y materializa las propuestas en una sola transacción. Una simulación puede recuperarse tras vencer la reserva. Cuando una llamada real queda en estado incierto se registra la necesidad de revisión. La recuperación no ofrece una garantía de ejecución única en servicios externos.

La vigencia es una proyección del historial de objetos, eventos y relaciones. Los registros previos con estado histórico `working` se interpretan mediante el vínculo al evento de incorporación. Un evento superado o una nueva versión retiran la vigencia de la versión anterior. Las contradicciones activas marcan la versión como controvertida y conservan la decisión previa. Los documentos históricos se preservan.

La incorporación formal exige una transición a revisión del evento y la revisión de sus operaciones de fundamento. Los enlaces con base empírica se validan contra el nivel, naturaleza y procedencia del insumo. Las relaciones preexistentes ya aceptadas se conservan como historial y quedan para eventual revisión humana. Las propuestas anteriores se validan con las reglas actuales al intentar aceptarlas.
