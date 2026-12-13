# UX-001 · Entorno integrado de investigación

El frontend React, TypeScript y Vite se encuentra en `frontend/`. Consume el backend Python actual a través de un proxy local de Vite y usa las identidades de TrazaClara. Las vistas se organizan en navegación, espacio de trabajo e inspector contextual. En pantallas reducidas el inspector se ubica debajo del espacio, con foco y retorno al control que abrió el objeto.

## Arranque local

Requiere Python para el servidor, Node.js 20.19 o 22.12 en adelante y npm. Configure una identidad autorizada en el backend siguiendo el README. `TRAZACLARA_DB` selecciona la base. Para inspeccionar la calibración y C01, use la copia de revisión `vee002-c01.sqlite3` si está disponible en el equipo y una identidad que tenga acceso al proyecto, por ejemplo `local` en esa copia. Use `--seed-vee` con una base de trabajo nueva para el piloto bibliográfico VEE-001. [Configuración del servidor](../README.md).

Desde la raíz y en una terminal con la identidad configurada

```powershell
python -B server.py
```

Desde `frontend/`, en otra terminal

```powershell
npm ci
npm run dev
```

Abra `http://127.0.0.1:5173` e indique el token de la identidad. El token se usa como `Bearer` y queda en memoria hasta cerrar o recargar la sesión. Para un servidor en otro puerto, defina `TRAZACLARA_API` en la terminal de Vite. `npm run build` compila a `dist/` y `npm run preview` permite validar la compilación con el mismo proxy. Un despliegue estático necesitará enrutar `/api` al backend en el mismo origen.

## UX-001.1 · Creación y gestión inicial de proyectos

Una identidad autenticada que todavía no tiene proyectos puede usar **Crear mi primer proyecto**. El selector lateral ofrece **Nuevo proyecto** también cuando ya hay proyectos accesibles. El diálogo pide un nombre obligatorio y admite una descripción opcional. Al guardar, la sesión actualiza el selector, activa el proyecto y carga su Escritorio con los datos de la API. El proyecto comienza sin registros de investigación de ejemplo.

El diálogo permite cancelar antes de enviar y mantiene los campos si falla la creación. Durante el envío se bloquean nuevos envíos. Si el servidor confirma el guardado y falla la actualización del listado, el diálogo permite reintentar la consulta o abrir el proyecto ya guardado. El reintento de la consulta solo envía un GET. Si se pierde la respuesta del POST, el resultado puede ser incierto porque la API de creación carece de una clave de idempotencia.

La identidad se autentica con su token. Sus permisos provienen de la membresía en cada proyecto. Una identidad puede participar en varios proyectos con roles distintos, y un proyecto puede reunir a varias identidades como propietarias, investigadoras o revisoras. `Research.project()` guarda el proyecto, la membresía `owner` del creador y la actividad `project.created` en la misma transacción. Las membresías en otros proyectos conservan sus roles y permisos.

## Registro de preguntas de investigación

En un proyecto activo, **Nueva pregunta** abre el mismo formulario desde la tarjeta del Escritorio o desde **Cuaderno → Notas y preguntas**. El diálogo muestra el proyecto de destino y conserva el texto si falla el guardado. Al confirmar el registro, se actualizan las vistas del proyecto y el Cuaderno vuelve a mostrar todos los registros si había un filtro.

Propietarios e investigadores pueden registrar preguntas. Los revisores pueden consultarlas. El servidor guarda cada pregunta como objeto exploratorio de procedencia interna con versión inicial y autor. El Escritorio conserva la pregunta principal del proyecto y el Cuaderno reúne las preguntas adicionales. El registro de una pregunta deja la formalización del encuadre y el inicio de un ciclo para sus flujos autorizados.

## Biblioteca · Documentos y pasajes

**Biblioteca → Importar archivo** y **Carpeta de entrada** incorporan PDF, DOCX y TXT desde el repositorio local. **Registrar documento** conserva la opción de pegar un resumen o texto completo, vincular una fuente versionada y señalar localizador y base de acceso. Las fichas nuevas quedan pendientes de verificación externa. [Repositorio local y contrato BIB-001](BIB-001.md).

Tras guardar se abre el documento, con su nivel de acceso, versión y referencia a la fuente. Desde **Registrar pasaje** se puede citar texto literal, registrar un localizador, añadir una paráfrasis y vincular una pregunta si corresponde. El backend comprueba que el pasaje aparece en la versión consultada y exige confirmación humana. Los revisores pueden leer documentos y pasajes. Una captura simulada puede consultarse con su identificación, y el registro de pasajes exige una captura no simulada.

Los identificadores los genera el servidor. El formulario envía la referencia `id` y `version` al elegir una fuente existente. Si una instancia anterior exige esa referencia para una fuente nueva, React registra la ficha primero y usa la referencia devuelta. Si falla la captura posterior, el diálogo conserva la fuente ya registrada y la reutiliza al reintentar.

SQLite conserva las capturas manuales e indexa los documentos importados. Para una importación, la Biblioteca mantiene los originales y extracciones en `TRAZACLARA_DATA_DIR`, con `data/` como raíz predeterminada. Las fuentes y pasajes viven en `objects` y el acceso se rige por las membresías del proyecto.

## Mapa de navegación

| Espacio | Flujo observado en React | Límite |
| --- | --- | --- |
| Acceso y selección | Inicio de sesión, creación de proyectos y cambio de proyecto. | La identidad se configura en el servidor. |
| Escritorio | Registro e inspección de preguntas, frontera, actividad y estado. | El encuadre y el inicio de ciclos tienen flujos separados. |
| Cuaderno | Registro de preguntas, filtro e inspección de preguntas, reflexiones, memos y observaciones. | La edición avanzada continúa en la interfaz anterior. |
| Biblioteca | Importación y captura de documentos, consulta de localizadores y registro de pasajes, interpretaciones y propuestas OP08. | La búsqueda bibliográfica y recuperación de texto abierto continúan en la interfaz anterior. |
| Mapa conceptual | Filtro de objetos e inspector de relaciones y versiones. | Vista de consulta de objetos y relaciones. |
| Laboratorio | Consulta de triangulaciones, operaciones versionadas y registros deterministas. | La configuración y edición avanzada tienen flujos separados. |
| Orquestador | Consulta de planes, alternativas, dependencias y ejecuciones. Muestra el recibo de TCE-CAL-001 cuando corresponde. | La preparación y ejecución se rigen por sus flujos autorizados. |
| Revisión epistemológica | Evaluación de operaciones y decisiones sobre KnowledgeEvents mediante formularios separados y control por rol. | Las relaciones se inspeccionan. Sus decisiones se gestionan en la interfaz anterior. |
| Reflexividad | Consulta protegida del estado, bloques, huellas y repeticiones de LRC-001-A. | El protocolo de autorización se mantiene fuera de esta vista. |
| Historial | Consulta de actividad y decisiones persistidas. | Registro de lectura sin edición. |

La auditoría recorrió las vistas con el rol propietario en Chromium y repitió la Biblioteca con un proyecto vacío. Antes del cambio, Biblioteca listaba fuentes y pasajes sin ofrecer captura ni mostrar los documentos disponibles. Los filtros de Cuaderno, Biblioteca y Mapa ahora distinguen los resultados sin coincidencias de un proyecto sin objetos. La comprobación por teclado se concentró en los diálogos y el inspector.

El sistema visual usa Inter Variable para interfaz y Source Serif 4 Variable para títulos y lectura. Los componentes de listas, insignias, paneles y formularios comparten petróleo, verde, turquesa, papel, ámbar y estados de bloqueo. Las insignias reflejan procedencia, revisión y operación. Los recuentos corresponden a registros de la API. La presencia de contradicciones y la vigencia de un objeto se muestran como estados distintos.

## API consumida

| Método y ruta bajo `/api/projects` | Uso |
| --- | --- |
| `GET /` | Proyectos accesibles para la identidad. |
| `POST /` | Crea un proyecto con `title` y `subtitle`. Devuelve el registro creado y asigna al creador la membresía `owner`. |
| `GET /{proyecto}` | Rol, catálogo, objetos y versiones, estado de objetos, relaciones, documentos, ciclo, bandeja, tareas, ejecuciones, triangulaciones y actividad. |
| `GET /{proyecto}/objects/{id}/lineage` | Linaje del objeto y resolución de referencias versionadas. |
| `POST /{proyecto}/objects` | Registra una pregunta con `kind: "question"` y `text`, según el permiso de contribución. |
| `GET /{proyecto}/documents/{id}?version=` | Consulta el texto y los localizadores de la versión citada. |
| `POST /{proyecto}/documents/import` | Carga el archivo y la ficha local. |
| `GET /{proyecto}/documents/inbox` y `POST /{proyecto}/documents/import-inbox` | Consulta el depósito autorizado e importa un archivo seleccionado. |
| `GET /{proyecto}/documents/{id}/original?version=` | Descarga el original de la versión seleccionada. |
| `POST /{proyecto}/documents/manual` | Captura manual con nivel, localizador y base de acceso. Acepta una referencia `source` o un `source_title` para registrar la fuente junto con el documento. |
| `POST /{proyecto}/documents/passage` | Registra un pasaje literal con versión, localizador y consulta humana confirmada. Permite vincular una pregunta versionada. |
| `GET /{proyecto}/experiments/LRC-001-A` | Estado y registro de lugares. El control de acceso requiere el rol propietario. |
| `POST /{proyecto}/cycles/{id}/evaluate` | Evaluación humana del resultado vigente con decisión, adecuación y justificación. |
| `POST /{proyecto}/runs/{id}/review` | Evaluación de un resultado independiente presente en la bandeja. |
| `POST /{proyecto}/events/{id}/review` | Revisión de un KnowledgeEvent registrado. La incorporación requiere confirmación explícita en el formulario propio. |

Los formularios envían la versión que se está examinando y muestran el error del backend si la versión cambió o falta permiso. La interfaz carece de rutas de ejecución, reserva, autorización y activación experimental. El modo de trabajo del servidor viene de su propia configuración. El costo de referencia, el cargo informado y la conciliación se leen como campos distintos.

## Pruebas de aceptación

```powershell
# En frontend, después de npm ci
npx playwright install chromium
npm run build
npm test

# Añadir la comprobación de la observación real disponible localmente
$env:UX001_OBSERVATION_DB = (Resolve-Path ..\vee002-c01.sqlite3).Path
npm test
```

Playwright inicia Vite y el servidor Python reales con un archivo SQLite temporal. Cubre autenticación, navegación, roles, versiones, foco por teclado, pantalla de 390 px, estados vacíos, recuperación de un error y confirmación independiente de un KnowledgeEvent de prueba. Con `UX001_OBSERVATION_DB` añade la visualización de TCE-CAL-001 y comprueba que `Adaptive.evaluate` crea una revisión del ciclo sin alterar KnowledgeEvents ni tareas en la copia. `TRAZACLARA_CHROMIUM` permite indicar un Chromium ya instalado. La observación original y las bases del proyecto quedan fuera de las escrituras de prueba.

UX-001.1 verifica en Playwright la primera creación, la alternancia de proyectos, el rol del creador, el rechazo del nombre vacío, el reintento tras errores de HTTP y de conexión, y el aislamiento entre identidades. Las pruebas Python verifican autenticación, creación y listado, persistencia de la membresía después de reiniciar el servidor y reversión conjunta del proyecto y la membresía ante un fallo previo al commit.

Las pruebas del registro de preguntas recorren el Escritorio y el Cuaderno, verifican el objeto exploratorio guardado y comprueban que el revisor puede leerlo y recibe HTTP 403 si intenta escribirlo. Las pruebas del formulario se ejecutan también con una pantalla de 390 px.

Las pruebas de Biblioteca recorren la creación de una fuente desde un proyecto vacío, la selección de una fuente existente, la consulta del texto, el registro de un pasaje literal y los permisos de contribución y revisión. También comprueban que la respuesta de una instancia que exige ID y versión activa la recuperación de la referencia y que se conserva al reintentar la captura. Una prueba Python fuerza un fallo dentro de la transacción y verifica la reversión conjunta.

Desde la raíz, la regresión incluye la suite Python, la sintaxis de `web/app.js` y `tests/browser.cjs`, y `node tests/browser.cjs`. Para utilizar Playwright instalado en el frontend, asigne a `TRAZACLARA_PLAYWRIGHT` la ruta `frontend/node_modules/playwright` resuelta desde el repositorio.

La verificación local de UX-001.1 aprobó la compilación, 11 pruebas Playwright en Chromium con una copia temporal de `vee002-c01.sqlite3`, 65 pruebas Python, la comprobación de sintaxis JavaScript y el recorrido de regresión de `web/`. Las interrupciones HTTP y de conexión se inyectaron en Playwright. Se comprobó la igualdad de las huellas de las cinco bases SQLite locales. Las escrituras de prueba se hicieron en bases temporales y las pruebas de navegador usaron el adaptador simulado.

## Alcance pendiente

- El Cuaderno permite registrar preguntas y consultar notas. La edición avanzada, la búsqueda bibliográfica y el registro de evidencias continúan disponibles en la interfaz anterior según los permisos del backend.
- La vista del mapa permite seguir relaciones y versiones desde un objeto. El grafo explorable, los editores de análisis y las exportaciones quedan para incrementos posteriores.
- La importación cubre PDF, DOCX y TXT. EPUB y OCR quedan para incrementos posteriores.
- La bandeja permite evaluar operaciones y revisar transiciones frecuentes de KnowledgeEvents. La revisión de relaciones y la reformulación completa siguen en la interfaz anterior.
- El piloto LRC-001-A se consulta bajo su rol vigente y conserva su estado observado. La evaluación ciega y las decisiones de habilitación se mantienen en sus contratos existentes.
