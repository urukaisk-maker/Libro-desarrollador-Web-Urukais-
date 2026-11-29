# 📘 El Libro del Desarrollador Web — resumen del proyecto

**URL:** https://libro.urukais.com · **Repo:** `urukaisk-maker/Libro-desarrollador-Web-Urukais-` · **Licencia:** MIT · **Coste:** 0 €

Un libro técnico de desarrollo web **en español**, publicado como sitio estático, gratuito y con contenido práctico en cada página. No es un temario: cada capítulo termina con un ejercicio resuelto, un cuestionario y una idea que te llevas.

---

## 1. Qué es y para quién

| | |
| :--- | :--- |
| **Contenido** | 125 páginas · 26.902 líneas de Markdown |
| **Recorrido** | 38 capítulos en 7 niveles, de «qué es HTML» a Docker, GraphQL y seguridad avanzada |
| **Práctica** | 38 ejercicios resueltos (uno por capítulo) + 5 retos + 7 proyectos guiados |
| **Referencia** | Glosario, chuletas rápidas, recursos por nivel, 32 diagramas Mermaid |
| **Idioma** | Español de España, tuteo |

**Tres públicos**, con una ruta pensada para cada uno:

- Quien empieza de cero → **ruta de 30 días** (con un día 14 de pausa a propósito).
- Quien viene de otro stack → **ruta «cambio a frontend»**, en fases con prerrequisitos.
- Quien quiere construir algo → **ruta por proyecto**.

Cada ruta dice cuánto se tarda, qué hay que traer sabido y **qué tienes que ser capaz de hacer al terminar**. Y lo que no cubre, lo dice: la ruta full-stack avisa de que aquí no hay SQL.

---

## 2. Los 38 capítulos, en 7 niveles

| Nivel | Capítulos | Qué cubre |
| :--- | :--- | :--- |
| 🟢 **1 — Principiante** | 01–06 | Cómo funciona la web, HTML, CSS, JavaScript, responsive, formularios |
| 🟡 **2 — Intermedio** | 07–10 | Git, APIs con `fetch`, despliegue, primer proyecto real |
| 🟠 **3 — Avanzado** | 11–15 | CSS moderno, asincronía y event loop, módulos y bundlers, accesibilidad, TypeScript |
| 🔵 **4 — Testing y arquitectura** | 16–20 | Testing, rendimiento y Core Web Vitals, arquitectura, full-stack con Node, DevOps |
| 🟣 **5 — Frontend moderno e IA** | 21–28 | Web Components, PWA, WebSockets, animaciones, design systems, seguridad, WebAssembly, IA en el navegador |
| 🔴 **6 — Fronteras** | 29–30 | WebXR (VR/AR en el navegador), Web3 |
| ⚡ **7 — Sistemas y producción** | 31–38 | E2E con Playwright, Server Components, edge, Docker, GraphQL, micro-frontends, IA generativa, seguridad avanzada |

**Cada capítulo tiene la misma estructura**, sin excepciones:

```text
Qué vas a aprender → contenido + diagrama → ejercicio práctico
→ quiz interactivo → quiz de repaso → recursos → resumen
→ comparte → siguiente capítulo
```

---

## 3. Qué puedes hacer en el sitio (funciones)

### Aprender
- **38 quizzes interactivos**: eliges respuesta y te corrige al momento (`quiz.js`).
- **38 quizzes de repaso** desplegables con **85 preguntas** de solución oculta.
- **Playground**: editor que ejecuta HTML, CSS y JS en un iframe aislado (`playground.js`).
- **32 diagramas Mermaid** de arquitectura y flujo, renderizados en el navegador.
- **Buscador rápido tipo VS Code** con `Ctrl+K` (`command-palette.js`).
- **Barra de progreso de lectura** y navegación instantánea entre páginas.

### Progreso
- **Sistema de logros** en `localStorage`: anillo de progreso, insignias y página «Mis logros».
- **Certificado** de finalización (generado en el cliente).
- **Hall of Fame** de lectores.

### Extras
- **PWA instalable**: manifest, service worker y modo offline.
- **Versión imprimible**: todo el libro en una página, con anclas reparadas por un hook propio.
- **Buscador de música**: previews de 30 s con tres fuentes públicas (iTunes → Deezer → Openverse), sin claves ni proxy.
- **Presentación** del libro en diapositivas, y **diario** del proyecto con las decisiones reales.
- **Tema claro/oscuro**, tipografía Inter + JetBrains Mono, imágenes con lightbox.

---

## 4. Cómo está construido

```text
Markdown (docs/)  ──►  MkDocs + Material  ──►  site/  ──►  GitHub Pages
                            │
                            ├── 3 hooks propios (servicio, lightbox, anclas del PDF)
                            ├── 6 plugins (search, glightbox, minify, social,
                            │              print-site, fechas desde git)
                            └── 16 scripts JS y 5.700 líneas de CSS propio
```

- **Sin backend.** Todo estático: cero servidores, cero base de datos, cero coste de infraestructura.
- **Búsqueda** en el navegador, generada en el build.
- **Fechas de revisión** sacadas de `git`, no escritas a mano.
- **SEO**: `description` por página, Open Graph, Twitter Cards, canonical, hreflang y **JSON-LD** (`WebSite`, `Person`, `Book`, `BreadcrumbList`).

---

## 5. Control de calidad: cuatro puertas antes de fusionar

| Puerta | Qué comprueba |
| :--- | :--- |
| `mkdocs build --strict` | Enlaces, anclas, navegación. 0 avisos. |
| `unittest` (29 pruebas) | Enlaces internos, anclas, JSON-LD, fences cerrados, QR, agentes |
| **Orquestador** (5 agentes) | `qa`, `seo`, `seguridad`, `practica`, `analista` — solo `qa` bloquea |
| CI en cada PR | Las tres anteriores + auditoría de contenido publicada como comentario |

### Los cinco agentes
- **qa** — contratos de capítulo: descripción, objetivos, práctica, lenguaje en cada bloque, resumen, navegación, quizzes ordenados.
- **practica** — cobertura de ejercicios: **38/38**.
- **seo** — metadatos y datos estructurados.
- **seguridad** — dominios de terceros y claves expuestas.
- **analista** — equilibrio, páginas huérfanas, capítulos sin diagrama.

**La regla que lo sostiene:** la IA puede **frenar** un cambio, no aprobarlo. Solo `qa` bloquea un PR, y solo con reglas que el libro ya cumple.

---

## 6. Estado actual

| Métrica | Valor |
| :--- | :--- |
| Hallazgos del orquestador | **3** (eran 100 al empezar la revisión) |
| Bloqueantes | **0** |
| Capítulos con ejercicio | 38/38 |
| Capítulos con resumen | 38/38 |
| Diagramas válidos (`mermaid.parse`) | 32/32 |
| Páginas huérfanas | 0 |
| Tests | 29/29 |
| Build estricto | 0 avisos |

El único hallazgo abierto es informativo: 14 capítulos sin diagrama (CSS, formularios, accesibilidad — donde un diagrama no aporta) y los dominios de terceros del buscador de música.

---

## 7. Cómo contribuir

1. **Tu primera contribución en 15 minutos** — página guiada, con plantilla.
2. **Cuatro plantillas de issue**: errata, ejercicio, capítulo, bug de UI.
3. **Gobernanza del contenido**: qué decide una persona y qué comprueba un agente.
4. **Código de conducta** y licencia MIT: puedes copiar, modificar y compartir.

---

## 8. Lo que este proyecto demuestra

Más allá del contenido, el repo es un caso práctico de **cómo mantener documentación grande sin que se pudra**:

- Un **sistema de auditoría propio** que encuentra lo que el build no ve (código generador pegado, fences abiertos, quizzes desordenados, páginas huérfanas).
- **Reglas como datos**, no como código escondido: si cambia el formato de un capítulo, se cambia en un sitio.
- **Cada arreglo con su prueba**, y cada prueba validada **al revés**: reintroducir el bug y ver que falla. Un test que no falla con el bug es decoración.
- **Verificación en producción**, no solo en local: cada cambio se comprueba en el sitio publicado después del despliegue.

---

*Última actualización: 29 de noviembre de 2026 · despliegue `a9f5b68`*
