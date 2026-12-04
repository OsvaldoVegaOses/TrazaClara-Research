# Arquitectura

La web estática consume JSON en loopback. TrazaClara se instala y ejecuta con su propio backend Python y SQLite. El núcleo epistemológico conserva versiones y decisiones. TCE recibe solicitudes de operación y devuelve propuestas. El orquestador adaptativo selecciona operaciones, aplica permisos y coordina reservas. [ADR 0004](adr/0004-motor-cognitivo-y-orquestador.md).

## Inspección local

TrazaClara comenzó vacío, sin Git ni pruebas. TheoGen estaba en am2-083d-obs-r2-local, HEAD 14b4bc4, con cambios y archivos locales. La lectura incluyó README, instrucciones del frontend, requirements, rutas de modelos y migraciones, documentación de arquitectura, el ADR de actores, el router de modelos, el servicio de operaciones y pruebas asociadas. La validación focal del router pasó 3 casos con una advertencia de configuración de Qdrant. El Docker instalado carecía de daemon accesible y psql no estaba en PATH.

TheoGen usa Next.js, FastAPI, SQLAlchemy/PostgreSQL, Celery, proveedores de IA, Neo4j y Qdrant. Su router combina configuración y registro de herramientas del backend histórico. La inspección se conserva como antecedente de diseño. La reutilización selectiva requiere una interfaz desacoplada y justificación mediante ADR.

[ADR inicial](adr/0001-persistencia-y-orquestacion.md).

CE-002 y CE-003 usan las migraciones SQLite 2 y 3 sobre las tablas transaccionales existentes. La API conserva los cuerpos de los registros previos. [ADR de evidencia y operaciones](adr/0002-evidencia-y-operaciones.md).

La migración SQLite 4 incorpora perfiles por objeto, constituciones, ciclos, búsquedas y roles de membresía. Los conectores de bibliografía normalizan metadatos. Los adaptadores cognitivos implementan una interfaz propia de TrazaClara. [Motor cognitivo](COGNITIVE_ENGINE.md).
