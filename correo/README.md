# Módulo de correo seguro

Este módulo implementa el flujo de revisión por voz antes de enviar correos.

## Flujo
1. Preparar un borrador con destinatario, asunto y cuerpo.
2. Leer en voz alta destinatario, asunto y cuerpo completos.
3. El usuario aprueba expresamente esa versión.
4. Solo entonces se permite invocar el adaptador de envío.
5. Cualquier edición invalida la aprobación y exige volver a leer el borrador.

## Seguridad
- No adivina direcciones ni resuelve contactos por nombre: el backend debe proporcionar un destinatario verificado.
- No guarda contraseñas ni tokens OAuth en el navegador.
- El módulo no envía nada por sí solo: requiere que el backend inyecte `sendMessage`.
- Si Gmail no está conectado, el envío falla de forma cerrada y el mensaje no se envía.
- No hay envío automático por reconocimiento de voz; el comando de confirmación debe convertirse en una acción explícita validada por el backend.

## Archivos
- `flujo-correo.mjs`: máquina de estados reutilizable.
- `index.html`: demo de revisión y lectura en voz alta.

## Prueba
Servir esta carpeta desde HTTPS o localhost y abrir `index.html`. La demo permite preparar, leer, editar, aprobar y cancelar; el botón de envío permanece bloqueado hasta conectar Gmail.

## Pendiente
- OAuth 2.0 de Google en backend y permisos mínimos de Gmail.
- Resolver contactos de forma inequívoca y mostrar dirección completa.
- Implementar adaptador de creación de borradores y envío con Gmail API.
- Pruebas automatizadas de permisos, cancelación, edición tras aprobación, errores de red y confirmación de destinatario.
