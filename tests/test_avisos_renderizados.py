"""Los avisos (`!!! note`) tienen que renderizarse, no leerse como texto.

Dentro de un bloque HTML crudo —un `<div>` que envuelve una rejilla, una
tarjeta, una tabla pintada a mano— Markdown **no procesa nada**. Un `!!!`
escrito ahí no se convierte en un aviso: el navegador lo enseña tal cual,
con sus tres signos de exclamación a la vista. Pasó exactamente eso con
«Proyectos de ejemplo» en `proyectos-lectores.md`.

Este test lo busca en el código fuente, no en el sitio construido: es más
barato y dice en qué fichero y en qué línea está.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOCS = RAIZ / "docs"

# Etiquetas que abren un bloque HTML crudo para Markdown. `<details>` y
# `<figure>` también, pero los avisos conviven con ellos sin problema porque
# casi siempre van marcados con `markdown="1"`. Aquí sólo interesa `div`.
APERTURA = re.compile(r"<div\b", re.I)
CIERRE = re.compile(r"</div\s*>", re.I)
AVISO = re.compile(r"^\s*!!!\s*\w+")


CODE_EN_LINEA = re.compile(r"`[^`\n]*`")


def sin_codeblocks(texto: str) -> list[str]:
    """Devuelve las líneas quitando el código, vallado o en línea.

    Dentro de un ``` se puede escribir `<div>` sin que pase nada, y sin esto el
    contador de profundidad se desmadra. Lo mismo con el código en línea: una
    línea que diga «usa `<div>`, `<span>` y `<p>`» nombra tres etiquetas sin
    abrir ninguna, y el detector se creía abierto un `<div>` desde ahí hasta el
    final del fichero.
    """
    lineas: list[str] = []
    dentro = False
    for linea in texto.splitlines():
        if linea.lstrip().startswith("```"):
            dentro = not dentro
            lineas.append("")
            continue
        lineas.append("" if dentro else CODE_EN_LINEA.sub("", linea))
    return lineas


def avisos_dentro_de_html(texto: str) -> list[tuple[int, str]]:
    hallazgos: list[tuple[int, str]] = []
    profundidad = 0
    for numero, linea in enumerate(sin_codeblocks(texto), 1):
        # El cierre puede venir en la misma línea que la apertura.
        profundidad += len(APERTURA.findall(linea)) - len(CIERRE.findall(linea))
        profundidad = max(profundidad, 0)
        if profundidad > 0 and AVISO.match(linea):
            hallazgos.append((numero, linea.strip()))
    return hallazgos


class LosAvisosSeRenderizan(unittest.TestCase):
    def test_ningun_aviso_dentro_de_un_div(self):
        malos = []
        for ruta in sorted(DOCS.rglob("*.md")):
            texto = ruta.read_text(encoding="utf-8")
            for numero, linea in avisos_dentro_de_html(texto):
                malos.append(f"{ruta.relative_to(RAIZ)}:{numero} → {linea[:60]}")
        self.assertEqual(
            malos,
            [],
            "Markdown no procesa dentro de HTML crudo: el aviso se leerá como "
            "'!!! note' en la página. Sácalo del <div>:\n  " + "\n  ".join(malos),
        )


class ElDetectorDetecta(unittest.TestCase):
    """Un test que nunca falla no protege de nada."""

    def test_caza_un_aviso_encerrado(self):
        ejemplo = (
            '<div class="rejilla">\n'
            '  <p>algo</p>\n'
            '  !!! note "Dentro"\n'
            "      texto\n"
            "</div>\n"
        )
        hallazgos = avisos_dentro_de_html(ejemplo)
        self.assertEqual(len(hallazgos), 1)
        self.assertIn("Dentro", hallazgos[0][1])

    def test_no_caza_uno_fuera(self):
        ejemplo = (
            '<div class="rejilla">\n  <p>algo</p>\n</div>\n\n'
            '!!! note "Fuera"\n'
            "    texto\n"
        )
        self.assertEqual(avisos_dentro_de_html(ejemplo), [])

    def test_ignora_los_codeblocks(self):
        ejemplo = (
            "```html\n"
            '<div class="x">\n'
            '!!! note "esto es un ejemplo de código"\n'
            "</div>\n"
            "```\n"
        )
        self.assertEqual(avisos_dentro_de_html(ejemplo), [])


if __name__ == "__main__":
    unittest.main()
