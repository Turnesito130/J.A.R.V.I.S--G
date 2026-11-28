# Prototipo de interfaz holográfica J.A.R.V.I.S-G

Esta carpeta contiene el primer prototipo visual, aislado en la rama `integracion/reutilizacion-proyectos`.

## Incluye
- Núcleo circular holográfico en CSS con anillos, marcas y brillo cian.
- Activación de micrófono mediante `getUserMedia`.
- Medición RMS del volumen del micrófono para escalar el núcleo en tiempo real.
- Reconocimiento de voz del navegador para los comandos de modo chat, modo voz e imágenes.
- Panel lateral de transcripción y voz de salida mediante `SpeechSynthesis`.
- Preferencia de mostrar/ocultar el área de imágenes.

## Límites actuales (importantes)
- Es un prototipo de interfaz, no el asistente completo: no está conectado todavía a Gemini, memoria, investigación web ni a un proveedor de búsqueda de imágenes.
- El área de imágenes es un marcador; los controles cambian la preferencia visual, pero aún no buscan ni cargan fotografías.
- El tamaño responde de forma medible al volumen del micrófono. Durante la voz sintetizada hay una animación visual; `SpeechSynthesis` del navegador no expone el audio de salida como flujo para medir su volumen real. Para conseguir reactividad acústica real de la voz de JARVIS habrá que usar salida de audio reproducible y conectarla a Web Audio.
- La selección de voz masculina depende de los nombres de voces instaladas en el navegador/sistema. La API del navegador no ofrece un indicador universal y fiable de género; hay que probarlo en el dispositivo objetivo.
- Requiere navegador compatible, permiso de micrófono y contexto seguro (HTTPS o localhost). El reconocimiento de voz no está disponible en todos los navegadores.

## Prueba manual
1. Abre `interfaz/index.html` desde un servidor HTTPS o localhost.
2. Permite el micrófono y habla a diferentes volúmenes: el núcleo debe cambiar de tamaño.
3. Prueba «ponme el chat», «vuelve a la voz», «ponme imágenes» y «no me pongas imágenes».
4. Comprueba la voz de salida y la disponibilidad de voces españolas en el dispositivo.

No se ha afirmado compatibilidad universal ni se ha probado todavía en el Acer Chromebook del usuario.