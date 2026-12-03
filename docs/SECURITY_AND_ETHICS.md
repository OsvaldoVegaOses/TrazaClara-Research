# Seguridad y ética

El servicio escucha en 127.0.0.1. La API usa tokens locales suministrados por entorno y verifica membresía antes de leer o modificar un proyecto. El navegador mantiene el token en memoria. Los agentes carecen de credenciales de revisión. El simulador trata las fuentes como datos, carece de herramientas externas y la interfaz muestra el texto como texto plano.

La política local conserva todas las versiones. La eliminación selectiva, los plazos de retención y los flujos de anonimización esperan diseño e implementación antes de manejar material sensible. El responsable local controla acceso al archivo SQLite y a sus copias, que contienen datos en claro. No se almacenan razonamientos privados de modelos. El MVP está orientado a datos exploratorios locales y a pruebas aisladas.

Las ejecuciones de agentes guardan únicamente campos admitidos por el contrato normalizado. Los resultados de triangulación y las operaciones formales siguen sujetos a revisión. Las referencias a evidencias, decisiones y linaje se resuelven bajo el identificador de proyecto autenticado.
