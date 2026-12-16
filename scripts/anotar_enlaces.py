#!/usr/bin/env python3
"""Publica un diagnóstico legible del informe Markdown de Lychee en Actions.

El proceso de Lychee sigue determinando el estado del job. Esta herramienta
solo muestra el informe disponible; no valida enlaces ni convierte fallos en
éxitos. La salida se limita para no saturar las anotaciones de GitHub.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MAX_ANOTACIONES = 30
MAX_LONGITUD = 1200


def escapar_comando(texto: str) -> str:
    """Evita que el contenido del informe inyecte comandos de Actions."""
    return texto.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def lineas_diagnostico(informe: str) -> list[str]:
    """Extrae entradas de las secciones de errores o timeouts.

    Si cambia el formato de Lychee, devuelve las últimas líneas no vacías como
    contexto en lugar de silenciar el informe. Los resúmenes de Lychee pueden
    usar listas con o sin casillas de verificación.
    """
    seccion_error = False
    hallazgos: list[str] = []
    lineas = informe.splitlines()
    for linea in lineas:
        cabecera = re.match(r"^#{1,6}\s+(.+)", linea.strip())
        if cabecera:
            titulo = cabecera.group(1).strip().lower()
            seccion_error = bool(re.search(r"\b(error|errors|timeout|timeouts|failed|failures)\b", titulo))
            continue
        if seccion_error and re.search(r"https?://", linea, re.I):
            hallazgos.append(linea.strip())
    if hallazgos:
        return hallazgos[:MAX_ANOTACIONES]
    return [linea.strip() for linea in lineas if linea.strip()][-MAX_ANOTACIONES:]


def main() -> int:
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("lychee/out.md")
    if not ruta.is_file():
        print("::warning title=Informe Lychee::No se encontró el informe; revisa el log del paso anterior.")
        return 0
    informe = ruta.read_text(encoding="utf-8", errors="replace")
    lineas = lineas_diagnostico(informe)
    if not lineas:
        print("::warning title=Informe Lychee::El informe está vacío; revisa el log del paso anterior.")
        return 0
    for linea in lineas:
        print("::error title=Informe Lychee::" + escapar_comando(linea[:MAX_LONGITUD]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
