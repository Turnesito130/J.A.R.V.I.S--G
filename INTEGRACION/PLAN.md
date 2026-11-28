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
