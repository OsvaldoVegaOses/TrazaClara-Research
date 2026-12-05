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

## Mapa de navegación

| Espacio | Disponible en este incremento |
| --- | --- |
| Escritorio | Selección de proyecto, pregunta central versionada, frontera de los ciclos y casos, actividad, revisiones en bandeja y estado operativo y epistemológico. |
| Cuaderno | Lectura y filtro de reflexiones, memos, observaciones y preguntas. |
| Biblioteca | Fuentes y pasajes con localizadores, procedencia, paráfrasis y texto capturado cuando la API ofrece la versión correspondiente. |
| Mapa conceptual | Vista focal por tipo de objeto, referencias y relaciones exactas por versión desde el inspector. |
| Laboratorio | Triangulaciones, operaciones versionadas y registros de procesamiento determinista. |
| Orquestador | Planes, alternativas, dependencias y ejecuciones. Incluye recibo, metadatos, propuesta y referencias de TCE-CAL-001 cuando la observación está registrada. |
| Revisión epistemológica | Bandeja basada en roles. Evaluación de la operación y decisión sobre KnowledgeEvents materializados se realizan en formularios separados. Las propuestas dentro de una salida se leen como resultado analítico. |
| Reflexividad | Estado, bloques, huellas y repeticiones de LRC-001-A, según el permiso de gobierno del backend. |
| Historial | Actividad y decisiones persistidas. Las versiones y sus referencias se pueden examinar desde el inspector. |

El sistema visual usa Inter Variable para interfaz y Source Serif 4 Variable para títulos y lectura. Los componentes de listas, insignias, paneles y formularios comparten petróleo, verde, turquesa, papel, ámbar y estados de bloqueo. Las insignias reflejan procedencia, revisión y operación. Los recuentos corresponden a registros de la API. La presencia de contradicciones y la vigencia de un objeto se muestran como estados distintos.

## API consumida

| Método y ruta bajo `/api/projects` | Uso |
| --- | --- |
| `GET /` | Proyectos accesibles para la identidad. |
| `GET /{proyecto}` | Rol, catálogo, objetos y versiones, estado de objetos, relaciones, documentos, ciclo, bandeja, tareas, ejecuciones, triangulaciones y actividad. |
| `GET /{proyecto}/objects/{id}/lineage` | Linaje del objeto y resolución de referencias versionadas. |
| `GET /{proyecto}/documents/{id}` | Texto de la versión que entrega el backend. El inspector comprueba la versión contra la cita antes de mostrarlo. |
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

Desde la raíz, la regresión incluye la suite Python, la sintaxis de `web/app.js` y `tests/browser.cjs`, y `node tests/browser.cjs`. Para utilizar Playwright instalado en el frontend, asigne a `TRAZACLARA_PLAYWRIGHT` la ruta `frontend/node_modules/playwright` resuelta desde el repositorio.

La verificación local aprobó la compilación, las cinco pruebas Playwright con una copia de `vee002-c01.sqlite3`, las 63 pruebas Python, la comprobación de sintaxis JavaScript y el recorrido de regresión de `web/` en Chromium. Se comprobó la igualdad de las huellas de la base de calibración, la copia de C01 y los cuerpos A y B. La prueba de revisión humana se ejecutó únicamente en SQLite temporal.

## Alcance pendiente

- El cuaderno y la biblioteca funcionan como vistas de consulta. Edición avanzada, búsqueda bibliográfica y registro de evidencias continúan disponibles en la interfaz anterior según los permisos del backend.
- La vista del mapa permite seguir relaciones y versiones desde un objeto. El grafo explorable, los editores de análisis y las exportaciones quedan para incrementos posteriores.
- La API recupera el texto actual de un documento por ID. Una cita de una versión distinta conserva su localizador; presentar ese texto histórico requiere una ruta explícita del backend.
- La bandeja permite evaluar operaciones y revisar transiciones frecuentes de KnowledgeEvents. La revisión de relaciones y la reformulación completa siguen en la interfaz anterior.
- El piloto LRC-001-A se consulta bajo su rol vigente y conserva su estado observado. La evaluación ciega y las decisiones de habilitación se mantienen en sus contratos existentes.
