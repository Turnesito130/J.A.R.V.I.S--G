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
