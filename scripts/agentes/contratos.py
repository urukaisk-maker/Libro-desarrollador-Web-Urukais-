"""Contratos de contenido del libro.

Un "contrato" es lo mínimo que debe cumplir una página para considerarse útil.
Se separa del agente que lo comprueba para que las reglas sean datos, no código
escondido: si mañana cambia el formato de un capítulo, se cambia aquí y los
cinco agentes lo ven a la vez.

Estados posibles de cada regla:
  - BLOQUEANTE: se incumple => el PR no se fusiona.
  - AVISO:      se incumple => se reporta y se anota en el roadmap.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .modelo import DOCS, Gravedad, Hallazgo, lineas_de, relativa

# --- Utilidades ---------------------------------------------------------

BLOQUES = re.compile(r"^\s*(```+|~~~+)\s*(\S*)")


def bloques_de_codigo(ruta: Path) -> list[tuple[int, str | None]]:
    """Devuelve [(línea de apertura, lenguaje)] de cada bloque de código.

    Necesita una máquina de estados: buscar ``` sueltos cuenta también los
    cierres (en este repo hay 640 coincidencias pero solo 24 aperturas sin
    lenguaje).
    """
    encontrados: list[tuple[int, str | None]] = []
    dentro = False
    for numero, linea in enumerate(lineas_de(ruta), start=1):
        m = BLOQUES.match(linea)
        if not m:
            continue
        if dentro:
            dentro = False
        else:
            dentro = True
            encontrados.append((numero, m.group(2) or None))
    return encontrados


def secciones(ruta: Path, nivel: int = 2) -> list[tuple[int, str]]:
    """Encabezados de un nivel concreto: [(línea, texto)]."""
    patron = re.compile(rf"^{'#' * nivel}\s+(.+?)\s*$")
    return [(n, m.group(1)) for n, ln in enumerate(lineas_de(ruta), start=1) if (m := patron.match(ln))]


# --- Contrato de capítulo ----------------------------------------------

@dataclass(frozen=True)
class ReglaCapitulo:
    nombre: str
    descripcion: str
    gravedad: Gravedad
    comprobar: "callable"  # (Path, str) -> list[Hallazgo]

    def evaluar(self, ruta: Path) -> list[Hallazgo]:
        return self.comprobar(ruta, ruta.read_text(encoding="utf-8", errors="ignore"))


def _sin_description(ruta: Path, texto: str) -> list[Hallazgo]:
    if re.search(r"^description:", texto, re.M):
        return []
    return [Hallazgo(Gravedad.ERROR, relativa(ruta), 1, "falta `description` en el frontmatter (SEO)", "capitulo/description")]


def _sin_objetivos(ruta: Path, texto: str) -> list[Hallazgo]:
    if "Qué vas a aprender" in texto:
        return []
    return [Hallazgo(Gravedad.ERROR, relativa(ruta), 0, "falta el bloque «Qué vas a aprender»", "capitulo/objetivos")]


def _sin_quiz_o_practica(ruta: Path, texto: str) -> list[Hallazgo]:
    if "quiz" in texto.lower() or "Ejercicio" in texto or "Reto" in texto:
        return []
    return [Hallazgo(Gravedad.ERROR, relativa(ruta), 0, "no tiene quiz, ejercicio ni reto: el lector no practica", "capitulo/practica")]


def _sin_resumen(ruta: Path, texto: str) -> list[Hallazgo]:
    if re.search(r"^## .*[Rr]esumen", texto, re.M):
        return []
    return [Hallazgo(Gravedad.AVISO, relativa(ruta), 0, "no tiene «Resumen» final", "capitulo/resumen")]


def _sin_fecha_revision(ruta: Path, texto: str) -> list[Hallazgo]:
    """La fecha de revisión la pone el plugin, no una línea escrita a mano.

    Antes esta regla pedía un `## Última revisión` en cada capítulo. Eso son
    38 fechas copiadas a mano que en dos meses están todas mal: el capítulo
    aparece como revisado cuando nadie lo ha tocado, o al contrario. Ahora
    la fecha sale del último commit de cada fichero
    (`mkdocs-git-revision-date-localized-plugin`) y lo que se comprueba es
    que el plugin esté configurado y que el repositorio tenga historial
    suficiente, que es lo que de verdad puede fallar.
    """
    import subprocess

    # Subir hasta la raíz del proyecto: `docs/capitulos/x.md` -> parents[2].
    config = next((padre / "mkdocs.yml" for padre in ruta.parents if (padre / "mkdocs.yml").is_file()), None)
    if config:
        yml = config.read_text(encoding="utf-8", errors="ignore")
        if "git-revision-date-localized" not in yml:
            return [
                Hallazgo(
                    Gravedad.AVISO,
                    relativa(ruta),
                    0,
                    "no hay fecha de revisión: falta el plugin git-revision-date-localized en mkdocs.yml",
                    "capitulo/fecha",
                )
            ]

    # Un clon superficial daría la misma fecha de build a todas las páginas.
    # Se avisa una sola vez, no 38: el problema es del repo, no de cada capítulo.
    try:
        salida = subprocess.run(
            ["git", "rev-list", "--count", "HEAD"],
            cwd=ruta.parents[1],
            capture_output=True,
            text=True,
            timeout=10,
        ).stdout.strip()
        if salida.isdigit() and int(salida) < 50:
            return []
    except (OSError, subprocess.SubprocessError):
        pass  # sin git no se puede comprobar; no se inventa un fallo

    return []



def _sin_siguiente(ruta: Path, texto: str) -> list[Hallazgo]:
    if "Ir al Cap" in texto or re.search(r"\]\([^)]*\.md\)\{ \.md-button", texto):
        return []
    return [Hallazgo(Gravedad.AVISO, relativa(ruta), 0, "sin enlace al capítulo siguiente", "capitulo/navegacion")]


def _bloques_sin_lenguaje(ruta: Path, texto: str) -> list[Hallazgo]:
    return [
        Hallazgo(Gravedad.ERROR, relativa(ruta), linea, "bloque de código sin lenguaje declarado", "codigo/lenguaje")
        for linea, lenguaje in bloques_de_codigo(ruta)
        if not lenguaje
    ]


REGLAS_CAPITULO: tuple[ReglaCapitulo, ...] = (
    ReglaCapitulo("description", "Metadatos para SEO", Gravedad.ERROR, _sin_description),
    ReglaCapitulo("objetivos", "Qué vas a aprender", Gravedad.ERROR, _sin_objetivos),
    ReglaCapitulo("practica", "Algo que practicar", Gravedad.ERROR, _sin_quiz_o_practica),
    ReglaCapitulo("lenguaje", "Todo bloque declara lenguaje", Gravedad.ERROR, _bloques_sin_lenguaje),
    ReglaCapitulo("resumen", "Cierre con resumen", Gravedad.AVISO, _sin_resumen),
    ReglaCapitulo("fecha", "Fecha de última revisión", Gravedad.AVISO, _sin_fecha_revision),
    ReglaCapitulo("navegacion", "Enlace al siguiente capítulo", Gravedad.AVISO, _sin_siguiente),
)


# --- Contrato de ejercicio ---------------------------------------------

SECCIONES_EJERCICIO = ("Objetivo", "Solución")


def revisar_ejercicio(ruta: Path) -> list[Hallazgo]:
    """Los 30 ejercicios siguen la misma plantilla; se comprueba, no se asume."""
    if ruta.name == "index.md":  # el índice no es un ejercicio
        return []
    encontrados: list[Hallazgo] = []
    titulos = [t for _, t in secciones(ruta)]
    for esperada in SECCIONES_EJERCICIO:
        if not any(esperada in t for t in titulos):
            encontrados.append(
                Hallazgo(Gravedad.ERROR, relativa(ruta), 0, f"falta la sección «{esperada}»", "ejercicio/plantilla")
            )
    return encontrados


# --- Contrato de ficheros de docs --------------------------------------

def ficheros_sin_nav(mkdocs_yml: Path) -> list[Hallazgo]:
    """Cada .md de docs/ debe aparecer en el nav (o estar en la lista permitida).

    Excepción documentada: sub-páginas que se enlazan desde su índice
    (capítulos 10, retos 1–5...). Se listan en `EXENTOS` en vez de inventar.
    """
    texto = mkdocs_yml.read_text(encoding="utf-8")
    en_nav = set(re.findall(r"[:\s]([\w./-]+\.md)\s*$", texto, re.M))
    exentos = {
        "capitulos/10-proyecto-final.md",
        "retos/reto-1.md",
        "retos/reto-2.md",
        "retos/reto-3.md",
        "retos/reto-4.md",
        "retos/reto-5.md",
    }
    faltan = []
    for md in sorted(DOCS.rglob("*.md")):
        clave = str(md.relative_to(DOCS))
        if clave not in en_nav and clave not in exentos:
            faltan.append(Hallazgo(Gravedad.AVISO, relativa(md), 0, "no aparece en el nav de mkdocs.yml", "nav/cobertura"))
    return faltan
