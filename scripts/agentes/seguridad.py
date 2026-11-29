"""Agente `seguridad`: lo que se publica tal cual en un sitio estático.

En un sitio estático no hay servidor que valga: la superficie de ataque es el
HTML/JS que se sirve y los secretos que se cuelan en el repositorio. Este agente
busca los fallos que de verdad puede tener este proyecto.
"""

from __future__ import annotations

import re
import time

from .modelo import DOCS, RAIZ, Gravedad, Hallazgo, Informe, lineas_de, relativa

# Claves con pinta de ser reales: las de los ejemplos del libro son falsas
# (sk-..., "tu-api-key") y están dentro de bloques de código, que se ignoran.
PATRONES_SECRETO = (
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}"), "posible clave de API de OpenAI", "seguridad/secreto"),
    (re.compile(r"\bghp_[A-Za-z0-9]{30,}"), "posible token de GitHub", "seguridad/secreto"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "posible clave de AWS", "seguridad/secreto"),
    (re.compile(r"-{5}BEGIN [A-Z ]*PRIVATE KEY-{5}"), "clave privada en el repo", "seguridad/secreto"),
)

DESTINO_EXTERNO = re.compile(r"<a\b[^>]*href=\"https?://[^\"]+\"[^>]*>", re.I)
ENLACE_EXTERNO_MD = re.compile(r"\]\((https?://[^)\s]+)\)")


def _lineas_sin_codigo(md):
    dentro = False
    for numero, linea in enumerate(lineas_de(md), start=1):
        if re.match(r"^\s*(```+|~~~+)", linea):
            dentro = not dentro
            continue
        if not dentro:
            yield numero, linea


def _secretos() -> list[Hallazgo]:
    fallos: list[Hallazgo] = []
    ficheros = list(DOCS.rglob("*.md")) + [RAIZ / "mkdocs.yml", RAIZ / "requirements.txt"]
    for fichero in ficheros:
        if not fichero.is_file():
            continue
        for numero, linea in enumerate(lineas_de(fichero), start=1):
            for patron, motivo, regla in PATRONES_SECRETO:
                if patron.search(linea):
                    fallos.append(Hallazgo(Gravedad.ERROR, relativa(fichero), numero, motivo, regla))
    return fallos


def _externos_sin_noopener() -> list[Hallazgo]:
    """`target="_blank"` sin `rel="noopener"` permite tabnabbing."""
    fallos: list[Hallazgo] = []
    for md in sorted(DOCS.rglob("*.md")):
        for numero, linea in _lineas_sin_codigo(md):
            for etiqueta in DESTINO_EXTERNO.findall(linea):
                if 'target="_blank"' in etiqueta and "noopener" not in etiqueta:
                    fallos.append(
                        Hallazgo(Gravedad.AVISO, relativa(md), numero, "`target=\"_blank\"` sin `rel=\"noopener\"`", "seguridad/tabnabbing")
                    )
    return fallos


def _externos_en_markdown() -> list[Hallazgo]:
    """Los enlaces Markdown externos heredan `rel` del tema; se avisa igual."""
    fallos: list[Hallazgo] = []
    for md in sorted(DOCS.rglob("*.md")):
        for numero, linea in _lineas_sin_codigo(md):
            if 'target="_blank"' in linea:
                continue  # ya lo cubre el HTML
            for url in ENLACE_EXTERNO_MD.findall(linea):
                if not url.startswith("https://"):
                    fallos.append(Hallazgo(Gravedad.AVISO, relativa(md), numero, f"enlace externo sin HTTPS: {url}", "seguridad/https"))
    return fallos


def _terceros() -> list[Hallazgo]:
    """Scripts de terceros cargados en el sitio: cada uno es un riesgo y un coste."""
    js = DOCS / "javascripts"
    encontrados = []
    if js.is_dir():
        for fichero in js.glob("*.js"):
            texto = fichero.read_text(encoding="utf-8", errors="ignore")
            for url in re.findall(r"https?://([\w.-]+)/", texto):
                if "urukais" not in url:
                    encontrados.append((relativa(fichero), url))
    lista = sorted({dominio for _, dominio in encontrados})
    if not lista:
        return []
    return [Hallazgo(Gravedad.INFO, "docs/javascripts", 0, "dominios de terceros: " + ", ".join(lista), "seguridad/terceros")]


def ejecutar(completo: bool = False) -> Informe:
    inicio = time.time()
    hallazgos = [*_secretos(), *_externos_sin_noopener(), *_externos_en_markdown(), *_terceros()]
    errores = sum(1 for h in hallazgos if h.gravedad is Gravedad.ERROR)
    resumen = f"{len(hallazgos)} observaciones ({errores} bloqueantes)."
    return Informe("seguridad", hallazgos, resumen, int((time.time() - inicio) * 1000))
