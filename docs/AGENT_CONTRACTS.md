# Contratos de agentes

| Rol | Entrada autorizada | Propósito |
| --- | --- | --- |
| Bibliotecario | Fuente registrada | Localizar faltantes bibliográficos |
| Analista | Reflexión | Delimitar una pregunta |
| Metodólogo | Hipótesis | Precisar condiciones de contraste |
| Contradictor | Controversia | Considerar alternativas |
| Auditor epistemológico | Afirmación | Examinar referencias |

El adaptador local solo recibe el registro del proyecto autorizado y sus referencias normalizadas. Carece de acceso a red, archivos y escritura directa. Devuelve las colecciones estructuradas de fuentes, objetos, relaciones, eventos, contraevidencia, incertidumbres, limitaciones y acciones. Se validan forma de salida, identidad asignada por el servidor, referencias, límite de eventos y revisión requerida. Se registran modelo, versión de instrucciones, costo y resultado. Objetos y relaciones sugeridos carecen de materialización automática. Los otros ocho roles se mantienen en el backlog.

En CE-002, la asistencia simulada del caso integra controles de pertinencia, comparación de metadatos, contraste y auditoría. La participación de agentes queda diferenciada de la revisión humana y la independencia declarada de los insumos.

En CE-003, el catálogo establece una relación de muchos a muchos entre agentes y operaciones. Analista y metodólogo pueden simular OP01. Bibliotecario, contradictor y auditor pueden simular OP17. Las demás autorizaciones del catálogo delimitan el diseño y las operaciones que podrían ejecutar adaptadores futuros. La modalidad manual cuenta con los siete contratos funcionales.

TCE-001 reutiliza la misma interfaz para analista y metodólogo en OP01 y para analista en OP05. El catálogo declara propósito y operaciones habilitadas. La solicitud fija perspectiva, insumos, restricciones, herramientas y presupuesto para cada ejecución. La configuración completa de perfiles reutilizables por agente sigue pendiente. El resultado requiere revisión humana. [Contrato de ejecución y salida](COGNITIVE_ENGINE.md).

Una observación atribuida a un agente requiere una ejecución versionada que incluya al objeto observado. La aplicación conserva la procedencia simulada y registra los puntos ciegos como propuestas. Los movimientos CE-004 recomiendan operaciones y reservan su ejecución y revisión a las rutas autorizadas. [Segundo orden](SECOND_ORDER_OBSERVATION.md).
