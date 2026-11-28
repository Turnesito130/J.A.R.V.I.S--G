# J.A.R.V.I.S-G · Consola local para Chromebook

## Objetivo
Interfaz autocontenida que puede abrirse desde un archivo local. No necesita Linux, extensiones, terminal ni instalar paquetes. Es una base de interfaz y comandos locales, no un sustituto del cerebro remoto.

## Abrir
1. Descarga el paquete ZIP.
2. Descomprímelo desde la aplicación Archivos.
3. Abre `JARVIS_CHROMEBOOK/index.html` con Chrome.
4. Si ChromeOS pregunta cómo abrirlo, selecciona Chrome.

No se puede garantizar que el micrófono o el reconocimiento de voz funcionen desde `file://`: dependen del navegador, de las políticas del dispositivo y de los permisos disponibles. El chat escrito es la alternativa.

## Funciones implementadas
- Interfaz holográfica responsive y movimiento reducido.
- Cambio entre modo voz e interfaz principal y modo chat.
- Entrada por texto y comandos de interfaz en español.
- Botón GOD'S EYE y panel integrado para cargar una instancia propia del globo.
- Comandos «ponme la Tierra» / «abre el globo» y «cierra el globo». La instancia se configura con `window.JARVIS_CONFIG.godsEyeUrl`; por defecto usa `http://localhost:4173/` (puerto Vite documentado por el proyecto upstream).
- Activación/parada de micrófono y medidor de volumen si Web Audio y permisos están disponibles.
- Voz de salida con selector de voces españolas instaladas.
- Preferencias para voz, sugerencias y memoria local.
- Historial local limitado a los últimos 100 mensajes; puede desactivarse y borrarse.
- Mensajes renderizados con `textContent`, sin insertar HTML del usuario.
- Sin claves API, contraseñas ni secretos incluidos.

## Comandos
- «ponme el chat» / «abre el chat»
- «vuelve a la voz» / «modo voz»
- «abre ajustes» / «cierra ajustes»
- «silencio»
- «limpia el chat»
- «detén el micrófono» / «activa el micrófono»
- «ponme la Tierra» / «abre el globo» / «ponme GOD'S EYE»
- «cierra el globo»
- «ayuda»

## Funciones aún no conectadas
| Área | Estado |
|---|---|
| Interfaz holográfica | Implementada en navegador |
| Comandos de interfaz | Implementados |
| Voz de navegador | Si el navegador la soporta |
| Memoria local | Implementada, solo en este dispositivo |
| Cerebro conversacional (Gemini u otro) | No conectado |
| Buscador web e investigación prolongada | No conectado |
| Búsqueda y visualización de imágenes | No conectado |
| Memoria remota/sincronizada | No conectada |
| Gmail y Calendar | No conectados |
| Code Engine / terminal remota tipo Codex | No conectado |
| GOD'S EYE VIEW (motor 3D) | Punto de entrada integrado; requiere instancia desplegada y URL configurada |
| Control de dispositivos | No conectado |

La voz masculina no puede garantizarse universalmente: ChromeOS expone las voces instaladas, pero no una propiedad fiable de género. Se puede seleccionar manualmente una voz española disponible.

## Seguridad
- No guardes claves de proveedores en HTML o JavaScript del navegador.
- El historial, si está activado, permanece en el almacenamiento local de ese perfil. No se sincroniza entre dispositivos.
- Desactivar memoria elimina el historial de esta demo en ese navegador.
- Abrir un ZIP no elimina bloqueos de red ni restricciones de ChromeOS.
- Las conexiones remotas futuras necesitan backend autenticado, HTTPS, permisos mínimos y secretos solo en el servidor.

## Pruebas
Desde un entorno con Node.js: `node --test interfaz/tests/smoke.test.mjs`.
Comprueban estructura, controles y sintaxis del JavaScript embebido. No sustituyen una prueba física en el Acer ni una prueba real de micrófono.


La integración GOD'S EYE VIEW está documentada en `integraciones/gods-eye-view/README.md`. El panel no contiene el motor 3D: lo carga desde una instancia propia. El sitio oficial indica que su versión alojada pública todavía está en preparación; para uso remoto hace falta desplegar el proyecto en un servidor HTTPS. La URL localhost solo sirve cuando el servidor se ejecuta en el mismo dispositivo.
