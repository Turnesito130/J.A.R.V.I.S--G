# Funciones de control local y voz (prototipo)

La pantalla nueva `jarvis-control.html` añade dos capacidades experimentales:

## Voz

- El botón de micrófono dicta y envía un mensaje a Gemini.
- Puedes activar «Oye, Jarvis» para escucha continua mientras la página está abierta. ChromeOS y Chrome pueden limitar o detener esta función; los servicios de reconocimiento de voz del navegador pueden procesar audio en línea. El indicador y el botón de desactivación permiten controlar la escucha. No es una escucha garantizada en segundo plano.
- «Responder con voz» usa la síntesis de voz del navegador.

## Archivos

- Abre la app desde GitHub Pages (HTTPS) en Chrome actualizado; el selector File System Access API no suele funcionar al abrir `file://`.
- Pulsa **Elegir carpeta** y concede permiso solo a la carpeta que quieras ordenar.
- La herramienta lista archivos del primer nivel y propone carpetas por tipo. Ignora archivos ocultos, no recorre subcarpetas y no sobrescribe: agrega sufijos si ya existe un nombre.
- Inspecciona el plan y pulsa **Confirmar y organizar**. El navegador copia cada archivo a su carpeta y después elimina el original. Mantén el Chromebook encendido y no cierres la pestaña mientras trabaja. Si ocurre un error durante una operación, comprueba los dos sitios antes de reintentar.
- Nunca elige por sí misma una carpeta ni actúa sin la confirmación explícita. El permiso lo concede Chrome y puede revocarse desde el navegador.

## Límites importantes

Una web estática no puede ejecutar comandos del sistema ni Claude Code/Codex, controlar todas las aplicaciones, ni leer o mover archivos fuera de la carpeta que el usuario seleccione y autorice. Claude Code y Codex son agentes de desarrollo externos, no una API gratuita para controlar este Chromebook. No hay integración directa con Gmail ni Calendar. Gemini requiere clave propia, Internet y puede tener cuotas gratuitas variables.

Para probar, visita `https://turnesito130.github.io/J.A.R.V.I.S--G/jarvis-control.html`. También puedes descargar el ZIP desde la página del repositorio.
