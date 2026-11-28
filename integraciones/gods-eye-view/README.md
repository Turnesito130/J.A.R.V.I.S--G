# Integración GOD'S EYE VIEW en J.A.R.V.I.S-G

## Objetivo
Integrar el proyecto oficial [bilawalsidhu/gods-eye-view](https://github.com/bilawalsidhu/gods-eye-view) como módulo de exploración geoespacial dentro de la consola holográfica de J.A.R.V.I.S-G.

## Estado de esta primera fase
- La interfaz de J.A.R.V.I.S tiene un botón **GOD'S EYE**.
- Los comandos «ponme la Tierra», «abre el globo» y «ponme GOD'S EYE» abren el panel integrado.
- «Cierra el globo» oculta el panel sin cerrar la conversación.
- El panel carga la instancia del módulo desde `http://localhost:4173/` por defecto.
- Se puede cambiar la URL antes de cargar la interfaz definiendo `window.JARVIS_CONFIG = { godsEyeUrl: "https://TU-SERVIDOR/" }`.
- Se conserva el enlace a la aplicación independiente como alternativa.

## Lo que falta para que funcione de extremo a extremo
El repositorio oficial no ofrece aún un servicio alojado público para incrustar; la web oficial indica que la versión alojada está en preparación. Por eso el panel necesita una instancia propia de GOD'S EYE VIEW ejecutándose en un servidor accesible por HTTPS. La URL localhost solo sirve cuando el servidor se ejecuta en el mismo dispositivo; no resuelve el caso del Chromebook administrado.

## Instalación del motor oficial
El proyecto requiere Node.js 24.14+ o 26.x, dependencias instaladas y su servidor Vite. La guía actual indica que el servidor local abre en `http://localhost:4173`. Consulta siempre las instrucciones actuales del repositorio oficial:
- https://github.com/bilawalsidhu/gods-eye-view
- https://github.com/bilawalsidhu/gods-eye-view/blob/main/CONTRIBUTING.md

La instancia debe desplegarse detrás de HTTPS y con sus proxies/secretos configurados en servidor. No incrustar claves API en el HTML de J.A.R.V.I.S.

## Alcance y honestidad
Esta fase conecta la **interfaz y el comando de apertura** con una instancia desplegable. No copia todavía el código fuente completo del proyecto ni implementa el despliegue remoto, el puente MCP o la sincronización de estado entre la voz de J.A.R.V.I.S y el globo. No afirmar que las capas en directo están operativas hasta probar una instancia real.
