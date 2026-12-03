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

La prueba HTML usa Playwright como dependencia opcional de verificación. Ejecute `node tests/browser.cjs` desde este directorio. Si dispone de una instalación local de Playwright o Chromium en otra ruta, indique `TRAZACLARA_PLAYWRIGHT` y `TRAZACLARA_CHROMIUM`. La prueba crea una base temporal y genera su propio token.
