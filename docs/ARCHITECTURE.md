# Arquitectura

La web estática consume JSON en loopback. El backend aplica autorización, reglas de dominio y permisos antes de guardar. SQLite conserva las versiones y coordina escritores en una transacción. La inversión de dependencias del orquestador permite probar el límite del futuro adaptador de TheoGen sin llamadas externas.

## Inspección local

TrazaClara comenzó vacío, sin Git ni pruebas. TheoGen estaba en am2-083d-obs-r2-local, HEAD 14b4bc4, con cambios y archivos locales. La lectura incluyó README, instrucciones del frontend, requirements, rutas de modelos y migraciones, documentación de arquitectura, el ADR de actores, el router de modelos, el servicio de operaciones y pruebas asociadas. La validación focal del router pasó 3 casos con una advertencia de configuración de Qdrant. El Docker instalado carecía de daemon accesible y psql no estaba en PATH.

TheoGen usa Next.js, FastAPI, SQLAlchemy/PostgreSQL, Celery, proveedores AI, Neo4j y Qdrant. Son candidatos para reutilizar los contratos de adaptación a proveedores, idempotencia y migraciones. El router importa configuración y registro de herramientas del backend histórico. Acoplarlo ahora introduciría inicialización y dependencias ajenas al flujo. No se importó ni modificó código de TheoGen.

[ADR inicial](adr/0001-persistencia-y-orquestacion.md).

CE-002 y CE-003 usan las migraciones SQLite 2 y 3 sobre las tablas transaccionales existentes. La API conserva los cuerpos de los registros previos. [ADR de evidencia y operaciones](adr/0002-evidencia-y-operaciones.md).
