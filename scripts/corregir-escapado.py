#!/usr/bin/env python3
"""
scripts/corregir-escapado.py
============================

Repara el doble escapado que se coló en varios .md de docs/ (probablemente al
pasar los ficheros por una JSON/JS string):

  \\"        ->  "
  \\`        ->  `
  \\x27      ->  '
  &lt; &gt;   ->  < >   (solo dentro de bloques de código)

Reglas:
  * Dentro de bloques de código (```...```) se reparan TODAS las secuencias.
  * Fuera de los bloques se reparan solo \\" \\` y \\x27, NUNCA las entidades
    HTML (podrían ser legítimas en tablas o texto).
  * Es idempotente: si no queda nada que reparar no toca el fichero.

Uso:
    python3 scripts/corregir-escapado.py            # aplica los cambios
    python3 scripts/corregir-escapado.py --check    # solo informa (CI)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
FENCE = re.compile(r"^\s*`{3,}")

ENTITIES_PROSE = {"&quot;": '"'}


def _repair_text(text: str) -> str:
    """Repara un fragmento fuera de bloque de código."""
    text = text.replace('\\"', '"')
    text = text.replace("\\`", "`")
    text = text.replace("\\x27", "'")
    return text


def _repair_code(text: str) -> str:
    """Repara un fragmento dentro de bloque de código (incluye entidades)."""
    text = _repair_text(text)
    text = text.replace("&lt;", "<").replace("&gt;", ">")
    for entity, char in ENTITIES_PROSE.items():
        text = text.replace(entity, char)
    return text


def repair(content: str) -> str:
    lines = content.split("\n")
    out: list[str] = []
    in_code = False
    buffer: list[str] = []

    for line in lines:
        if FENCE.match(line.replace("\\`", "`")):
            if in_code:
                out.extend(_repair_code("\n".join(buffer)).split("\n"))
                buffer.clear()
            in_code = not in_code
            out.append(_repair_text(line))
            continue

        if in_code:
            buffer.append(line)
        else:
            out.append(_repair_text(line))

    if buffer:  # bloque sin cerrar: no lo tocamos a medias
        out.extend(buffer)

    return "\n".join(out)


def main(argv: list[str]) -> int:
    check = "--check" in argv
    touched = 0
    for md in sorted(DOCS.rglob("*.md")):
        original = md.read_text(encoding="utf-8")
        fixed = repair(original)
        if fixed == original:
            continue
        touched += 1
        if check:
            print(f"[corregir-escapado] pendiente: {md.relative_to(DOCS.parent)}")
        else:
            md.write_text(fixed, encoding="utf-8")
            print(f"[corregir-escapado] reparado: {md.relative_to(DOCS.parent)}")

    if check and touched:
        print(f"\n{touched} ficheros con escapado pendiente. Ejecuta:")
        print("    python3 scripts/corregir-escapado.py")
        return 1

    print(f"\n{touched} ficheros procesados.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
