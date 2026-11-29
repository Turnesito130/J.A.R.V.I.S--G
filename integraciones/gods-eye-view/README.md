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

### Inserción segura dentro de J.A.R.V.I.S

En Codespaces, J.A.R.V.I.S. usa el mismo origen reenviado y abre el motor con `?embed=1`. El lanzador establece `GEV_EMBED_FRAME_ANCESTORS='self'`: el navegador solo permite que la consola del mismo origen inserte el globo. La protección anti-iframe del motor permanece activa para el resto de páginas.

### Lanzamiento remoto desde GitHub Codespaces

Se añadió `.devcontainer/devcontainer.json` con Node 24.14, instalación automática de dependencias y puerto 4173 privado. El script `.devcontainer/start-codespace.sh` arranca el servidor, copia la interfaz J.A.R.V.I.S a `GOD'S EYE VIEW/public/jarvis/` y sirve ambas aplicaciones desde el mismo origen. Así, al abrir `/jarvis/`, el botón GOD'S EYE carga el globo desde la raíz del mismo servidor y evita depender de localhost en el Chromebook.

Pasos para el usuario:
1. Abrir el repositorio J.A.R.V.I.S en GitHub y seleccionar la rama `integracion/reutilizacion-proyectos`.
2. Crear un Codespace desde esa rama usando la configuración del repositorio.
3. Esperar a que termine `npm ci` y a que el servidor arranque.
4. Abrir el puerto privado 4173 y navegar a `/jarvis/` para entrar en la consola J.A.R.V.I.S. El globo también estará disponible en la raíz del mismo puerto.

El puerto se configura como **privado**, no público. El uso de Codespaces está sujeto a las cuotas y condiciones vigentes de la cuenta; detener el Codespace cuando no se utilice evita dejarlo consumiendo horas.

Esta configuración está preparada en el repositorio, pero aún no se ha creado ni arrancado un Codespace real desde la cuenta del usuario. No se afirma que el Acer ya lo haya probado.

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
