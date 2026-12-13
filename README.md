# TrazaClara Research

MVP local de investigación social con memoria versionada y revisión humana.

Requiere Python 3.11 o posterior. No requiere instalar paquetes.

```powershell
$env:TRAZACLARA_TOKEN = python -c "import secrets; print(secrets.token_urlsafe(32))"
python -B server.py --seed
```

Abra http://127.0.0.1:8765. Use el token del entorno local. El piloto es exploratorio y los agentes están simulados. `TRAZACLARA_DB` selecciona el archivo SQLite. El arranque aplica la migración inicial mediante `PRAGMA user_version`. `TRAZACLARA_USERS` admite un objeto JSON de identidades y tokens distintos de al menos 32 caracteres.

```powershell
python -B -m unittest discover -s tests -v
node --check web/app.js
```

Consulte el [estado del desarrollo](docs/DEVELOPMENT_STATUS.md) y la [arquitectura](docs/ARCHITECTURE.md).

El escritorio integrado UX-001 se ejecuta desde `frontend/` con Node.js y Vite. [Arranque y alcance de UX-001](docs/UX-001_IMPLEMENTATION.md).

En Windows, inicie el backend y el frontend juntos desde la raíz con:

```powershell
.\start-trazaclara.ps1
```

El script abre una consola para cada servicio, genera un token local si `TRAZACLARA_TOKEN` no está definido y muestra las direcciones y credenciales de acceso. Inicie con `.\start-trazaclara.ps1 -Seed` para cargar los datos de demostración. Cierre ambas consolas para detener los servicios. El modo de agentes sigue siendo simulado.

En **Biblioteca** del frontend React se pueden importar PDF, DOCX y TXT, incluidos los archivos preparados en `data/biblioteca/00_entrada/`. El repositorio documental es local y su raíz se configura con `TRAZACLARA_DATA_DIR`. [Instalación, almacenamiento y flujo de BIB-001](docs/BIB-001.md).

En **Fuentes** se pueden consultar Crossref y OpenAlex con una consulta pública confirmada y registrar fichas seleccionadas. En **Orquestador**, una constitución AU1 permite diagnosticar el proyecto y evaluar los pasajes de un ciclo bibliográfico. En **Operaciones**, TCE-001 permite preparar OP01 u OP05 para ejecución simulada y revisión humana. [Estado de aceptación](docs/CONTRACT_STATUS.md).

En **Fuentes**, registre un resumen o texto completo de una fuente existente, o recupere una publicación abierta por PMCID. Abra el contenido y confirme un pasaje con localizador. Vincúlelo a una pregunta para evaluarlo en **Orquestador**. El ciclo conserva la abstención previa y puede preparar una alternativa simulada dentro del presupuesto de la constitución. [Continuidad VEE-002](docs/contracts/VEE-002.md).

En **Complejidad**, registre un perfil epistemológico, incertidumbres, observaciones y relaciones situadas. La sección conserva las alternativas de una recomendación para revisión humana. [Marco de complejidad](docs/COMPLEXITY_FRAMEWORK.md).

Para cargar el piloto bibliográfico en el arranque, use `python -B server.py --seed-vee`.
En el proyecto **El futuro restringido**, abra **Avances propuestos** y busque **VEE-001**.
La propuesta incluye pasajes para inspección y queda pendiente de decisión humana.
Para abrir la base separada del piloto cuando esté disponible localmente, defina
`$env:TRAZACLARA_DB = (Resolve-Path .\vee001.sqlite3).Path` antes de arrancar el servidor.

La prueba HTML usa Playwright como dependencia opcional de verificación. Ejecute `node tests/browser.cjs` desde este directorio. Si dispone de una instalación local de Playwright o Chromium en otra ruta, indique `TRAZACLARA_PLAYWRIGHT` y `TRAZACLARA_CHROMIUM`. La prueba crea una base temporal y genera su propio token.
