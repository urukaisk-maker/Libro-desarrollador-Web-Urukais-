"""Agente `seo`: metadatos, datos estructurados y enlazado interno.

Decisión del proyecto (noviembre 2026): **no se cambian las URLs**. Reescribir
`/capitulos/02-html-basico/` a `/capitulos/html-basico/` rompería enlaces
externos y el posicionamiento ya ganado sin mejorar el contenido. Se mejora lo
que no rompe nada: títulos, descripciones, `og:*`, datos estructurados y
enlaces internos.
"""

from __future__ import annotations

import re
import time

from .modelo import DOCS, Gravedad, Hallazgo, Informe, lineas_de, relativa

LONGITUD_DESCRIPTION = (50, 160)  # lo que muestran Google y las redes
SITIO = "https://libro.urukais.com"


def _frontmatter(ruta) -> dict[str, str]:
    datos: dict[str, str] = {}
    dentro = False
    for linea in lineas_de(ruta):
        if linea.strip() == "---":
            if dentro:
                break
            dentro = True
            continue
        if dentro and ":" in linea:
            clave, _, valor = linea.partition(":")
            datos[clave.strip()] = valor.strip().strip('"').strip("'")
    return datos


def _titulos_duplicados() -> list[Hallazgo]:
    vistos: dict[str, str] = {}
    fallos: list[Hallazgo] = []
    for md in sorted(DOCS.rglob("*.md")):
        fm = _frontmatter(md)
        titulo = fm.get("title", "")
        if not titulo:
            continue
        if titulo in vistos:
            fallos.append(
                Hallazgo(Gravedad.AVISO, relativa(md), 1, f"`title` repetido con {vistos[titulo]}: «{titulo}»", "seo/titulo")
            )
        else:
            vistos[titulo] = relativa(md)
    return fallos


def _descripciones() -> list[Hallazgo]:
    fallos: list[Hallazgo] = []
    for md in sorted((DOCS / "capitulos").glob("*.md")):
        descripcion = _frontmatter(md).get("description", "")
        if not descripcion:
            fallos.append(Hallazgo(Gravedad.ERROR, relativa(md), 1, "sin `description`", "seo/description"))
            continue
        largo = len(descripcion)
        minimo, maximo = LONGITUD_DESCRIPTION
        if largo < minimo:
            fallos.append(Hallazgo(Gravedad.AVISO, relativa(md), 1, f"`description` corta ({largo} caracteres)", "seo/description"))
        elif largo > maximo:
            fallos.append(Hallazgo(Gravedad.AVISO, relativa(md), 1, f"`description` larga ({largo}; se corta en Google)", "seo/description"))
    return fallos


def _enlaces_internos_por_capitulo() -> list[Hallazgo]:
    """Un capítulo sin enlaces salientes es una isla para los buscadores."""
    fallos: list[Hallazgo] = []
    for md in sorted((DOCS / "capitulos").glob("*.md")):
        texto = md.read_text(encoding="utf-8", errors="ignore")
        salientes = re.findall(r"\]\((?!https?:)([^)\s#]+)", texto)
        if len(salientes) < 2:
            cuantos = "1 enlace interno" if len(salientes) == 1 else f"{len(salientes)} enlaces internos"
            fallos.append(Hallazgo(Gravedad.AVISO, relativa(md), 0, f"solo {cuantos}", "seo/enlazado"))
    return fallos


def _datos_estructurados() -> list[Hallazgo]:
    """El sitio publica JSON-LD (`Course` + `LearningResource`) desde el hook."""
    plantilla = DOCS / "overrides" / "main.html"
    candidatos = [plantilla, DOCS.parent / "overrides" / "main.html"]
    if any(c.is_file() and "application/ld+json" in c.read_text(encoding="utf-8", errors="ignore") for c in candidatos):
        return []
    return [Hallazgo(Gravedad.AVISO, "overrides/main.html", 0, "no hay datos estructurados JSON-LD", "seo/jsonld")]


def ejecutar(completo: bool = False) -> Informe:
    inicio = time.time()
    hallazgos = [*_descripciones(), *_titulos_duplicados(), *_enlaces_internos_por_capitulo(), *_datos_estructurados()]
    errores = sum(1 for h in hallazgos if h.gravedad is Gravedad.ERROR)
    resumen = f"{len(hallazgos)} observaciones ({errores} bloqueantes). URLs intactas por decisión del proyecto."
    return Informe("seo", hallazgos, resumen, int((time.time() - inicio) * 1000))
