# 📝 Changelog

!!! quote "Historial de cambios"
    Todas las modificaciones importantes del **Libro del Desarrollador Web** se documentan aquí. El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/) y el proyecto se adhiere a [Semantic Versioning](https://semver.org/lang/es/).

---

## 🏷️ Tipos de cambios

| Badge | Significado |
| :--- | :--- |
| 🆕 `Añadido` | Nueva funcionalidad, capítulo o recurso |
| 🔧 `Cambiado` | Cambio en funcionalidad existente |
| 🐛 `Corregido` | Corrección de errores |
| 🗑️ `Eliminado` | Funcionalidad o contenido eliminado |
| 🔒 `Seguridad` | Corrección de vulnerabilidades |
| 📝 `Documentación` | Mejoras en la documentación |
| 🎨 `Estilo` | Cambios visuales o de diseño |
| ⚡ `Rendimiento` | Mejoras de velocidad o eficiencia |

---

## [Unreleased]

### 🆕 Añadido
- **Diagramas de aprendizaje**: esquemas comentados para la cascada de CSS, la validación de formularios y el flujo de Git con revisión de cambios.
- **Vídeos relacionados**: los capítulos de HTML, CSS y JavaScript enlazan a vídeos que se abren bajo demanda en un diálogo; la sección de vídeos enlaza también a cada capítulo. Sin soporte de diálogo, los enlaces siguen disponibles en YouTube.
- **Retos con pistas progresivas**: las cinco actividades ofrecen tres pistas antes de la solución. El contador explica las limitaciones de almacenamiento del editor aislado, la galería usa un diálogo accesible y el formulario de ejemplo valida sin enviar datos.

### 🐛 Corregido
- **Vídeo de HTML**: sustituido el enlace que se había vuelto privado por un curso público de HTML y CSS de freeCodeCamp Español.
- **Ejemplos de CSS, Git y formularios**: especificidad sin suma engañosa, flujo de trabajo con revisión, advertencias sobre cambios que pueden perderse y validación accesible que no afirma enviar datos. Las comprobaciones ejercitan los ejemplos de validación.

### 🎨 Estilo
- **Identidad futurista**: portada, niveles, tarjetas, diario y recursos de proyectos renovados con ilustraciones; retrato ilustrado en la portada independiente, logotipo e iconos PWA actualizados, imagen social y póster con el QR verificado. Las ilustraciones se identifican como tales y no muestran interfaces ni lugares reales.
- **Retrato de perfil en la portada de `urukais.com`**: la sección «Sobre mí»
  gana una foto de Manuel Casimiro Carrasco en la ficha «En resumen». La imagen
  va **incrustada en el propio fichero** como data URI (10 KB, recortado y
  comprimido), para que la portada siga siendo un único fichero sin dependencias
  locales, con `alt` descriptivo y `loading="lazy"`.
- **Diseño revisado y efectos visuales en «Sobre mí»**: la ficha «En resumen»
  estrena franja degradada en la parte superior y se eleva al pasar el cursor,
  el retrato lleva un aro degradado que brilla al hacer hover, la primera letra
  de la primera frase se agranda con el degradado de la portada y las filas de
  la ficha se resaltan al pasar el cursor. Todo respeta `prefers-reduced-motion`.

### 📝 Texto
- **«Sobre mí» reajustado**: el texto de la portada se reescribió con las
  correcciones del autor: «un manual abierto que está al servicio de lectores de
  medio mundo» y la ficha «En resumen» pasa a decir «Idiomas: Español y
  catalán».
- **Aportación «Invítame un café» funcional**: la portada y la página «Apoya el
  Proyecto» del libro enlazan a la pasarela real de Buy Me a Coffee
  (`buymeacoffee.com/urukaisky`), que funciona. El enlace anterior
  (`buymeacoffee.com/urukais`) era un 404 y se ha eliminado. La prueba de
  donaciones pasa a verificar que la pasarela sea la real y que no quede ninguna
  otra muerta.

- **Música ambiente y efectos visuales en la portada de `urukais.com`**: el `index.html`
  gana un botón de reproducción en la cabecera que arranca una **ambientación sonora
  con Web Audio** (progresión Am → F → C → G con pad, arpegio y bajo), sin ficheros
  externos: nace del navegador. Visualmente, el hero gana una capa de partículas
  luminosas con parallax, el título un brillo que respira, bloques que aparecen al
  hacer scroll (`IntersectionObserver`) y un igualador animado en el botón de música.
  Todo respeta `prefers-reduced-motion` y la regla de la portada: un único fichero,
  sin dependencias locales ni analítica.
- **Arreglos de Lighthouse en la portada**: el título dejaba de usar degradado
  transparente (axe lo mide como contraste fallido) y pasa a un color sólido
  `#c4b5fd` con brillo animado; el CSS de Google Fonts se carga con `preload` para
  no bloquear la renderización; y el pulso del punto verde se mueve de `box-shadow`
  a `transform` (animación compuesta). El informe HTTPS («insecure request») se resuelve
  al fusionar este PR: el workflow commitea el fichero nuevo, Pages reconstruye y
  GitHub emite el certificado.

### 🆕 Añadido
- **Comprobaciones de navegador (`npm run verifica`)**: suite en Node con jsdom que carga el `site/` construido, ejecuta los scripts del sitio y **pulsa los botones**. Los tests de Python leen el HTML y no ven nada de esto: 82 botones de «Copiar enlace» sin un solo listener y la respuesta del quiz escrita en el HTML pasaron por ahí sin que nadie chistara. Comprueba cuatro cosas: que copiar copia y lo confirma, que el quiz arranca al primer clic y no revela la respuesta, que la galería filtra, y que ningún `data-*` del proyecto se queda sin quien lo lea (registro cerrado: un gancho nuevo sin declarar hace fallar la suite). Corre en CI después de construir.
- **Estilos de la galería de proyectos de lectores**: `proyectos-lectores.md` se escribió entera en HTML dentro de un `.md` y nunca tuvo CSS. Las seis tarjetas salían como bloques de texto pegados y el formulario de envío como campos sueltos a ancho completo. Ahora hay rejilla, tarjetas con borde y sombra, etiquetas de tecnología y formulario en una columna decente.

- **`scripts/estado-dominio.py`**: cuenta en un vistazo si el dominio caduca, si el correo tiene SPF, DKIM y DMARC, si `libro.` apunta a GitHub Pages y si `urukais.com` ya sirve la portada o sigue la página de cortesía de OVH. Sin dependencias. Enseñó un caso que a mano parecía una mentira: OVH ya tiene el dominio pagado hasta 2027 (`registrar expiration`) mientras el registro raíz aún dice 2026. Las dos cosas son ciertas. Distingue «el registro no existe» de «no se pudo preguntar»: sin conexión no acusa a nadie.

- **Datos estructurados schema.org**: `WebSite`, `Person` y `Book` en todas las páginas, más `BreadcrumbList` en las que tienen navegación. Valores tomados de `mkdocs.yml`, no escritos a mano. Antes el sitio no decía en ninguna parte «esto es un libro»: Google lo trataba como una web cualquiera. Dos tests nuevos: que el JSON-LD sea parseable en las 125 páginas y que la portada declare el libro.
- **Quince diagramas nuevos** en los capítulos que explican un concepto de flujo o arquitectura: el viaje de una petición (08), el event loop (12), la pirámide de tests (16), feature-first frente a layer-first (18), una petición full-stack (19), del commit a producción (20), el ciclo de vida de un web component (21), PWA sin red (22), WebSocket frente a polling (23), dónde se corta cada ataque (26), las etapas de Docker (34), GraphQL sin N+1 (35), host y remoto (36), RAG (37) y capas de defensa (38). De 29 capítulos sin diagrama se pasa a 14: los 15 que lo necesitaban ya lo tienen. Los 32 del sitio validados con `mermaid.parse` —el parser real—, no solo compilados: `mkdocs build` no detecta un diagrama roto.
- **Resumen final en los 38 capítulos**: cada uno cierra con «Lo que te llevas» (tres puntos concretos, sacados de lo que el propio capítulo promete enseñar) y un aviso «Si solo te llevas una idea». Era la última deuda de contenido: los 38 capítulos acababan en los botones de compartir.
- **Ocho ejercicios resueltos nuevos (31–38)**: Testing E2E con Playwright y Page Object, Server Components con el filtro en la URL, middleware edge con `Vary` y plan B, Dockerfile multi-stage de 28 MB con healthcheck, GraphQL con DataLoader contra el N+1, micro-frontends que sobreviven a la caída del remoto, RAG con salida estructurada y CSP con nonce más SSRF con lista blanca. Con objetivo, solución comentada, conceptos clave, retos extra y errores frecuentes, como los 30 anteriores.
- **Ejercicio 33 estaba vacío**: tenía el encabezado `## 🧪 Ejercicio práctico` y nada debajo. Ahora tiene enunciado, pista y solución.
- Los ocho capítulos de la última tanda enlazan su ejercicio resuelto desde el propio capítulo.
- `mkdocs.yml`: bloque «Ejercicios (31–38)» en el menú y contador del sitio actualizado a 38 en índice, FAQ, roadmap, certificado y contribuir.

- Tests nuevos: anclas rotas, etiquetas corruptas en la página imprimible y código Python pegado en las páginas.
- `beautifulsoup4` declarado explícitamente en `requirements.txt` (antes era dependencia transitiva).
- **Orquestador de agentes** (`scripts/orquestador.py`): lanza en paralelo cinco auditores en Python —`qa`, `seo`, `seguridad`, `practica` y `analista`— sin claves de API ni conexión. Solo `qa` puede bloquear un PR. Nuevo workflow `Agentes · Auditoría de contenido` que publica el informe como comentario en cada Pull Request.
- **Contratos de contenido** (`scripts/agentes/contratos.py`): lo mínimo que debe cumplir un capítulo (descripción, objetivos, práctica, lenguaje en el código) y un ejercicio (plantilla de cinco secciones). Las reglas son datos, no código escondido.
- Página [**Tu primera contribución en 15 minutos**](contribuir-primera-vez.md) y página de [**Gobernanza del contenido**](gobernanza.md): qué hace cada agente, qué decide una persona y qué pruebas pasa un cambio.
- `CODE_OF_CONDUCT.md` y cuatro plantillas de issue nuevas (errata, ejercicio, capítulo, bug de UI), con selector ordenado y `config.yml`.
- README reescrito: qué es, para quién, cómo empezar y cómo contribuir en la primera pantalla.
- **Página de música arreglada**: el buscador no se ejecutaba (faltaba en `extra_javascript`) y llamaba a un proxy de Cloudflare que ya no responde. Ahora usa tres APIs públicas sin clave (iTunes, Deezer y Openverse de música libre) con respaldo entre ellas, y dice qué fuente ha usado.
- **Reproductor rediseñado**: no tenía **ningún** estilo propio (solo el ecualizador y el historial), así que el input, los resultados y los controles salían como HTML crudo. Ahora tiene buscador tipo píldora, tarjetas de resultado, portada, ecualizador y barra de progreso, con estados de carga y error, y adaptado a móvil.
- **Botón «✨ Explícame» retirado** de los 38 capítulos: usaba el mismo proxy muerto y solo producía «Error: Failed to fetch» en cada bloque de código. Primero quedó desactivado con una nota de reactivación; ahora se ha borrado también el código, que era un no-op: nadie lo usaba y solo invitaba a reanimar un endpoint muerto sin leer la historia.
- **Rutas de aprendizaje** ([`rutas.md`](rutas.md)): cuatro itinerarios con prerrequisitos, tiempo real, capítulos, entregable y criterios de «lo has conseguido». Portada y capítulo 01 apuntan ya a la ruta de 30 días en lugar de al capítulo suelto.
- **Póster promocional** (`assets/poster-libro.png`): imagen de 1080 × 1350 con la portada, las cifras y un QR al sitio, pensada para enviar por WhatsApp o imprimir. Se regenera con `scripts/poster/generar_poster.py`.
- **Página imprimible ampliada**: la presentación pasa a ser una página del sitio (`presentacion.html`) en vez de un fichero huérfano en la raíz.

- Test `tests/test_links.py`: falla si queda cualquier enlace interno roto o escapado sin reparar en el sitio generado.
- CI: comprobación de escapado, tests de humo y artefacto con el sitio construido.

---

### 🆕 Añadido
- **`tests/test_quiz_calidad.py`**: los quizzes se veían revisados porque «hay 113», no porque ninguna fuera buena. Esta batería mira lo que se puede medir sin opinar: que toda pregunta tenga su respuesta marcada, que no haya opciones repetidas ni preguntas con una sola opción, que las opciones no sean perezosas («Todas las anteriores», «Ninguna»), y un límite a la pista de longitud —si la correcta casi triplica a la media de las demás, el lector acierta midiendo, no sabiendo—. En el primer pase no encontró nada roto (113 preguntas, todas con respuesta marcada, sin opciones repetidas ni perezosas) pero sí once donde la correcta casi triplica a las demás: ahí se acierta midiendo, no sabiendo.

### 🆕 Añadido
- **`tests/test_avisos_renderizados.py`**: un `!!! note` dentro de un `<div>` no se convierte en aviso, se lee tal cual con sus tres exclamaciones. Pasó una vez y volverá, porque la rejilla de tarjetas invita a escribir dentro. El test recorre `docs/` contando `<div>` abiertos y cerrados, ignorando el código (vallado y en línea: una frase que menciona `<div>` no abre ninguno) y avisa del fichero y la línea.
### 🐛 Corregido
- **Agenda con fechas contradictorias**: las listas de próximos y anteriores y el calendario usan la misma fuente de datos confirmados, separan fechas según el día local y conservan los recordatorios personales en el navegador. Las fechas antiguas contradictorias se mantienen sin publicar hasta su revisión; una fecha pasada no garantiza que el evento se celebrara. También se ha retirado la promesa de una suscripción al calendario que aún no existe.
- **El «Código en GitHub» del Centro de Mando flotaba lejos de su tarjeta**: la rejilla de proyectos es un *grid*, y el `<p>` del enlace era un hijo suelto, así que ocupaba una celda propia al final de la fila. Ahora cada tarjeta vive en su bloque y el enlace va debajo, como se pretendía. Lo encontré en una captura del navegador real, no en los tests: el HTML era válido y el enlace estaba donde tocaba para jsdom, pero no para los ojos.
- **Un aviso de `proyectos-lectores.md` se veía como texto literal** (`!!! note "Proyectos de ejemplo"`): estaba dentro del `<div class="proyectos-grid">`, y Markdown no procesa nada dentro de un bloque HTML crudo. Movido fuera.
- **El campo «Título del reto» cortaba su marcador** a mitad de frase («Ej: Generador de contraseñas se…») porque ocupaba media columna. Ahora ocupa la fila entera.
- **Ocho preguntas del quiz enseñaban basura en la respuesta correcta**: la opción se leía `B) >Un formato binario…`, con el cierre de la etiqueta pegado al texto. Era un resto de la migración de `data-answer` a `data-correct` (PR #57) que se comió el cierre de la etiqueta. Y caía **siempre en la correcta**, así que además delataba cuál era: ocho de 113 se acertaban mirando. Corregidas las ocho.
- **Una pregunta del 33 regalaba la respuesta**: la opción falsa era «A) Ninguna», que se descarta sin saber nada. Sustituida por una falsa que parece buena («la CDN ejecuta código y la Edge Function solo cachea»).
- **Cinco preguntas donde la correcta se distinguía por tamaño**: la buena era una frase larga y las falsas un sintagma de dos palabras, así que se acertaba midiendo en vez de sabiendo. Se han alargado las falsas; la respuesta correcta no se ha tocado.
- **«Proponer un reto» salía sin estilos**: cinco campos a ancho completo, uno debajo de otro, con la flecha nativa del `<select>` (que cambia de tamaño según el navegador), el asterisco de obligatorio en rojo suelto y los dos botones de salida como botones de Material genéricos, sin relación con el formulario. Ahora es una rejilla de dos columnas (una en móvil), la descripción ocupa la fila entera, el `select` lleva flecha propia dibujada, el asterisco usa el color de marca y los botones van agrupados a la derecha, separados por una línea. Los formularios de Hall of Fame y de proyectos comparten las reglas.
- **La tarjeta del Centro de Mando Gamer apuntaba a un despliegue viejo**: `centro-mando-gamer-el-nino.vercel.app` (sin `-mmcq`), que ya no es el que funciona. Corregida, con el repositorio enlazado justo debajo. El enlace al repo va *fuera* de la tarjeta a propósito: un `<a>` dentro de otro `<a>` es HTML inválido y el navegador acaba partiendo el marcado.
- **Tres formularios enviaban a un 404**: los de *Proyectos de lectores*, *Hall of Fame* y *Retos de la comunidad* llevaban `action="https://formspree.io/f/TU_FORM_ID"`, el identificador de ejemplo de Formspree, sin sustituir nunca. Al pulsar «Enviar» el navegador salía del sitio y aterrizaba en un 404: quien se molestaba en rellenar perdía lo escrito. Y contradecían la política de privacidad del propio libro, que promete que no hay servidores de terceros.

    Ahora hacen lo mismo que el formulario de contacto, que sí funcionaba: `colaborar.js` valida los obligatorios (marca y enfoca el primero que falta) y ofrece **dos salidas reales** —tu gestor de correo o un issue prerrellenado en GitHub—. Sin `action`, sin terceros, sin perder nada. Los dos formularios que nunca tuvieron estilos ya los tienen.

    Ocho pruebas: una de ellas busca marcadores de posición (`TU_`, `XXXX`, `example.com`) en cualquier `action` del libro, para que no vuelva a colarse uno. Comprobado por sabotaje: devolver el `action` roto pone tres tests en rojo.

- **Los filtros de la galería de proyectos no hacían nada**: siete botones «Filtrar por nivel» sin script ni CSS que los atendiera. Se pulsaban y la página se quedaba igual. Ahora `filtros-proyectos.js` lee el nivel del texto de cada tarjeta (no hay dato duplicado que mantener), esconde el resto, marca el botón activo con `aria-pressed` y anuncia cuántos proyectos quedan.
- **Fecha de última revisión real en las 125 páginas**: `mkdocs-git-revision-date-localized-plugin` la saca del último commit de cada fichero y muestra «Última actualización» y «Creado» al pie. `ci.yml` pasa a `fetch-depth: 0` para que el plugin vea el historial completo; sin eso pondría la fecha del build en todas. (El build estricto de los PR vivía también en `qa-pr.yml`, ya fusionado en `ci.yml`.)
- `enable_git_follow`: si un fichero se movió de sitio, la fecha de creación sigue el renombrado. Por eso un capítulo puede decir «creado en octubre» y tener commits de hoy: se creó en octubre.
- La antigua regla `capitulo/fecha` pedía un `## Última revisión` escrito a mano en cada capítulo. Ahora comprueba que el plugin esté configurado, y el `qa` avisa **una sola vez** si el clon es superficial (`fechas/historial`) en lugar de 38 veces.

- **Quizzes desordenados en 15 capítulos**: el widget interactivo y el bloque de preguntas desplegables estaban en el orden que salió ese día, con tres títulos distintos para lo mismo (`Quiz`, `Quiz de repaso`, `Pon a prueba tus conocimientos`). Ahora todos siguen el mismo patrón: widget primero como *Pon a prueba tus conocimientos*, desplegable después como *Quiz de repaso*, y antes del resumen. **No se ha perdido ninguna pregunta**: el desplegable aportaba 34 que el widget no tenía.
- **Capítulo 17**: su quiz estaba pegado al párrafo anterior, sin encabezado ni separación.
- **Capítulo 16**: dos secciones de «Cobertura de tests» con el mismo comando. Los umbrales por tipo de proyecto del segundo bloque se han movido al primero y la repetición se ha eliminado.
- **Capítulo 32**: dos secciones de «Errores comunes» que repetían 4 de 5 errores. El ejemplo TypeScript (lo único propio del segundo bloque) se conserva dentro del bloque que queda.
- Nueva regla del `qa`: `capitulo/quizzes` comprueba orden, títulos y que el quiz vaya antes del resumen. Validada rompiendo un capítulo a propósito.

- **Código generador pegado en 5 páginas** (Retos, Diagramas, Entrevistas, Hall of Fame y Retos de la comunidad): al final de cada fichero quedó el script de Python que las generó (`open('docs/...').write(contenido)`), y se publicaba como texto en la web.
- **Página imprimible rota**: `mkdocs-print-site-plugin` no resuelve los enlaces "¶" ni los botones de Material. Sus 114 anclas apuntaban a IDs inexistentes y además generaba 1 etiqueta corrupta (`<h2 iapendientes-...>`), porque su función `update_anchor_ids()` sustituye el ID dentro de `id=` cuando el ID tiene una sola letra. Nuevo hook `hooks/print_page_anclas.py` que repara los IDs y reescribe 114 anclas + 47 enlaces a páginas. Verificado: 0 anclas rotas en las 1.612 de la página imprimible.
- **Glosario**: el índice A–Z no funcionaba en la página imprimible (los IDs de una sola letra se perdían). Ahora las 26 letras llevan ID explícito (`## A {#a}`).
- **Cinco páginas con un bloque de código sin cerrar** (`introduccion.md`, `roadmap.md`, `contribuir.md`, `capitulos/07-git.md`, `capitulos/17-rendimiento.md`): Markdown no avisa, así que todo lo que venía detrás se publicaba como texto dentro del bloque. Se perdían el diagrama de niveles, el gantt del roadmap, la plantilla de issue y los quizzes de los capítulos 7 y 17, entre otras cosas. El del capítulo 7 venía además de una plantilla de PR cortada a medias (`Añá`).
- **Tests de Markdown** (`tests/test_links.py`): detectan bloques sin cerrar en `docs/` y fences publicados como texto en `site/`. Distinguen el largo del fence (cuatro backticks anidan bloques de tres) y saltan las admoniciones indentadas; una mención dentro de `<code>```js</code>` es contenido legítimo.
- **Enlaces muertos a `#`**: 12 tarjetas de *Proyectos de lectores*, los botones *Reservar plaza* / *Enviar pregunta* de la Agenda y los enlaces de calendario. Ahora apuntan a secciones reales o a un issue de GitHub.
- **Enlaces a `ejemplo.html`** desde *Ejemplos*: en modo `navigation.instant` de Material abrían el HTML en la propia pestaña perdiendo el sitio. Ahora abren en pestaña nueva.
- **Hook `glightbox_defer.py`** existía pero no estaba registrado en `mkdocs.yml`: el script de GLightbox se cargaba bloqueando el parseo. Registrado (defer en 114 páginas).
- `mkdocs-static-i18n` figuraba en `requirements.txt` pero no se usaba (0 referencias en la configuración). Eliminada.

- **Doble escapado en 54 ficheros de `docs/`**: se colaron barras invertidas delante de comillas dobles, backticks y apóstrofos (restos de pasar los ficheros por una cadena JSON). Rompían las tablas del capítulo 07, los avisos (`!!! quote/tip`) de Retos, Hall of Fame, Entrevistas y Diagramas, todos los bloques de código de los 30 ejercicios, y dejaban el HTML de las tarjetas en crudo sin renderizar. Nuevo script `scripts/corregir-escapado.py` (con modo `--check` para CI) y nuevo test que lo vigila.
- **Entidades HTML escapadas dentro de bloques de código** (`&lt;`, `&gt;`) en los capítulos 14, 17, 21, 22, 26, 27 y 29: los ejemplos de HTML se veían como `&lt;button&gt;` en lugar de `<button>`.
- **Service Worker descuadrado**: el hook copiaba `javascripts/service-worker.js` mientras el registro esperaba un SW con `navigator.serviceWorker.register`. Ahora `docs/sw.js` es la única fuente de verdad (verificado por test), usa rutas relativas (funciona en subdirectorios) y estrena estrategia *stale-while-revalidate* para assets.
- **Página 404 vacía**: `overrides/404.html` era una plantilla Jinja que envolvía a `docs/404.md`, pero `404.html` es una *static template* del tema Material: se renderizaba la plantilla y se descartaba el Markdown, así que la 404 se publicaba con el título del sitio y sin contenido. Ahora el contenido vive en `overrides/404.html` con enlaces absolutos (funciona desde cualquier URL inexistente) y se ha eliminado el `docs/404.md` duplicado.
- **`quiz.js` y `landing.js` no se cargaban**: los quizzes de 39 páginas y el contador de la portada eran HTML muerto. Se han añadido a `extra_javascript` y ahora soportan `navigation.instant`.
- **`logros.js`, `logros-page.js` y `music-search.js`** solo se inicializaban en la primera carga: al navegar con `navigation.instant` dejaban de funcionar. Reinicialización en cada navegación.
- **Enlaces internos rotos**: `retos.md` desde Agenda, `retos/reto-*.md` desde Retos, `index.md#licencia` en Contacto y `../print_page/` en FAQ (404 en ese contexto).
- **Iconos PWA**: el manifest solo declaraba un SVG, así que la app no era instalable en Android/Chrome. Añadidos `icon-192.png`, `icon-512.png` (+ variante `maskable`), generados con `scripts/generar-iconos-pwa.py`.
- **Duplicados eliminados**: scripts de `javascripts/` en la raíz del repo que eran copias divergentes y sin uso de los de `docs/javascripts/`.

### 🐛 Corregido
- **El calendario de la agenda no se inicializaba en ninguna parte**: `docs/agenda.md` pinta `<div id="agenda-calendario">` y `initCalendar` de `custom.js` buscaba `#calendar`, un id que no existe en ninguna página: el script de FullCalendar se cargaba y el div salía vacío. Solo se comprobaba que el script estuviera en el HTML, no que nadie lo usara. Ahora el init apunta al id real (con test que exige que el id del HTML y el del script sean la misma cadena) y los eventos oficiales, antes incrustados en la lógica, se han sacado a `assets/js/agenda-eventos.js`.

### 🔒 Seguridad
- **Google Analytics ya pide permiso**: `mkdocs.yml` declaraba `analytics.provider: google`, y Material incrustaba el snippet de gtag.js en las 126 páginas. Las cookies `_ga` se instalaban al abrir cualquier página, antes de que el aviso se leyera. El aviso, además, tenía un solo botón —«Entendido»—: pedía permiso para algo ya hecho y no permitía decir que no.

    Ahora el proveedor es `custom`, con una plantilla propia vacía a propósito para que Material no emita nada, y `analitica-consentida.js` carga Google **solo tras pulsar «Aceptar»**. «Rechazar» pesa lo mismo, está al lado, y deja el sitio sin una sola cookie de terceros. El identificador sigue viviendo únicamente en `mkdocs.yml` y viaja al script en un `<meta>`. La elección se guarda y se puede cambiar desde el botón «Cookies» del pie.

    Once pruebas nuevas: cinco ejecutan el script con jsdom (sin elección, rechazando, aceptando y en las dos visitas siguientes) y una las seis comprobaciones del arnés de navegador. Comprobado por sabotaje: devolver el proveedor a `google` vuelve a meter GA en 40 páginas y los tests se ponen rojos.

### 🔧 Cambiado
- **La portada de `urukais.com` se publica en GitHub Pages**, desde el sitio de usuario `urukaisk-maker.github.io` (`CNAME urukais.com`), y ya no por FTP al alojamiento gratuito de OVH: OVH no ofrece ese alojamiento cuando el dominio ya tiene correo (MX Plan), y el plan de pago más barato son unos 87 €/año con IVA por un fichero de 24 KB. El DNS pasa a cuatro registros A en la raíz y un CNAME `www` → `urukaisk-maker.github.io` (instrucciones en `deploy/README.md`). `scripts/estado-dominio.py` vigila ahora esa configuración y comprueba la portada por HTTPS, con un test por cada caso; `deploy/publicar.py` se retira.
- **Navegación de capítulos**: 10 capítulos (01, 02, 05, 09, 10, 13, 30, 31, 32, 33) terminaban en los botones de compartir, sin enlace al siguiente. Ahora todos cierran con «Siguiente paso».
- **Roadmap**: la primera línea pendiente (rutas guiadas) pasa a completada.
- **Roadmap** con el estado real medido por los agentes: 8 capítulos sin ejercicio, 38 sin resumen, 29 sin diagrama.
- **Presentación** (`docs/presentacion.html`): corregido el móvil (la diapositiva de los 7 niveles no cabía y el pie tapaba el último), datos actualizados a v1.1.0 y 33 diagramas, y el MP3 se carga de forma perezosa para no generar un 404 en cada visita.
- **Un solo build estricto por PR**: `qa-pr.yml` repetía en cada pull request el `mkdocs build --strict` que `ci.yml` ya ejecutaba, con su instalación de dependencias y su caché aparte. El workflow se retira; la compilación estricta sigue obligatoria en `ci.yml`, que ya corría en los PR.
- **Las capturas ya no se commitean en la rama que las genera**: `.github/workflows/capturas.yml` hacía `git add -f` de los PNG (el `.gitignore` dice que no) y los empujaba a la rama de trabajo —master incluida, si el workflow se lanzaba desde ahí—. Ahora el commit se construye con un índice temporal y solo se publica en la rama `capturas`; la rama que ejecuta el workflow queda intacta. Los 14 PNG que ya estaban trackeados dejan de versionarse (`git rm --cached`).
- **Fallo de enlaces legible en el check**: cuando el chequeo de `links.yml` fallaba (p. ej. la ejecución semanal del 6 de diciembre), la anotación solo decía «exit code 2»: ni la URL rota ni el informe, que solo estaba en el job summary y en un log que además no se pudo recuperar. Ahora un paso extra publica como anotaciones de error las URLs con error o timeout del informe de lychee.
- **Actions actualizados al runtime Node 24**: `checkout@v5`, `setup-node@v5`, `setup-python@v6`, `upload-artifact@v6` y `github-script@v8`. Los `@v4`/`@v5`/`@v7` antiguos ejecutaban con Node 20, que GitHub marca como obsoleto en cada corrida.
- **Mega-menú (`dropdown.js`)**: los dos listeners que viven en `document` (Escape y clic fuera) se añadían en cada reconstrucción del panel y nunca se quitaban: cada navegación que reconstruía el menú dejaba dos handlers huérfanos detrás. Ahora se sustituyen en lugar de acumularse. Y el panel dejaba de declararse `role="menu"` —un rol que exige hijos `menuitem`, y aquí dentro hay un buscador y enlaces— para pasar a `role="dialog"` con `aria-label`, con `aria-expanded` en el botón que lo abre.

### 🗑️ Eliminado
- **Código muerto de `custom.js`**: `initQuiz()` —leía `data-answer`, un atributo que el sitio ya no pone en el HTML: la respuesta vive en `data-correct` y la gestiona `quiz.js`— e `initAiExplain()` —el botón «✨ Explícame» apuntaba a un proxy de Cloudflare muerto y llevaba desactivado desde el 29/11—. Con esto la comprobación de endpoints muertos de `tests/test_links.py` no tiene ni la declaración que antes toleraba.
- **Entrada obsoleta `data-progreso`** del registro de ganchos de `scripts/verifica-navegador.mjs`: el atributo ya no aparece en ningún HTML del sitio, y la comprobación inversa —que salta las entradas `inerte`— no lo delataba.

---

## [1.1.0] - 2026-11-27

### 🆕 Añadido
- Sistema de 5 agentes IA locales (`.claude/agents/`) junto con `CLAUDE.md` y `AGENTS.md` para mantenimiento a 0 €/mes.
- Workflow de CI estricta en `.github/workflows/qa-pr.yml` (`mkdocs build --strict` obligatorio en cada Pull Request).
- Hoja de estilos `docs/assets/css/efectos.css` con aparición suave y soporte `prefers-reduced-motion`.
- Refuerzo práctico completo: errores comunes, ejemplos modernos, variantes extra y checklists QA en los **38 capítulos**, **30 ejercicios**, **5 retos**, **7 proyectos** y **apéndices**.

### 🆕 Añadido
- Página de Música para programar con playlists embebidas de YouTube.
- Página de [Prensa y medios](prensa.md) con kit de prensa completo.
- Página de [Contacto](contacto.md) con formulario y canales directos.
- Página de [Sobre el autor](autor.md) con biografía, stack y proyectos.
- Página de [Preguntas frecuentes](faq.md) con más de 40 preguntas.
- Página de [Contribuir](contribuir.md) con guía técnica y plantillas.
- Página de [Agradecimientos](agradecimientos.md) ampliada.
- Página de [Glosario](apendices/glosario.md) ampliada de ~35 a ~90 términos.
- Sistema de quizzes interactivos en los capítulos.
- Botones de compartir en redes sociales al final de cada capítulo.

### 🔧 Cambiado
- Header rediseñado en una sola línea (logo + título + Explorar + buscador + repo).
- Mega-menú "Explorar" integrado en el header (antes en la barra de tabs).
- Footer premium con 5 columnas y línea de acento superior.
- Mejora de la accesibilidad general del sitio.

### 🐛 Corregido
- Mega-menú visible en móvil (ahora se oculta correctamente con CSS y JS).
- Error MIME de FullCalendar CSS (URL inexistente eliminada).
- Quirks Mode por falta de `<!DOCTYPE html>` en `main.html`.
- Orden del footer en el DOM.
- Enlaces rotos en varios capítulos.

### 🎨 Estilo
- Paleta de colores unificada (morado `#6a5acd` + cyan `#00bcd4`).
- Tipografía Inter + JetBrains Mono.
- Modo oscuro con contraste WCAG AA.
- Animaciones sutiles en hover de enlaces y tarjetas.

### ⚡ Rendimiento
- Lazy loading en imágenes y iframes de YouTube.
- CSS crítico inline en el header.
- Eliminación de dependencias no usadas.

---

## [1.0.0] — 2026-10-18

### 🎉 Lanzamiento inicial

Primera versión pública del libro, con todo el contenido fundamental.

### 🆕 Añadido
- **38 capítulos** organizados en **7 niveles**:
  - 🟢 Principiante (capítulos 01–06)
  - 🟡 Intermedio (capítulos 07–10)
  - 🟠 Avanzado (capítulos 11–18)
  - 🔴 Profesional (capítulos 19–20)
  - 🟣 Experto (capítulos 21–25)
  - 🔵 Élite (capítulos 26–30)
  - 🚀 Vanguardia (capítulos 31–38)
- **30 ejercicios resueltos** con soluciones comentadas.
- **14 diagramas Mermaid** de arquitectura y flujo.
- **5 retos semanales** con validación automática.
- **Sistema de logros** con `localStorage`.
- **Quizzes interactivos** al final de cada capítulo.
- **Editores de código en vivo** con iframes seguros.
- **Laboratorios StackBlitz** para Node.js.
- **Comentarios Giscus** anclados a GitHub Discussions.
- **Modo oscuro y claro** con persistencia.
- **PWA** instalable con soporte offline.
- **Versión imprimible** en PDF.
- **Buscador** con sugerencias y resaltado.
- **Comando Ctrl+K** para búsqueda rápida.
- **Progreso de lectura** con barra superior.
- **Newsletter** con modal de suscripción.
- **Cookie banner** conforme a RGPD.

### 🎨 Estilo
- Diseño premium con glassmorphism y gradientes.
- Tipografía Inter + JetBrains Mono.
- Modo oscuro con paleta adaptada.
- Animaciones sutiles en hover.
- Layout responsive (móvil, tablet, escritorio).

### 🔧 Infraestructura
- **MkDocs + Material for MkDocs** como generador.
- **GitHub Actions** para despliegue automático.
- **GitHub Pages** como hosting.
- **Dominio personalizado**: `libro.urukais.com`.
- **Google Analytics 4** para analíticas.
- **Google Search Console** para SEO.

---

## [0.9.0] — 2026-10-10

### 🆕 Añadido
- Primeros 20 capítulos del libro.
- Sistema básico de navegación con tabs.
- Búsqueda con `mkdocs-material` search.
- Modo oscuro.

### 🐛 Corregido
- Enlaces rotos en el índice.
- Erratas en los capítulos 01–05.

---

## [0.5.0] — 2026-09-25

### 🆕 Añadido
- Estructura inicial del proyecto.
- 10 primeros capítulos del nivel principiante.
- Configuración de MkDocs.
- Repositorio en GitHub.

### 🎨 Estilo
- Tema Material con colores por defecto.
- Navegación lateral básica.

---

## [0.1.0] — 2026-09-01

### 🎉 Primer commit

- Creación del repositorio.
- Archivo `README.md` con la descripción del proyecto.
- Primeras notas en `docs/`.

---

## 📅 Calendario de versiones

| Versión | Fecha | Hitos |
| :--- | :--- | :--- |
| **1.1.0** | 2026-11-27 | Refuerzo integral (83 archivos), CI QA estricta, agentes IA y `efectos.css` |
| **1.1.x** | *Próximamente* | Traducción al inglés (i18n) |
| **1.2.0** | *Próximamente* | Sistema de cuentas y sincronización de logros |
| **1.3.0** | *Próximamente* | Certificados verificables con QR |
| **2.0.0** | *Próximamente* | Rediseño completo del sitio |

!!! note "Sin fechas comprometidas"
    Las fechas de las versiones futuras son **orientativas**. El proyecto se mantiene en el tiempo libre del autor, así que las prioridades pueden cambiar. La única fecha que puedo garantizar es la de las versiones **ya publicadas**.

---

## 🔗 Enlaces útiles

- **Repositorio**: [GitHub](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-)
- **Commits**: [Historial completo](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/commits/master)
- **Releases**: [Releases en GitHub](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/releases)
- **Issues**: [Issues abiertos](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues)
- **Roadmap**: [Roadmap del proyecto](roadmap.md)

---

## 🤝 Cómo contribuir al Changelog

Si haces un cambio importante (nuevo capítulo, corrección de bug, mejora de diseño), añade una entrada al Changelog en la sección `[Unreleased]`. Sigue el formato:

```markdown
### 🆕 Añadido
- Descripción breve del cambio.
```

!!! tip "No hace falta que sea perfecto"
    Con la entrada en `[Unreleased]` y una frase clara basta. Si el cambio afecta a algo que otros pueden notar, di dónde se ve.
