# Compatibilidad Chromebook y ejecución local

## Escenarios
- **Abrir `index.html` desde Archivos:** la interfaz HTML/CSS puede mostrarse si ChromeOS permite abrir el archivo local.
- **JavaScript local:** la lógica embebida evita depender de módulos ES, importaciones o servidores locales.
- **Almacenamiento:** `localStorage` puede estar disponible para el origen local, pero su persistencia puede variar entre perfiles y políticas.
- **Micrófono:** requiere permiso y soporte de `getUserMedia`; ChromeOS puede bloquearlo en archivos locales.
- **Reconocimiento de voz:** usa `SpeechRecognition` o `webkitSpeechRecognition` si existen. No está garantizado y algunos motores necesitan servicios de red del navegador.
- **Voz de salida:** usa `SpeechSynthesis`; las voces dependen de ChromeOS.
- **Conexiones a IA:** no existen en el paquete. No se puede hablar con un modelo remoto sin un endpoint permitido y un backend seguro.

## Si una función falla
1. Si la página no abre, confirma que has descomprimido el ZIP y abre el HTML dentro de la carpeta.
2. Si el micrófono no funciona, prueba el chat escrito; no intentes saltarte políticas de administración del dispositivo.
3. Si no hay voz española, revisa las voces que ChromeOS ofrece o desactiva «Leer respuestas en voz alta».
4. Si la página abre pero no hay IA, es el comportamiento esperado de esta edición sin backend.

## Condición para declarar compatibilidad
Solo se marcará como compatible con el Acer concreto después de probar apertura, almacenamiento, micrófono, reconocimiento y voz en ese dispositivo. Hasta entonces: diseñado para Chromebook; compatibilidad real pendiente.
