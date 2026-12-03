# ADR 0001 · Persistencia y orquestación local

Se adopta SQLite como registro canónico de la instancia local del MVP. La biblioteca estándar permite reproducir el flujo en el entorno inspeccionado sin servidor de base de datos. Se guardan snapshots versionados y se serializan incorporaciones y decisiones mediante una transacción de escritura. PostgreSQL es el destino para una instancia multiusuario. El diseño deberá trasladar garantías de integridad y aislamiento a migraciones y pruebas específicas.

Se adopta ejecución explícita de tareas sobre una cola persistida y una máquina de estados. LangGraph se reconsiderará cuando existan flujos dependientes y recuperación que justifiquen introducirlo. Neo4j y Qdrant serían proyecciones reconstruibles. Se difieren Redis y almacenamiento de objetos hasta que exista una carga que los requiera.
