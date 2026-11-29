"""Etiqueta los bloques de código que no declaran lenguaje.

Un bloque sin lenguaje se renderiza como texto plano sin resaltado; además el
proyecto exige declararlo siempre. Los diagramas ASCII van como `text`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from agentes.contratos import bloques_de_codigo  # noqa: E402
from agentes.modelo import DOCS  # noqa: E402

ESPECIALES = {
    ("capitulos/08-apis.md", 26): "http",
    ("capitulos/38-seguridad-avanzada.md", 85): "xml",
}

cambiados = 0
for fichero in sorted(DOCS.rglob("*.md")):
    pendientes = [linea for linea, lenguaje in bloques_de_codigo(fichero) if not lenguaje]
    if not pendientes:
        continue
    lineas = fichero.read_text(encoding="utf-8").splitlines(keepends=True)
    for numero in pendientes:
        clave = (str(fichero.relative_to(DOCS)), numero)
        lenguaje = ESPECIALES.get(clave, "text")
        original = lineas[numero - 1]
        cuerpo = original.rstrip("\n")
        salto = original[len(cuerpo):]
        lineas[numero - 1] = cuerpo.rstrip() + lenguaje + salto
        cambiados += 1
    fichero.write_text("".join(lineas), encoding="utf-8")

print("bloques etiquetados:", cambiados)
