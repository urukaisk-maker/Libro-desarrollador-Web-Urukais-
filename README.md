# 📘 Libro del Desarrollador Web — Urukais

**Aprende desarrollo web en español, desde HTML hasta arquitecturas modernas.** Gratis, sin registro y con código que puedes ejecutar.

[![Sitio](https://img.shields.io/badge/leer-libro.urukais.com-6a5acd?logo=github&logoColor=white)](https://libro.urukais.com)
[![CI · Build & Validación](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/actions/workflows/ci.yml/badge.svg)](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)

[🌐 Leer el libro](https://libro.urukais.com) · [🚀 Empezar por el capítulo 1](https://libro.urukais.com/capitulos/01-introduccion/) · [🤝 Contribuir](CONTRIBUTING.md) · [🐛 Reportar una errata](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new/choose)

---

## Qué es

Un manual de desarrollo web **en español y de acceso libre**: 38 capítulos en 7 niveles, 30 ejercicios resueltos, 7 proyectos guiados y 5 retos semanales. Cada capítulo tiene objetivos, ejemplos ejecutables y quiz; los ejercicios incluyen solución comentada, errores frecuentes y retos extra.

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
| Ejercicios resueltos | 30 |
| Proyectos guiados | 7 |
| Retos semanales | 5 |
| Vídeos y clips | 11 |
| Diagramas Mermaid | 33 bloques |
| Coste de mantenimiento | 0 €/mes |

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
├── docs/                    # Contenido en Markdown
│   ├── capitulos/           # 38 capítulos
│   ├── ejercicios/          # 30 ejercicios resueltos
│   ├── proyectos/ retos/    # Proyectos guiados y retos
│   ├── apendices/           # Glosario, chuletas, recursos
│   └── javascripts/ stylesheets/ assets/
├── overrides/               # Personalización del tema Material
├── hooks/                   # Hooks de MkDocs (PWA, anclas, GLightbox)
├── scripts/
│   ├── orquestador.py       # Lanza los 5 agentes en paralelo
│   └── agentes/             # qa, seo, seguridad, practica, analista
├── tests/                   # Tests del sitio generado
├── .claude/agents/          # Prompts de los roles de IA
├── mkdocs.yml               # Configuración del sitio
└── requirements.txt
```

## Contribuir

Hay tareas para 15 minutos y para un fin de semana. Empieza por [**Tu primera contribución en 15 minutos**](https://libro.urukais.com/contribuir-primera-vez/) o por las issues con etiqueta [`good first issue`](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/labels/good%20first%20issue).

Antes de abrir un PR, lee [CONTRIBUTING.md](CONTRIBUTING.md) y el [código de conducta](CODE_OF_CONDUCT.md). Ninguna contribución se fusiona sin pasar `mkdocs build --strict` y los tests.

## Desarrollo local

```bash
git clone https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-.git
cd Libro-desarrollador-Web-Urukais-
python -m venv .venv
source .venv/bin/activate      # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
mkdocs serve                   # http://127.0.0.1:8000
```

Antes de enviar cambios, reproduce lo que hace la CI:

```bash
mkdocs build --strict
python -m unittest discover -s tests
python scripts/orquestador.py qa
```

## Agentes de IA y revisión humana

El proyecto usa cinco roles de IA para auditar contenido (`analista`, `actualizador`, `practica`, `qa`, `ui`) y un orquestador que ejecuta las comprobaciones automáticas. **La IA no decide qué se publica.** Ningún cambio generado se fusiona sin revisión humana y sin pasar las mismas pruebas que un cambio escrito a mano.

Las reglas, los límites de cada rol y qué decisiones requieren revisión están en [CLAUDE.md](CLAUDE.md) y en la página [Gobernanza del contenido](https://libro.urukais.com/gobernanza/).

## Licencia

[MIT](LICENSE). Puedes copiar, modificar y usar el material citando la fuente.
