# 📘 Libro del Desarrollador Web — Urukais

**Aprende desarrollo web en español, desde HTML hasta arquitecturas modernas.** Gratis, sin registro y con código que puedes ejecutar.

[![Sitio](https://img.shields.io/badge/leer-libro.urukais.com-6a5acd?logo=github&logoColor=white)](https://libro.urukais.com)
[![CI · Build & Validación](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/actions/workflows/ci.yml/badge.svg)](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)

[🌐 Leer el libro](https://libro.urukais.com) · [🚀 Empezar por el capítulo 1](https://libro.urukais.com/capitulos/01-introduccion/) · [🤝 Contribuir](CONTRIBUTING.md) · [🐛 Reportar una errata](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new/choose)

---

## Qué es

Un manual de desarrollo web **en español y de acceso libre**: 38 capítulos en 7 niveles, 38 ejercicios resueltos, 7 proyectos guiados y 5 retos semanales. Cada capítulo tiene objetivos, ejemplos ejecutables y quiz; los ejercicios incluyen solución comentada, errores frecuentes y retos extra.

No es un curso con certificación oficial ni promete encontrar trabajo. Es material de estudio que puedes leer, copiar, modificar y usar en clase.

## Para quién es

| Si eres… | Te sirve para… |
| :--- | :--- |
| **Nunca has programado** | Empezar por el nivel 1 sin instalar nada: el primer capítulo se lee en el navegador. |
| **Estudiante o autodidacta** | Consolidar fundamentos con ejercicios corregidos y no solo vídeos. |
| **Desarrollador que quiere cambiar de palo** | Repasar TypeScript, testing, arquitectura y accesibilidad con ejemplos en español. |
| **Docente o creador de contenido** | Usar material abierto (MIT) en tus clases, con licencia clara. |

## Cómo empezar

1. Lee el [capítulo 01](https://libro.urukais.com/capitulos/01-introduccion/) — no necesitas instalar nada.
2. Sigue el nivel 1 completo (capítulos 01–06).
3. Al terminar cada capítulo, haz su [ejercicio](https://libro.urukais.com/ejercicios/).
4. Cuando acabes el nivel 2, construye el [portfolio guiado](https://libro.urukais.com/capitulos/10-proyecto-final/).

## Qué encontrarás

| Contenido | Cantidad |
| :--- | ---: |
| Capítulos | 38, en 7 niveles |
| Ejercicios con solución | 38 (uno por capítulo) |
| Proyectos guiados | 7 |
| Retos semanales | 5 |
| Diagramas Mermaid | 32 bloques |
| Publicación del libro | GitHub Pages · [libro.urukais.com](https://libro.urukais.com) |

| Nivel | Capítulos | Tema |
| :--- | :--- | :--- |
| 🟢 1 — Principiante | 01–06 | HTML, CSS, JavaScript, responsive, formularios |
| 🟡 2 — Intermedio | 07–10 | Git, APIs, despliegue, portfolio |
| 🟠 3 — Avanzado | 11–15 | CSS moderno, JS asíncrono, módulos, accesibilidad, TypeScript |
| 🔵 4 — Testing y arquitectura | 16–20 | Testing, rendimiento, arquitectura, fullstack, DevOps |
| 🟣 5 — Frontend moderno e IA | 21–28 | Web Components, PWA, WebSockets, animaciones, design systems, seguridad, WASM, IA |
| 🔴 6 — Fronteras web | 29–30 | WebXR, Web3 |
| ⚡ 7 — Sistemas y producción | 31–38 | E2E, Server Components, edge, Docker, GraphQL, micro-frontends, IA generativa, seguridad avanzada |

## Estructura del repositorio

```text
Libro-desarrollador-Web-Urukais-/
├── docs/                    # Libro y material de aprendizaje en Markdown
│   ├── capitulos/           # 38 capítulos
│   ├── ejercicios/          # 38 ejercicios con solución
│   ├── ejemplos/            # Código de ejemplo
│   ├── proyectos/           # 7 proyectos guiados
│   ├── retos/               # 5 retos prácticos
│   ├── apendices/           # Glosario, chuletas y recursos
│   ├── assets/              # Recursos gráficos y multimedia
│   ├── img/                 # Imágenes del libro
│   ├── javascripts/         # Scripts del libro
│   └── stylesheets/         # Estilos del libro
├── deploy/
│   ├── urukais.com/         # Fuente de la portada independiente
│   ├── sitio/sync.yml       # Workflow de sincronización de referencia
│   └── README.md            # Cómo publicar la portada
├── overrides/               # Personalización del tema Material
├── hooks/                   # Hooks de MkDocs (PWA, anclas, GLightbox)
├── scripts/
│   ├── agentes/                # Auditorías deterministas
│   ├── orquestador.py          # Ejecuta cinco auditorías en paralelo
│   └── verifica-navegador.mjs  # Comprueba interacciones del sitio
├── tests/                   # Pruebas de regresión del proyecto
├── .github/workflows/       # CI, auditoría y publicación
├── .claude/agents/          # Perfiles opcionales de asistencia con IA
├── mkdocs.yml               # Configuración del sitio
├── requirements.txt         # Rangos de dependencias Python fuente
├── requirements.lock        # Versiones y hashes usados en CI y deploy
└── package.json             # Herramientas de comprobación con Node.js
```

La portada de [`urukais.com`](https://urukais.com/) es independiente del libro: su fuente está en `deploy/urukais.com/index.html` y se publica desde otro repositorio de GitHub Pages. La guía y el workflow de sincronización de referencia están en [`deploy/README.md`](deploy/README.md).

## Contribuir

Hay tareas para 15 minutos y para un fin de semana. Empieza por [**Tu primera contribución en 15 minutos**](https://libro.urukais.com/contribuir-primera-vez/) o por las issues con etiqueta [`good first issue`](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/labels/good%20first%20issue).

Antes de abrir un PR, lee [CONTRIBUTING.md](CONTRIBUTING.md) y el [código de conducta](CODE_OF_CONDUCT.md). La CI valida la compilación estricta de MkDocs, las pruebas de regresión y las interacciones principales del sitio; consulta los comandos locales más abajo.

## Desarrollo local

Requisitos: **Python 3.12** para coincidir con la CI. Para las comprobaciones de interacción del navegador, instala también **Node.js 22.22 o posterior**.

```bash
git clone https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-.git
cd Libro-desarrollador-Web-Urukais-
python -m venv .venv
source .venv/bin/activate      # En Windows: .venv\Scripts\activate
python -m pip install --require-hashes -r requirements.lock
mkdocs serve                   # http://127.0.0.1:8000
```

Antes de enviar cambios, puedes ejecutar las mismas comprobaciones principales que la CI:

```bash
python scripts/corregir-escapado.py --check
mkdocs build --strict
npm ci --no-audit --no-fund
python -m unittest discover -s tests -v
npm run verifica
```

`mkdocs build --strict` genera `site/`, que necesitan algunas pruebas de regresión. `npm run verifica` comprueba en Node.js las interacciones que no se detectan leyendo solo el HTML. `requirements.txt` declara los rangos fuente; CI y deploy instalan `requirements.lock` con hashes. Si cambian las dependencias Python, instala la herramienta con `python -m pip install pip-tools`, regenera el lock con `pip-compile --generate-hashes --output-file=requirements.lock requirements.txt` y revisa el diff antes de fusionar.

## Auditoría automática, IA y revisión humana

El repositorio separa las comprobaciones deterministas de la asistencia con IA:

- `scripts/orquestador.py` ejecuta cinco auditorías en paralelo (`qa`, `seo`, `seguridad`, `practica` y `analista`). No necesita claves ni servicios externos; `qa` es el único rol que puede bloquear un PR. Para ejecutarlas localmente: `python scripts/orquestador.py`.
- `.claude/agents/` contiene perfiles opcionales de asistencia con IA para redactar o revisar propuestas. Sus resultados no se publican por sí solos.
- La decisión editorial y la fusión siempre requieren revisión humana. La CI valida el build, las pruebas y las interacciones del sitio.

Las reglas, los límites de cada rol y qué decisiones requieren revisión están en [CLAUDE.md](CLAUDE.md) y en la página [Gobernanza del contenido](https://libro.urukais.com/gobernanza/).

## Licencia

[MIT](LICENSE). Puedes copiar, modificar y usar el material citando la fuente.
