# J.A.R.V.I.S. para ChromeOS

Asistente web en español, sin dependencias, pensado para ChromeOS. No requiere Linux. Abre `index.html` en Chrome o usa GitHub Pages.

## Funciones actuales

- Chat con Gemini 2.5 Flash con contexto conversacional durante la sesión actual.
- Dictado por voz con envío automático de lo reconocido (al pulsar el micrófono) y lectura de respuestas, si Chrome/browser ofrece esas funciones.
- Reconocimiento local de frases sencillas de recordatorio, por ejemplo «Mañana a las 9 tengo médico» o «Tengo examen de Historia el 14 de junio a las 10». Antes de guardar, muestra una confirmación.
- Recordatorios en el almacenamiento local del navegador y exportación `.ics` para importarlos manualmente en Google Calendar.
- Preparación de correo mediante `mailto:`; tú revisas y envías desde tu cliente.

## Empezar

1. Descarga el repositorio ZIP desde **Code → Download ZIP** y descomprímelo en Archivos.
2. Abre `index.html` con Chrome, o usa GitHub Pages.
3. Crea una clave en [Google AI Studio](https://aistudio.google.com/apikey), pégala en Configuración y pulsa **Usar**. Gemini necesita internet. El plan gratuito está sujeto a límites, disponibilidad y condiciones de Google, que pueden cambiar.
4. Pulsa 🎙️ y permite el uso del micrófono para hablar. El navegador transcribe y envía el texto. No hay palabra de activación en segundo plano.

## Coste, privacidad y límites

El proyecto no requiere pagos, backend, Linux ni dependencias comerciales. Gemini requiere una clave propia y conexión a internet; no se garantiza uso ilimitado. La clave vive solo en la memoria de la pestaña y no se almacena en el repo ni en `localStorage`. Evita datos sensibles y revoca la clave si crees que alguien la ha visto. La llamada a Gemini va directamente desde el navegador a Google.

Los recordatorios se guardan en el navegador de este dispositivo; limpiar los datos del sitio puede borrarlos. No generan avisos cuando la página está cerrada y no se sincronizan automáticamente. Exporta el `.ics` e impórtalo en Google Calendar.

Esta versión no lee Gmail, no consulta contactos, no envía correos automáticamente ni accede directamente a Google Calendar. Para enviar un correo, revisa el borrador en tu aplicación de correo y pulsa enviar allí. La integración OAuth directa con Google sería una fase posterior que requiere configurar consentimiento y credenciales de OAuth.

La voz se activa únicamente al pulsar el botón. El dictado puede no estar disponible según la configuración del navegador/dispositivo. Como es una página estática, no puede controlar otras aplicaciones ni funcionar como asistente siempre escuchando.
