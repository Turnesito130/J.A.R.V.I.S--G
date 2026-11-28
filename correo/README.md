# Módulo de correo seguro — J.A.R.V.I.S-G

## Incluido en esta fase
- Borrador con destinatario, asunto, cuerpo y metadatos de adjuntos.
- Lectura completa en voz alta antes de aprobar.
- La aprobación queda vinculada a la versión exacta; cualquier edición la invalida.
- Verificación explícita de la dirección del destinatario.
- Resolución de contactos solo por coincidencia exacta y única (ver `contactos.mjs`).
- Límite de tamaño para adjuntos.
- Bloqueo de modificaciones/cancelación durante un envío.
- Clave de idempotencia por intento para que el adaptador backend pueda evitar duplicados.
- Registro de eventos sin guardar el cuerpo del correo.
- Falla cerrada si no existe adaptador Gmail.

## Seguridad y privacidad
No se guardan contraseñas ni tokens OAuth en el navegador. El backend debe usar OAuth 2.0, permisos mínimos, validar destinatario y adjuntos, y gestionar las claves de idempotencia. El historial de esta capa solo emite metadatos; su persistencia debe implementarse en backend con política de retención y protección apropiadas.

## Pruebas
Ejecutar con Node.js 20 o superior:
`node --test correo/flujo-correo.test.mjs`

## Pendiente antes de uso real
- Backend OAuth de Google y Gmail API.
- Adaptador para crear borrador y enviar con Gmail; el backend debe aplicar idempotencia.
- Lectura de contactos desde Google People/Gmail con consentimiento.
- UI para adjuntar archivos reales, validación de contenido/tipo y lectura de los nombres.
- Reconocimiento de voz continuo y comandos naturales integrados en la interfaz general.
- Persistencia segura de borradores y auditoría.
- Pruebas en navegador/dispositivo y flujo extremo a extremo con cuenta de prueba.
