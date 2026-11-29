"""Agente `analista`: estructura, equilibrio y prioridades.

No edita nada. Responde a una pregunta: *si solo pudieras hacer cinco cosas
esta semana, ¿cuáles?* Ordena por impacto/esfuerzo usando datos medibles del
repositorio (longitud, enlaces entrantes, ejercicios, diagramas).
"""

from __future__ import annotations

import posixpath
import re
import time

from .contratos import bloques_de_codigo, secciones
from .modelo import DOCS, RAIZ, Gravedad, Hallazgo, Informe, relativa

MINIMO_PALABRAS = 400  # por debajo, un capítulo se lee en 2 minutos
MAXIMO_PALABRAS = 6000  # por encima, conviene partir o mover a apéndice


def _palabras(texto: str) -> int:
    """Palabras de prosa, sin contar bloques de código ni HTML."""
    texto = re.sub(r"```.*?```", " ", texto, flags=re.S)
    texto = re.sub(r"<[^>]+>", " ", texto)
    return len(texto.split())


def ejecutar(completo: bool = False) -> Informe:
    inicio = time.time()
    hallazgos: list[Hallazgo] = []
    capitulos = sorted((DOCS / "capitulos").glob("*.md"))

    extensiones = {}
    for ruta in capitulos:
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        n = _palabras(texto)
        extensiones[ruta.name] = n
        if n < MINIMO_PALABRAS:
            hallazgos.append(Hallazgo(Gravedad.AVISO, relativa(ruta), 0, f"muy corto ({n} palabras)", "estructura/corto"))
        elif n > MAXIMO_PALABRAS:
            hallazgos.append(Hallazgo(Gravedad.AVISO, relativa(ruta), 0, f"muy largo ({n} palabras)", "estructura/largo"))

    # Capítulos sin diagrama: los visuales retienen mejor
    sin_diagrama = [r for r in capitulos if "mermaid" not in r.read_text(encoding="utf-8", errors="ignore")]
    if sin_diagrama:
        hallazgos.append(
            Hallazgo(
                Gravedad.INFO,
                f"docs/capitulos ({len(sin_diagrama)} ficheros)",
                0,
                "sin diagrama Mermaid: " + ", ".join(r.stem for r in sin_diagrama[:8]) + ("…" if len(sin_diagrama) > 8 else ""),
                "estructura/diagramas",
            )
        )

    # Documentos huérfanos: ningún .md del repo les enlaza
    enlazados = set()
    for md in DOCS.rglob("*.md"):
        texto = md.read_text(encoding="utf-8", errors="ignore")

        # Enlaces Markdown y HTML a ficheros .md: se resuelven en el sistema de ficheros.
        destinos = re.findall(r"\]\(([^)\s#]+\.md)", texto)
        destinos += re.findall(r"href=\"([^\"#]+\.md)\"", texto)
        for destino in destinos:
            if destino.startswith(("http", "mailto")):
                continue
            try:
                enlazados.add((md.parent / destino).resolve().relative_to(DOCS.resolve()).as_posix())
            except ValueError:
                pass

        # Enlaces HTML a directorios ("reto-5/", "../proyectos/"): MkDocs sirve
        # cada página en su URL, así que hay que resolverlos en espacio de URL,
        # no de fichero. Sin esto, páginas bien enlazadas salían como huérfanas.
        url = md.relative_to(DOCS).as_posix()
        url = url[: -len("index.md")] if url.endswith("index.md") else url[: -len(".md")] + "/"
        for destino in re.findall(r"href=\"([^\"#:?]+)/\"", texto):
            if destino.startswith(("http", "mailto")):
                continue
            objetivo = posixpath.normpath(posixpath.join(url, destino)).strip("/")
            for candidato in (f"{objetivo}.md", f"{objetivo}/index.md"):
                if (DOCS / candidato).is_file():
                    enlazados.add(candidato)

    for md in sorted(DOCS.rglob("*.md")):
        clave = md.relative_to(DOCS).as_posix()
        if clave != "index.md" and clave not in enlazados:
            hallazgos.append(Hallazgo(Gravedad.AVISO, relativa(md), 0, "página huérfana: ninguna otra la enlaza", "estructura/huerfana"))

    medio = sorted(extensiones.values())[len(extensiones) // 2]
    resumen = (
        f"{len(capitulos)} capítulos, mediana {medio} palabras "
        f"(min {min(extensiones.values())}, max {max(extensiones.values())}). "
        f"{len(sin_diagrama)} sin diagrama."
    )
    return Informe("analista", hallazgos, resumen, int((time.time() - inicio) * 1000))
