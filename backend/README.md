# J.A.R.V.I.S backend

Backend FastAPI de J.A.R.V.I.S. **Gemini es el cerebro conversacional principal**; la memoria, el historial, la investigación web y las herramientas seguras son módulos propios del proyecto.

## Usarlo directamente desde un ZIP (sin desplegar servidor)

Para una primera conversación con Gemini no necesitas desplegar el backend:

1. Descarga el ZIP de la rama `integracion/reutilizacion-proyectos` desde GitHub y descomprímelo.
2. Abre `interfaz/index.html` en Chrome o en otro navegador moderno.
3. Entra en **AJUSTES**, pega tu clave de Google AI Studio en **GEMINI DIRECTO · SIN SERVIDOR** y pulsa **CONECTAR GEMINI**.
4. Pulsa **PROBAR API**. Si la prueba responde, abre el chat y conversa con J.A.R.V.I.S.

La interfaz llama directamente a la API oficial `generateContent` de Gemini. Usa un prompt conversacional reforzado, historial reciente y una segunda pasada de revisión para peticiones complejas (si esa revisión falla, conserva la primera respuesta). Esta segunda llamada aumenta latencia y consumo. El modelo inicial es `gemini-3.8-flash` y puedes cambiarlo en el campo Modelo. La clave solo se mantiene en memoria en esa pestaña; al cerrarla tendrás que volver a introducirla. No se escribe en el ZIP, en GitHub ni en localStorage.

**Límites de este modo directo:** requiere Internet y una clave Gemini válida; el uso está sujeto a cuotas y posibles costes del proyecto Google. La conversación e historial se guardan localmente en ese navegador. No activa memoria compartida entre dispositivos, investigación web del backend, herramientas remotas, correo, control de dispositivos ni programación autónoma. La voz depende de las funciones y permisos del navegador. Si el navegador bloquea la petición desde un archivo local (`file://`), la prueba lo mostrará; en ese caso habrá que servir la carpeta localmente o usar el backend opcional.

**Seguridad:** una clave usada desde el navegador no ofrece la protección de un secreto de servidor. Es una modalidad práctica para uso personal en tu propio dispositivo, no para publicar la interfaz en Internet ni compartirla con otras personas. No compartas la clave ni un navegador abierto con la clave cargada.

## Conectar el cerebro Gemini

La API usa la compatibilidad oficial de Gemini con Chat Completions. No se usa la API de OpenAI: se envían las peticiones directamente a Google con la clave de Gemini.

1. Crea una clave en [Google AI Studio](https://aistudio.google.com/apikey).
2. Guarda la clave como secreto del servidor en `JARVIS_MODEL_API_KEY`. No la pegues en el navegador, en GitHub ni en un archivo versionado.
3. Configura estas variables en el servidor:

```bash
JARVIS_MODEL_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai
JARVIS_MODEL_API_KEY=TU_CLAVE_DE_GEMINI
JARVIS_MODEL_NAME=gemini-3.8-flash
JARVIS_API_TOKEN=UN_TOKEN_PRIVADO_LARGO
JARVIS_DB_PATH=jarvis.sqlite3
JARVIS_CORS_ORIGINS=https://tu-dominio-de-jarvis.example
```

El backend llama a `/chat/completions` y autentica con `Authorization: Bearer`, tal como documenta Google. El modelo predeterminado es `gemini-3.8-flash`; se puede cambiar por otro modelo compatible cambiando `JARVIS_MODEL_NAME`.

Consulta la disponibilidad, límites y condiciones de facturación de tu proyecto en Google AI Studio. No se presupone que el uso sea ilimitado ni gratuito.

## Ejecutar en desarrollo

Desde `backend/`:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

Copia las variables anteriores al entorno del servidor antes de arrancarlo. No guardes claves reales en Git. `GET /health` indica si el modelo está configurado, qué proveedor detecta y el nombre del modelo, sin revelar secretos.

## Endpoints

- `GET /health`: estado de configuración; nunca devuelve claves.
- `POST /v1/provider/check`: realiza una petición real de diagnóstico a Gemini y confirma si responde; nunca devuelve la clave.
- `POST /v1/chat`: conversación autenticada con Gemini, historial y recuerdos relevantes. Si falta la clave, el router local limitado lo dice claramente y no finge ser un modelo generativo.
- `GET /v1/conversations/{id}`: historial reciente autenticado.
- `GET /v1/memories`, `POST /v1/memories`, `POST /v1/memories/import`, `DELETE /v1/memories/{id}`: memoria persistente.
- `POST /v1/research`: búsqueda web mediante DDGS, entre 1 y 8 resultados. Son pistas para investigar, no verificación exhaustiva.
- `POST /v1/tools/execute`: herramientas permitidas `calculate`, `word_count`, `utc_time`.

Todas las rutas salvo `/health` requieren `Authorization: Bearer <JARVIS_API_TOKEN>`. Configura orígenes CORS exactos. No expongas el backend sin token robusto y HTTPS.

## Memoria y cognición

`cognition.py` clasifica intenciones (programación, resolución, planificación, explicación, análisis e investigación), detecta peticiones actuales y tareas de varios pasos, normaliza acentos y sinónimos y recupera hasta 8 recuerdos con puntuación BM25. No rellena el contexto con recuerdos no relacionados; los turnos anteriores solo amplían la consulta cuando el mensaje parece un seguimiento breve. El backend conserva hasta 30 mensajes recientes por conversación y limita el tamaño de cada mensaje antes de enviarlo a Gemini. El clasificador detecta intenciones de programación, resolución, planificación, explicación, análisis e investigación; también detecta peticiones cortas pero exigentes (por ejemplo, «compara A y B») y activa una segunda pasada de calidad. La revisión comprueba requisito por requisito, referencias al historial, recuerdos relevantes, fuentes, omisiones, contradicciones, cálculos, fechas y unidades. El enrutamiento de búsqueda reconoce verbos naturales como «averigua», «consulta», «encuentra» y «localiza», además de señales de actualidad. Para tareas complejas, Gemini recibe esta segunda pasada; si la revisión falla, se conserva la primera respuesta. Esta revisión añade una llamada y puede aumentar latencia y consumo. SQLite conserva hasta 500 recuerdos. La exportación de memoria del navegador de Karen (`app: E.D.-2`, `format: 1`) se puede importar desde los ajustes de J.A.R.V.I.S. El proyecto inicializa una sola vez los principios acordados para J.A.R.V.I.S.

## Herramientas seguras

El endpoint de utilidades no ejecuta Python ni comandos de shell arbitrarios. La calculadora analiza una AST aritmética restringida; rechaza funciones, imports, acceso a archivos y shell.

## J.A.R.V.I.S Code — primera fase

El módulo `agent_workspace.py` incorpora la primera capa real de trabajo sobre proyectos:

- Clona un repositorio GitHub en un espacio de trabajo privado del servidor.
- Crea una rama local independiente `jarvis/work-...`; no modifica ni publica cambios en la rama original.
- Lista archivos, lee y modifica archivos de texto y muestra el diff.
- Bloquea rutas fuera del workspace, enlaces simbólicos, `.git`, archivos de entorno/credenciales y archivos grandes.
- Clona repositorios públicos sin credenciales; para repositorios privados requiere `JARVIS_GITHUB_TOKEN` como secreto del servidor.

Variables adicionales:

```bash
JARVIS_GITHUB_TOKEN=TOKEN_GITHUB_PRIVADO
JARVIS_WORKSPACE_ROOT=./jarvis-workspaces
```

Endpoints autenticados: `POST /v1/code/workspaces`, `GET /v1/code/workspaces/{id}/files`, `POST /v1/code/workspaces/{id}/file/read`, `PUT /v1/code/workspaces/{id}/file`, `GET /v1/code/workspaces/{id}/diff` y `PUT /v1/code/workspaces/{id}/sync`. La sincronización copia hasta 100 archivos (2 MB total, 200 KB por archivo) desde el último proyecto creado en la interfaz al workspace remoto. No elimina archivos, no hace commit ni push. La consola incluye el botón «SINCRONIZAR PROYECTO CON TERMINAL». Terminal: `GET /v1/code/terminal/capabilities` y `POST /v1/code/workspaces/{id}/terminal` con un identificador de comando permitido.

**Terminal remota inicial:** se añadió una consola con una lista cerrada de comandos (`pwd`, listado, estado/diff Git, versiones de Python/Node/npm, compilación Python, pytest, npm test y npm build). No acepta comandos de shell libres, tuberías ni argumentos arbitrarios. Los comandos que ejecutan código requieren confirmación explícita en cada petición, tienen un límite de 90 segundos y se ejecutan con un entorno reducido dentro del contenedor de GitHub Codespaces. Por seguridad, la API solo los habilita cuando se cumplen ambas condiciones: `CODESPACES=true` y `JARVIS_TERMINAL_ENABLED=true`. La opción permanece desactivada por defecto. No ejecutes repositorios de origen desconocido: los scripts de pruebas/build pueden ejecutar código del proyecto y acceder a la red del contenedor.

El Codespace arranca también la API FastAPI en el puerto privado 8000. En Ajustes de J.A.R.V.I.S, configura la URL reenviada del puerto 8000 y el token privado `JARVIS_API_TOKEN`. Para clonar repositorios públicos no hace falta token GitHub; para privados configura `JARVIS_GITHUB_TOKEN` como secreto del Codespace. Para activar la ejecución limitada, configura expresamente `JARVIS_TERMINAL_ENABLED=true` en los secretos/variables del Codespace y reinícialo. Mantén los puertos privados.

**Límites:** esta consola es remota, no controla la terminal local del Chromebook. Tampoco instala dependencias automáticamente ni realiza commits/push. El bucle autónomo de edición-ejecución-corrección aún no está conectado al chat de Gemini.

## Correo

El módulo independiente `correo/` implementa borrador, lectura completa en voz alta, verificación exacta del destinatario, aprobación ligada a la versión y clave idempotente para reintentos. Sus pruebas se ejecutan en CI. OAuth de Gmail y un adaptador real de envío NO están conectados; la interfaz mantiene el envío desactivado.

## Límites honestos

- Gemini genera las respuestas abiertas; no se ha probado aún una llamada real con la clave de este usuario. La calidad final depende del modelo, de los límites de la cuenta y de que el servidor esté desplegado.
- La búsqueda depende de que el backend tenga salida a Internet y de la disponibilidad del proveedor DDGS.
- El módulo de correo es un flujo de aprobación probado, no una cuenta de correo conectada.
- La interfaz comprueba capacidades del navegador y enlaza con `chrome://diagnostics`, pero no puede leer los resultados internos de la app Diagnóstico de ChromeOS, controlar hardware, temperaturas, batería ni ajustes del sistema.
- No hay control remoto del Chromebook ni automatización del sistema operativo.
- La memoria entre dispositivos requiere que todos usen la misma URL segura del backend.
- El backend actual usa un token de acceso compartido; antes de un despliegue multiusuario hace falta añadir autenticación e aislamiento por usuario.


## Medición real de inteligencia (benchmark)

Se ha añadido `evaluation.py`, una batería repetible de 10 escenarios: memoria contextual, cálculo, pregunta aclaratoria, honestidad sobre capacidades, cumplimiento de formato, resistencia a instrucciones incrustadas, planificación con restricciones, incertidumbre, corrección de contexto y comparación razonada.

Para ejecutarla desde `backend/`, con las variables de Gemini configuradas en el entorno:

```bash
python evaluation.py
```

El informe incluye media general, seis dimensiones, criterios cumplidos y fallos críticos. El umbral provisional exige media de 7/10, ninguna dimensión por debajo de 6,5, al menos el 85 % de criterios superados y cero fallos críticos. El proceso termina con código 0 si supera el umbral y 2 si no lo supera.

**Importante:** el evaluador usa el mismo modelo Gemini para puntuar sus respuestas. Por eso el resultado es orientativo, no una certificación independiente ni una garantía de que J.A.R.V.I.S sea 7/10. Para confirmar un 7 de verdad hay que ejecutar el benchmark con una clave real, revisar las respuestas y repetirlo con casos nuevos o un evaluador independiente. No introduzcas la clave en el chat ni la guardes en Git.


## Google Workspace personal (OAuth desde Chromebook o móvil)

Se ha añadido un conector backend para Gmail, Calendar, Contacts, Drive y Tasks. La cuenta se autoriza en la página oficial de Google; no hace falta iniciar sesión en Google en el Chromebook. El servidor guarda el refresh token cifrado con Fernet. No se debe guardar ningún secreto en GitHub ni en el navegador.

### Configuración del servidor

1. Crea un proyecto en Google Cloud Console, activa Gmail API, Google Calendar API, People API, Google Drive API y Google Tasks API.
2. Configura la pantalla de consentimiento OAuth y crea un cliente OAuth de tipo Web application.
3. Añade exactamente `https://TU-DOMINIO/v1/google/callback` como URI de redirección autorizada.
4. En los secretos del servidor configura `JARVIS_GOOGLE_CLIENT_ID`, `JARVIS_GOOGLE_CLIENT_SECRET`, `JARVIS_GOOGLE_REDIRECT_URI`, `JARVIS_GOOGLE_TOKEN_ENCRYPTION_KEY` y `JARVIS_GOOGLE_ALLOWED_EMAIL` con la dirección exacta de la cuenta personal autorizada. Este último valor es obligatorio para evitar conectar por error otra cuenta.
5. Genera la clave de cifrado en el servidor con `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`. Guarda el resultado solo como secreto del servidor. Si se pierde o cambia, los tokens guardados no se podrán descifrar.
6. Instala dependencias y reinicia el backend.

La aplicación solicita permisos para leer y enviar correo con Gmail, gestionar eventos de Calendar, leer contactos, acceder a archivos creados/abiertos por la aplicación mediante Drive `drive.file` y gestionar Tasks. Google puede exigir verificación OAuth antes de permitir el uso con cuentas externas; los permisos sensibles pueden mostrar una pantalla de advertencia. La autorización se concede y revoca desde Google.

### Rutas disponibles

Todas requieren el token privado de J.A.R.V.I.S salvo el callback OAuth, que usa un parámetro `state` aleatorio de un solo uso y caduca en 10 minutos:

- `GET /v1/google/status`
- `GET /v1/google/authorize` — devuelve la URL oficial de consentimiento.
- `GET /v1/google/callback` — retorno OAuth.
- `POST /v1/google/disconnect`
- `POST /v1/google/gmail/send` — requiere `approved: true`.
- `GET /v1/google/calendar/events?time_min=...&time_max=...`
- `POST /v1/google/calendar/events` — requiere `approved: true`.
- `GET /v1/google/contacts/search?query=...`
- `GET /v1/google/drive/files?query=...`
- `GET /v1/google/tasks`
- `POST /v1/google/tasks` — requiere `approved: true`.

El envío de correo, la creación de eventos y la creación de tareas fallan cerrados si no reciben aprobación explícita. Esta primera entrega aporta las rutas de backend; aún falta conectarlas a los controles de la interfaz y al intérprete de comandos por voz/chat. Drive usa el alcance limitado `drive.file`, por lo que no equivale a acceso de lectura a todo el Drive. No se afirma que la cuenta esté conectada hasta completar OAuth en el servidor desplegado.
