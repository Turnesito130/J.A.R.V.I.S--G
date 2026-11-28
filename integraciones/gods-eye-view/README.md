# GOD'S EYE VIEW — integración completa en J.A.R.V.I.S-G

## Fuente oficial fijada

- Repositorio: https://github.com/bilawalsidhu/gods-eye-view
- Commit upstream fijado: `3e3e499d7b5a6e40fcae3c4656f2f60838184b59`
- Integración: submódulo Git en `integraciones/gods-eye-view/motor`
- Licencia del código upstream: MIT. Conservar `LICENSE`, `THIRD_PARTY_NOTICES.md` y avisos. Los datos/recursos de terceros tienen condiciones separadas y NO quedan cubiertos automáticamente por MIT.

## Por qué se usa un submódulo

El repositorio upstream tiene miles de archivos y numerosos recursos binarios/datasets. El submódulo fija una versión exacta del proyecto original, evita una copia incompleta o alterada y permite actualizarlo explícitamente cuando se audite una nueva versión. El código íntegro se obtiene al clonar J.A.R.V.I.S con:

```bash
git clone --recurse-submodules https://github.com/Turnesito130/J.A.R.V.I.S--G.git
cd J.A.R.V.I.S--G
git submodule update --init --recursive
```

Si ya se clonó sin submódulos:

```bash
git submodule update --init --recursive
```

Esto es una referencia versionada al repositorio completo, no una copia independiente de todos sus blobs dentro del historial de J.A.R.V.I.S. No se debe afirmar que el motor se ha ejecutado ni desplegado por el hecho de añadir el submódulo.

## Inventario funcional a preservar

El README upstream y su catálogo describen, entre otras, estas áreas que deben auditarse una por una:
- Globo 3D, terreno, mapas/imagery, navegación, búsqueda geográfica y compartir/restaurar vistas.
- Capas de vuelos civiles y militares, flotas/modelos 3D, barcos, satélites, GNSS, lanzamientos y contactos cercanos.
- Terremotos, incendios, meteorología, calidad del aire, imágenes recientes, tráfico, transporte público, bicicletas, rutas, infraestructura, cables submarinos y cámaras públicas.
- Radio/SDR, modo cabina, seguimiento, trails, HUD, estilos de sensor (CRT/NVG/FLIR/Noir), overlays y detección visual.
- Voz y consultas del globo, anotaciones/whiteboard, rutas y polígonos, Director Mode, escenas, tours, importación/exportación y enlaces compartibles.
- Servidor de proveedores, cachés, configuración de claves, MCP, herramientas para agentes, pruebas, documentación, internacionalización y recursos.

La lista es un punto de partida; el inventario definitivo debe generarse desde el catálogo real de capas, acciones, comandos, paneles, rutas del servidor y suites de pruebas del commit fijado. No se considera completa por enumerar solo las funciones promocionadas.

## Requisitos y puesta en marcha

El upstream requiere Node.js `>=24.14 <25` o `>=26 <27`; usa Vite y Cesium, y su guía indica `npm ci`, `npm run doctor`, `npm run dev` y apertura en `http://localhost:4173`. Consulta el README y CONTRIBUTING del propio submódulo antes de desplegar.

No hay servidor remoto configurado todavía. La URL local solo sirve si el motor corre en el mismo dispositivo; para el Acer se necesitará un despliegue remoto HTTPS que respete las restricciones de origen, CSP, cámara/micrófono y claves.

## Límites de datos, privacidad y uso

La licencia MIT cubre el código, no los datos de terceros. La licencia upstream advierte expresamente sobre conjuntos no comerciales (incluidos cables submarinos de TeleGeography y el evento Bhote Koshi) y condiciones propias para fuentes como Google Maps/OpenSky. Antes de distribuir o usar comercialmente, se debe revisar `LICENSE`, `DATA_SOURCES.md` y `THIRD_PARTY_NOTICES.md`, y excluir o licenciar los conjuntos que no correspondan.

J.A.R.V.I.S no debe añadir funciones para identificar personas privadas ni rastrearlas. La integración debe limitarse a información pública y usos legítimos, respetando términos, privacidad y controles de acceso.

## Estado real

- [x] Botón y panel de entrada en la interfaz de J.A.R.V.I.S.
- [x] Comandos locales de interfaz para abrir/cerrar el panel.
- [x] Submódulo fijado a un commit upstream concreto, que conserva el proyecto completo como fuente.
- [ ] Clonar/descargar el submódulo y verificar su contenido en un entorno de construcción.
- [ ] Ejecutar `npm ci`, `npm run doctor`, `npm test` y `npm run build` en Node compatible.
- [ ] Desplegar instancia HTTPS remota para el Chromebook.
- [ ] Verificar que iframe/panel admite la política de embedding; ajustar CSP/X-Frame-Options o integrar como ruta de aplicación si no.
- [ ] Conectar de forma segura la voz de J.A.R.V.I.S con los comandos del motor, sin duplicar ni sustituir el sistema de voz nativo sin pruebas.
- [ ] Probar capa por capa, comando por comando, herramientas de agente/MCP, escenas, ajustes, proveedores y fallos de red.
- [ ] Completar matriz de paridad con el upstream y documentar excepciones justificadas.

**No se declarará terminado hasta que todas las funciones del commit upstream estén inventariadas, las que se puedan integrar estén verificadas y cualquier excepción esté explicada.**


## Verificación reproducible añadida

- `verify-upstream.mjs` comprueba que el submódulo está inicializado, que existen los directorios/archivos esenciales y que el checkout coincide exactamente con el SHA fijado.
- `.github/workflows/gods-eye-view.yml` inicializa submódulos recursivamente, prepara Node 24.14, instala dependencias con `npm ci`, ejecuta `npm test` y `npm run build` del proyecto original.
- La workflow se ejecuta en cambios de esta integración y también manualmente.

**Estado de CI:** la automatización está añadida, pero todavía no hay un resultado de ejecución verificado. Un workflow escrito no equivale a pruebas pasadas. Cuando GitHub Actions termine, se registrará el resultado real y se corregirán los fallos antes de avanzar.


## Inventario detallado del código upstream

Se generó `INVENTARIO-UPSTREAM.md` desde el árbol Git del commit fijado y su `package.json`. Recoge 34 familias de capas, 16 directorios de proveedores, 35 módulos de proveedor y las 216 exportaciones públicas declaradas. Es una lista de auditoría, no una declaración de que esas funciones ya estén conectadas o probadas. Cada elemento debe cruzarse con controles, fuentes de datos, comandos de voz y tests.
