# J.A.R.V.I.S-G — integración de proyectos anteriores

Rama de trabajo: `integracion/reutilizacion-proyectos`

## Criterio

Reutilizar los módulos útiles de proyectos anteriores sin modificar sus repositorios originales. Cada módulo debe revisarse, adaptarse a la arquitectura de J.A.R.V.I.S-G y probarse antes de considerarlo integrado.

## Auditoría inicial

### Karen IA — `Turnesito130/karen-IA`

Se han localizado estos componentes reutilizables:

- `voice.js` y `voz.js`: entrada y salida de voz. Hay que seleccionar una voz masculina y comprobar compatibilidad.
- `memoria.js` y `server/app.py`: memoria y API de servidor. La memoria actual requiere mejoras para sincronización multidispositivo y despliegue seguro.
- `cognition.js`: clasificación de tareas, contexto y planificación.
- `profunda.js`: prototipo de investigación con Google Search mediante Gemini. No es todavía un agente de investigación de larga duración.
- `google.js`: integración con servicios de Google; revisar permisos y completar Gmail/Calendar.
- `acciones.js`, `herramientas.js`, `jarvis.js`: comandos y herramientas; revisar dependencias y permisos.
- `brain.js`: motor local experimental basado en WebLLM; no debe confundirse con el cerebro remoto Gemini previsto inicialmente.
- `server/requirements.txt` y `server/README.md`: base FastAPI y guía de despliegue.

También existen componentes de interfaz, PWA, ajustes y visualización que pueden servir como referencia, pero no se deben copiar directamente a la interfaz final sin adaptar identidad y dependencias.

### E.D antiguo — `Turnesito130/E.D`

Se inspeccionó su aplicación anterior. Contiene una interfaz de asistente, reconocimiento de voz, salida de voz y conexión experimental a Gemini/servidor local. Es código histórico, no se etiqueta como Ibi sin confirmación.

### J.A.R.E.D antiguo — `Turnesito130/jared`

Contiene una interfaz web extensa. Puede servir como referencia visual y de interacción; debe auditarse antes de rescatar componentes.

### E.D-OS

El repositorio accesible contiene únicamente un README; no se ha localizado código reutilizable en su rama principal.

### Ibi

No se ha identificado todavía un repositorio llamado Ibi entre los repositorios accesibles de la cuenta. No se reutilizará otro proyecto bajo esa etiqueta por suposición.

## Estado

Esta rama es una zona segura de integración. La creación de la rama no modifica `main` ni los repositorios de origen. Los componentes anteriores están identificados, pero no se consideran migrados ni probados hasta que sus archivos se incorporen y pasen pruebas.

## Próximos pasos

1. Incorporar los módulos de Karen conservando su procedencia y dependencias.
2. Auditar el repositorio correcto de Ibi y rescatar sus componentes.
3. Revisar la interfaz histórica J.A.R.E.D y los módulos de E.D que sean compatibles.
4. Crear adaptadores para unificar memoria, voz, investigación y herramientas.
5. Ejecutar pruebas de integración y documentar los resultados.


## Avance añadido: módulo de correo seguro

Se ha creado `correo/flujo-correo.mjs` con una máquina de estados que exige preparar, leer en voz alta, aprobar expresamente y solo entonces invocar un adaptador de envío. Cualquier edición invalida la aprobación. Sin adaptador Gmail, el envío falla de forma cerrada. También se añadió una demo `correo/index.html`, documentación y pruebas automatizadas `correo/flujo-correo.test.mjs`. La conexión OAuth/Gmail API y la ejecución de las pruebas siguen pendientes; no se afirma que el envío real esté implementado.

## Mejora de la consola local para Chromebook

Se amplió `interfaz/index.html` con modo chat/voz, comandos de interfaz, ajustes, selector de voces españolas instaladas, voz de salida, micrófono y medidor de nivel opcionales, área de imágenes activable, historial local limitado a 100 mensajes y controles de privacidad. Los mensajes se insertan como texto, no como HTML. No se incluyen claves ni endpoints de IA inventados.

Se añadieron `interfaz/COMPATIBILIDAD.md`, `interfaz/tests/smoke.test.mjs` y `interfaz/package.json`. La sintaxis del JavaScript embebido y las comprobaciones estructurales se validaron en esta sesión. Las pruebas Node están preparadas, pero no se afirma que se hayan ejecutado con Node ni que se haya probado en el Acer físico.

**Límites no resueltos:** cerebro conversacional, buscador e investigación, imágenes reales, memoria sincronizada, Gmail/Calendar, Code Engine remoto y control de dispositivos siguen sin conectar. El ZIP no evita bloqueos de red ni restricciones de ChromeOS.


## Integración GOD'S EYE VIEW — primera fase de interfaz

Repositorio de origen: https://github.com/bilawalsidhu/gods-eye-view

Se añadió el botón **GOD'S EYE** a `interfaz/index.html`, junto con un panel integrado que carga una instancia configurable del proyecto. También se añadieron comandos de interfaz para «ponme la Tierra» / «abre el globo» y «cierra el globo». La URL predeterminada es `http://localhost:5173/`; se puede configurar mediante `window.JARVIS_CONFIG.godsEyeUrl`.

La guía de esta integración está en `integraciones/gods-eye-view/README.md`.

**Validación realizada:** se comprobó que el botón, el panel, el iframe, los comandos y los enlaces externos existen en el HTML; el JavaScript embebido pasó una comprobación de sintaxis con `new Function`.

**Pendiente y no simulado:** no se ha copiado aún el árbol completo de código upstream, no hay una instancia desplegada ni una URL HTTPS remota configurada, y no se ha probado el globo real dentro del iframe. La web oficial informa de que su versión alojada está en preparación. Para que funcione en el Acer sin ejecutar Node localmente, falta desplegar el motor oficial en un servidor remoto y configurar esa URL. Tampoco se ha conectado todavía el puente MCP para que J.A.R.V.I.S consulte o controle capas y anotaciones del globo.

Esta fase es una integración real del punto de entrada de interfaz, no la integración completa del motor geoespacial.


## GOD'S EYE VIEW — motor upstream completo fijado

Se añadió el proyecto oficial como submódulo Git en `integraciones/gods-eye-view/motor`, con `.gitmodules` apuntando a `https://github.com/bilawalsidhu/gods-eye-view.git`. El submódulo está fijado al commit upstream `3e3e499d7b5a6e40fcae3c4656f2f60838184b59` (28-11-2026). Se verificó en el árbol remoto que la entrada existe como gitlink (modo `160000`) y que coincide con ese SHA. No es una copia independiente de todos los blobs dentro de J.A.R.V.I.S: es una referencia versionada al repositorio original completo, que debe inicializarse con `git submodule update --init --recursive`.

La guía `integraciones/gods-eye-view/README.md` contiene inventario inicial, instrucciones de checkout, requisitos, restricciones de licencias/datos y lista de validación pendiente. El código upstream declara MIT para el software, pero explícitamente excluye de esa licencia datos de terceros; hay conjuntos no comerciales y proveedores con términos/cuotas propios. Deben revisarse antes de distribuir/desplegar.

**No probado aún:** checkout del submódulo, instalación de dependencias, doctor, suites de test, build, despliegue HTTPS, embedding, integración de voz, MCP y paridad funcional. El botón/panel anterior no equivale a motor operativo. No marcar el objetivo como completado hasta cerrar la matriz de pruebas.


## Actualización 2026-11-29 — GOD'S EYE VIEW copiado físicamente

Esta actualización sustituye las notas anteriores que describían el motor como submódulo. El proyecto upstream está copiado como archivos normales dentro de `GOD'S EYE VIEW/` en la rama `integracion/reutilizacion-proyectos`. Se verificaron en GitHub archivos fuente y de ejecución como `package.json`, `package-lock.json`, `LICENSE`, `index.html`, `vite.config.js`, `src/app/application.js` y `server/standalone/key-setup.js`. También se verificó que `.gitmodules` ya no existe en esta rama.

El workflow `.github/workflows/gods-eye-view.yml` se actualizó para volver a copiar el commit upstream fijado y ejecutar `npm ci`, `npm test` y `npm run build` con Node 24.14 antes de guardar la copia. **Los pasos están configurados, pero no se afirma que la ejecución haya terminado correctamente hasta consultar el resultado de GitHub Actions.**

El botón/panel de la interfaz sigue apuntando por defecto a `http://localhost:4173/`. La carpeta del motor ya está dentro del repo, pero el servidor no se inicia por estar copiado. Para usarlo desde el Acer Chromebook hace falta desplegar el motor en HTTPS remoto, configurar `window.JARVIS_CONFIG.godsEyeUrl`, validar que el iframe esté permitido y conectar comandos de voz con acciones reales del globo.

La licencia MIT del código se conserva. Los datasets y proveedores externos mantienen términos independientes; revisar `GOD'S EYE VIEW/DATA_SOURCES.md` y `GOD'S EYE VIEW/THIRD_PARTY_NOTICES.md` antes de distribuir o usar comercialmente.


## Lanzamiento en la nube para Chromebook

Se añadió `.devcontainer/devcontainer.json` con Node 24.14, instalación automática de dependencias y puerto 4173 privado para GitHub Codespaces. `.devcontainer/start-codespace.sh` copia la interfaz actual de J.A.R.V.I.S a `GOD'S EYE VIEW/public/jarvis/` y arranca el servidor Vite del motor. Se ajustó `interfaz/index.html` para que, al abrirse en la ruta `/jarvis/`, el panel cargue el globo desde la raíz del mismo origen.

Esto evita instalar Node/Linux en el Acer: el trabajo pesado se ejecuta en Codespaces. **Aún hay que crear y arrancar el Codespace desde la cuenta de GitHub, abrir el puerto privado 4173 y comprobar la experiencia real en el navegador.** El consumo está sujeto a las cuotas de Codespaces; detenerlo al terminar.
