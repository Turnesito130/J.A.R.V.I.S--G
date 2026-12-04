# J.A.R.V.I.S. para ChromeOS (versión inicial)

Asistente web en español, sin dependencias, pensado para ChromeOS. No requiere Linux. Abre `index.html` en Chrome o publica el repositorio con GitHub Pages.

## Qué incluye

- Interfaz adaptable a móvil/Chromebook.
- Chat con Gemini 2.5 Flash mediante una clave de Gemini API.
- Dictado por voz si el navegador lo soporta y lectura de respuestas con voz del sistema.
- Redacción de correo con `mailto:`: abre la aplicación de correo para que revises y envíes tú.
- Recordatorios locales con exportación a `.ics`, importable en Google Calendar.
- Los recordatorios quedan guardados en el almacenamiento local del navegador.

## Coste y límites

El proyecto no tiene cuotas, hosting obligatorio ni dependencias de pago. Gemini requiere internet y una clave API creada en Google AI Studio. Google ofrece acceso gratuito sujeto a límites, disponibilidad y condiciones que pueden cambiar; no se garantiza uso ilimitado. No introduzcas datos sensibles en el chat.

La clave se introduce en la página y solo vive en la pestaña actual; no se guarda en el repositorio ni en `localStorage`. Como cualquier uso de Gemini API desde una página estática, la clave puede ser visible para quien tenga acceso a esa pestaña/dispositivo. Crea una clave separada y revócala si se expone.

## Uso en Chromebook

1. Descarga el repositorio como ZIP desde **Code → Download ZIP** y descomprímelo en Archivos.
2. Abre `index.html` con Chrome.
3. Para Gemini, crea una clave API en [Google AI Studio](https://aistudio.google.com/apikey), pégala en **Configuración** y pulsa **Usar**.
4. Permite el micrófono cuando Chrome lo solicite para dictar. También puedes usar el teclado.
5. Añade recordatorios desde el formulario. Pulsa **Exportar calendario .ics** y luego importa el archivo en Google Calendar.

## Importante: alcance actual

Esta versión **no lee Gmail, no accede a tus contactos y no sincroniza eventos automáticamente con Google Calendar**. Los botones abren Gmail/Calendar; los correos se preparan en tu cliente de correo y requieren que confirmes el envío. El archivo `.ics` debe importarse manualmente. El acceso directo de Gmail y la integración OAuth de Google son mejoras posteriores que requieren configurar consentimiento OAuth y credenciales en Google Cloud; nunca se deben publicar secretos en el repositorio.

Tampoco mantiene una escucha permanente para “Oye Jarvis”: el micrófono solo se activa al pulsar el botón, por permisos y limitaciones del navegador.
