# GOD'S EYE VIEW — motor incorporado en J.A.R.V.I.S-G

## Código original incorporado

- Proyecto oficial: https://github.com/bilawalsidhu/gods-eye-view
- Commit upstream fijado: `3e3e499d7b5a6e40fcae3c4656f2f60838184b59`
- Carpeta dentro de J.A.R.V.I.S: `GOD'S EYE VIEW/`
- Licencia del código upstream: MIT. Se conserva el archivo `GOD'S EYE VIEW/LICENSE`.
- El código está copiado como archivos normales en esta rama; ya no se usa un submódulo Git.

Se han verificado en GitHub archivos reales del motor, entre ellos `package.json`, `package-lock.json`, `LICENSE`, `README.md`, `index.html`, `vite.config.js`, `src/app/application.js` y `server/standalone/key-setup.js`. Esto confirma que no se ha añadido solo un enlace o una maqueta.

## Instalación, pruebas y compilación

El upstream declara Node.js `>=24.14.0 <25` o `>=26 <27`. La automatización de esta rama prepara Node 24.14, ejecuta `npm ci`, `npm test` y `npm run build` dentro de `GOD'S EYE VIEW/` antes de guardar una nueva copia.

La existencia de esos pasos en el workflow no demuestra por sí sola que hayan terminado correctamente. El resultado debe verificarse en la ejecución de GitHub Actions.

Para ejecutar manualmente en un equipo compatible:

```bash
cd "GOD'S EYE VIEW"
npm ci
npm run doctor
npm test
npm run build
npm run dev
```

El servidor de desarrollo upstream usa el puerto 4173 según su configuración/documentación actual.

## Funciones del motor que deben preservarse y verificarse

El proyecto upstream contiene un globo Cesium 3D, capas y fuentes geoespaciales, datos de vuelos/barcos/satélites y otros eventos, terreno e imágenes, búsqueda y navegación, vistas cockpit/HUD, seguimiento, escenas, herramientas de voz, proveedores de datos, servidor/MCP, ajustes, documentación y pruebas. El inventario funcional definitivo debe cotejarse con los catálogos y pruebas del commit fijado; no se considera completa una función solo porque aparezca en el README promocional.

## Integración en la interfaz de J.A.R.V.I.S

La consola tiene botón y panel GOD'S EYE, además de comandos locales para abrir/cerrar el globo. La URL por defecto apunta a `http://localhost:4173/`. Eso solo funciona si el servidor del motor está ejecutándose y accesible desde el mismo dispositivo.

**Para el Acer Chromebook del usuario, aún hace falta un despliegue remoto HTTPS** y configurar `window.JARVIS_CONFIG.godsEyeUrl` con esa URL. No hay un hosting remoto configurado ni una URL pública operativa en este momento. Tampoco se ha probado todavía que la política de seguridad del servidor permita mostrarlo dentro del iframe.

## Datos, licencias y privacidad

MIT cubre el código, no todos los datos o servicios externos. Revisar `GOD'S EYE VIEW/DATA_SOURCES.md`, `THIRD_PARTY_NOTICES.md` y los términos de cada proveedor. Algunas fuentes/datasets tienen restricciones no comerciales, cuotas, atribución o credenciales propias. Las claves privadas deben permanecer en el servidor, nunca en el HTML público.

No añadir reconocimiento facial, identificación de personas privadas ni seguimiento individual. Usar solo datos públicos y fuentes legítimas conforme a sus términos.

## Estado honesto

- [x] Código fuente upstream copiado dentro de `GOD'S EYE VIEW/` en la rama de integración.
- [x] Referencia al submódulo eliminada.
- [x] Botón y panel GOD'S EYE existentes en la interfaz J.A.R.V.I.S.
- [x] Workflow actualizado para instalar dependencias, ejecutar pruebas y compilar el motor.
- [ ] Confirmar resultado verde de npm ci / npm test / npm run build.
- [ ] Desplegar el motor en HTTPS remoto para el Chromebook.
- [ ] Configurar la URL remota y verificar el iframe en la interfaz holográfica.
- [ ] Conectar comandos de voz de J.A.R.V.I.S a las acciones reales del globo.
- [ ] Probar capas, proveedores, escenas, ajustes, voz, MCP y fallos de red de forma sistemática.

No se declara terminado hasta que el motor se abra y funcione dentro de J.A.R.V.I.S en el dispositivo objetivo, con las limitaciones de datos y servicios documentadas.
