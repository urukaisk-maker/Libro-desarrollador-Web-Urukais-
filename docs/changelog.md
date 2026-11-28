# 📝 Changelog

!!! quote "Historial de cambios"
    Todas las modificaciones importantes del **Libro del Desarrollador Web** se documentan aquí. El formato sigue [Keep a Changelog](https://keepachangelog.com/es/1.0.0/) y el proyecto se adhiere a [Semantic Versioning](https://semver.org/lang/es/).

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

### 🔒 Seguridad
- **CSP con hashes** generada en cada build (`hooks/csp_headers.py`) y cabeceras
  de endurecimiento (`HSTS`, `nosniff`, `Referrer-Policy`, `Permissions-Policy`,
  `frame-ancestors`). Publicadas en `site/_headers` para Netlify/Cloudflare Pages.
- **Consentimiento real de cookies**: Google Analytics y Giscus ya no se cargan
  hasta que el visitante los acepta. Se elimina el banner casero que no tenía
  lógica asociada.
- **XSS corregido en el buscador de música**: los datos de iTunes se pintan con
  DOM API (`textContent`), no con `innerHTML`, y las carátulas se validan contra
  dominios de Apple.
- **`innerHTML` dinámico eliminado** también en el menú de proyecto y en el
  command palette.
- **Playground aislado**: el iframe usa `sandbox="allow-scripts allow-modals
  allow-forms allow-popups"` (sin `allow-same-origin`); los errores se muestran
  dentro del propio iframe sin tocar el DOM del libro.
- **Service Worker endurecido**: solo cachea respuestas del mismo origen e `ok`,
  ignora `Range`/no-GET, HTML con Network First y actualizaciones con aviso
  accesible en lugar de `confirm()`.
- **`rel="noopener noreferrer"`** en todos los enlaces externos del Markdown y
  endurecimiento automático vía `external-links.js`.
- **`scripts/security-audit.py`**: auditoría estática integrada en CI y en el
  despliegue (0 errores y 0 avisos).
- Nueva página **[Seguridad](seguridad.md)** con el modelo de amenaza, las
  mitigaciones aplicadas y cómo reportar un fallo.
- Eliminado **FullCalendar** de la agenda: se cargaba un CDN de terceros sin SRI
  y sin inicialización alguna.
- Eliminado el plugin `meta` duplicado en `mkdocs.yml` y la dependencia
  `mkdocs-static-i18n`, que no se usaba.

### ☁️ Cloudflare
- **Listo para Cloudflare Pages**: `wrangler.toml` en la raíz y guía paso a paso
  en **[Desplegar en Cloudflare](despliegue-cloudflare.md)**. Al servir el sitio
  desde Pages, las cabeceras de `_headers` (CSP incluida) **sí se aplican**.
- `robots.txt` distinto en las builds de preview (`*.pages.dev`): `Disallow: /`
  para no competir con el dominio real en Google.
- El hook de la CSP avisa si la política se acerca al límite de 2.000 caracteres
  por línea de Cloudflare Pages.

### 🐛 Corregido
- **El conmutador de modo oscuro/claro no funcionaba**: `theme-toggle.js`
  llamaba a `preventDefault()` y volvía a disparar el `change` del radio,
  dejando el tema bloqueado. Ahora solo añade la animación circular y, si la
  API de transiciones falla, el tema cambia igualmente.
- **36 ficheros con los bloques de código escapados** (con la secuencia de
  escape delante de cada backtick): se mostraban como texto plano en vez de
  bloques resaltados.
- **Bloques de código sin cerrar** en `introduccion.md`, `roadmap.md`,
  `recursos-por-nivel.md`, `changelog.md`, `contribuir.md`, `diario.md`,
  `07-git.md` y `17-rendimiento.md`: convertían media página en código.
- **El capítulo 17 cortaba un ejemplo CSS a mitad de línea** (`font-ox:`); ahora
  tiene un ejemplo completo y real de `size-adjust`.
- **`quiz.js` no se cargaba en ninguna página**: los quizzes no eran
  interactivos. Además se reescriben con botones accesibles (`role="radio"`,
  navegación con flechas, `aria-live` para el resultado).
- Rutas absolutas (`/javascripts/…`) en `musica.md` y `logros.md` que fallaban
  al servir el sitio en una subcarpeta.
- Copias divergentes del Service Worker (`docs/sw.js`,
  `docs/javascripts/service-worker.js`); ahora hay una sola fuente.

### 🔧 Worker del proxy (v2)
- **Reescrito `urukais-ai-proxy`**: rutas `/ia`, `/itunes-search`, `/audio-proxy`
  y `/salud`; ruta raíz `POST /` conservada por compatibilidad.
- Lista blanca de hosts de audio (antes `startsWith`, que se podía esquivar),
  **reenvío de `Range`** (el seek del reproductor no funcionaba), límite de
  peticiones por IP, tope de tamaño de cuerpo y de prompt, y errores sin
  detalles internos.
- El prompt del profesor lo construye el servidor: el cliente solo envía el
  código. Respuesta de `/ia` acotada con `max_tokens` y `temperature` saneados.
- La búsqueda de iTunes pasa por el Worker (caché de 1 h y respuesta reducida):
  el navegador ya no llama directamente a Apple.
- El botón **✨ Explícame** muestra la explicación en un panel accesible en vez
  de un `alert()`, con mensajes de error en español y botón de reintento.
- **20 tests** del Worker con `node:test`, integrados en el CI.

### ⚡ Rendimiento
- Eliminadas **8 capturas PNG huérfanas** (~4,5 MB): solo se usan las versiones
  WebP.
- Imágenes de proyecto limitadas a 420 px con `content-visibility: auto`.
- Menos peticiones: FullCalendar fuera, un solo Service Worker, un solo
  `share.js`.
- Fuentes con `preload` + carga no bloqueante y `preconnect`.

### 🎨 Interfaz y accesibilidad
- Aviso «se abre en una pestaña nueva» para lectores de pantalla.
- Foco visible en el conmutador de tema y en las opciones de los quizzes.
- Respeto de `prefers-reduced-motion` en la animación del tema y en el toast del
  Service Worker.
- Metadatos `og:site_name`, `og:locale`, `color-scheme` y `apple-touch-icon`.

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
