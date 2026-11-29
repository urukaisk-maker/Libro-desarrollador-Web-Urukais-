"""Añade el bloque «Siguiente paso» a los capítulos que no lo tienen.

Nueve capítulos terminaban en los botones de compartir, sin salida hacia el
siguiente: el lector tenía que volver al menú. Este script inserta el mismo
bloque que ya usan los otros 29, justo después de la caja de compartir.

Idempotente: si el capítulo ya tiene el bloque, no lo duplica.
"""

from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs" / "capitulos"

# Capítulos que no tienen sucesor lineal → vuelven al índice de nivel.
SIN_SIGUIENTE = {
    "10-proyecto-final": ("Ir al Capítulo 11 — CSS moderno", "11-css-moderno.md"),
    "30-web3": ("Ir al Capítulo 31 — Testing E2E", "31-testing-e2e.md"),
    "33-edge-computing": ("Ir al Capítulo 34 — Docker", "34-docker.md"),
}

BLOQUE = """
---

## ➡️ Siguiente paso

[Ir al Capítulo {numero} — {titulo}]({fichero}){{ .md-button .md-button--primary }}
[Volver al índice](../index.md){{ .md-button }}
"""

# Número, título y fichero de cada capítulo (fuente: nav de mkdocs.yml)
CAPITULOS = [
    ("01", "Introducción al desarrollo web", "01-introduccion"),
    ("02", "HTML básico", "02-html-basico"),
    ("03", "CSS básico", "03-css-basico"),
    ("04", "JavaScript esencial", "04-javascript"),
    ("05", "Diseño responsive", "05-responsive"),
    ("06", "Formularios HTML", "06-formularios"),
    ("07", "Git y control de versiones", "07-git"),
    ("08", "Consumo de APIs con fetch", "08-apis"),
    ("09", "Despliegue y hosting", "09-despliegue"),
    ("10", "Proyecto final: portfolio", "10-proyecto-final"),
    ("11", "CSS moderno", "11-css-moderno"),
    ("12", "JavaScript asíncrono", "12-javascript-asincrono"),
    ("13", "Módulos y bundlers", "13-modulos-bundlers"),
    ("14", "Accesibilidad web", "14-accesibilidad"),
    ("15", "TypeScript desde cero", "15-typescript"),
    ("16", "Testing", "16-testing"),
    ("17", "Rendimiento", "17-rendimiento"),
    ("18", "Arquitectura", "18-arquitectura"),
    ("19", "Fullstack con Node", "19-fullstack-node"),
    ("20", "DevOps", "20-devops"),
    ("21", "Web Components", "21-web-components"),
    ("22", "PWA", "22-pwa"),
    ("23", "WebSockets", "23-websockets"),
    ("24", "Animaciones", "24-animaciones"),
    ("25", "Design Systems", "25-design-systems"),
    ("26", "Seguridad", "26-seguridad"),
    ("27", "WebAssembly", "27-webassembly"),
    ("28", "IA en Frontend", "28-ia-frontend"),
    ("29", "WebXR", "29-webxr"),
    ("30", "Web3", "30-web3"),
    ("31", "Testing E2E", "31-testing-e2e"),
    ("32", "Server Components", "32-server-components"),
    ("33", "Edge Computing", "33-edge-computing"),
    ("34", "Docker", "34-docker"),
    ("35", "GraphQL", "35-graphql"),
    ("36", "Micro-frontends", "36-micro-frontends"),
    ("37", "IA Generativa", "37-ia-generativa"),
    ("38", "Seguridad avanzada", "38-seguridad-avanzada"),
]


def bloque_para(indice: int) -> str:
    actual = CAPITULOS[indice]
    if indice + 1 < len(CAPITULOS):
        siguiente = CAPITULOS[indice + 1]
        return BLOQUE.format(numero=siguiente[0], titulo=siguiente[1], fichero=siguiente[2] + ".md")
    return (
        "\n---\n\n## ➡️ Siguiente paso\n\n"
        "[Ver los ejercicios](../ejercicios/index.md){ .md-button .md-button--primary }\n"
        "[Volver al índice](../index.md){ .md-button }\n"
    )


cambiados = 0
for indice, (_, _, fichero) in enumerate(CAPITULOS):
    ruta = DOCS / f"{fichero}.md"
    texto = ruta.read_text(encoding="utf-8")
    if "Siguiente paso" in texto:
        continue
    # Insertar al final, tras los botones de compartir
    ruta.write_text(texto.rstrip("\n") + "\n" + bloque_para(indice), encoding="utf-8")
    cambiados += 1

print("capítulos con navegación añadida:", cambiados)
