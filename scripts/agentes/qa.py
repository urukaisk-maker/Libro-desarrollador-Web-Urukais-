"""Agente QA (`qa`): el que puede bloquear un PR.

Solo usa código propio del repositorio; no requiere clave de API ni servicios
externos. Dos modos:

  - `--rapido`  (por defecto): contratos de contenido + código. Segundos.
  - `--completo`: además compila con `mkdocs build --strict` y lanza los tests.

El agente QA no arregla nada: audita y devuelve un código de salida distinto de
cero solo si hay hallazgos BLOQUEANTES.
"""

from __future__ import annotations

import re
import subprocess
import sys
import time
from pathlib import Path

from .contratos import (
    REGLAS_CAPITULO,
    bloques_de_codigo,
    ficheros_sin_nav,
    revisar_ejercicio,
)
from .modelo import DOCS, RAIZ, Gravedad, Hallazgo, Informe, lineas_de, relativa

# Rutas que rompen el sitio si se publican (documentadas en AGENTS.md)
RUTAS_PROHIBIDAS = re.compile(r"\]\(/docs/|\b(?:href|src)\s*=\s*[\"']/docs/")
# Enlaces Markdown a ficheros .md que no existen
ENLACE_MD = re.compile(r"\]\(([^)\s#]+\.md)(#[^)\s]*)?\)")


def _comprobar_ficheros_md_enlazados() -> list[Hallazgo]:
    """Un `.md` enlazado que no existe rompe el build, pero se avisa antes."""
    fallos: list[Hallazgo] = []
    for md in sorted(DOCS.rglob("*.md")):
        texto = md.read_text(encoding="utf-8", errors="ignore")
        # Ignora lo que esté dentro de bloques de código
        lineas_validas: list[tuple[int, str]] = []
        dentro = False
        for numero, linea in enumerate(lineas_de(md), start=1):
            if re.match(r"^\s*(```+|~~~+)", linea):
                dentro = not dentro
                continue
            if not dentro:
                lineas_validas.append((numero, linea))
        for numero, linea in lineas_validas:
            if RUTAS_PROHIBIDAS.search(linea):
                fallos.append(
                    Hallazgo(Gravedad.ERROR, relativa(md), numero, "enlace absoluto `/docs/...`: usa ruta relativa", "enlaces/relativos")
                )
            for destino, _ancla in ENLACE_MD.findall(linea):
                if destino.startswith(("http://", "https://", "mailto:")):
                    continue
                objetivo = (md.parent / destino).resolve()
                if not objetivo.is_file():
                    fallos.append(
                        Hallazgo(Gravedad.ERROR, relativa(md), numero, f"enlacea a un fichero que no existe: {destino}", "enlaces/rotos")
                    )
    return fallos


def _bloques_sin_lenguaje_fuera_de_capitulos() -> list[Hallazgo]:
    """Capítulos: lo cubren los contratos. Aquí, el resto de docs/."""
    fallos: list[Hallazgo] = []
    for md in sorted(DOCS.rglob("*.md")):
        if "capitulos" in md.parts:
            continue
        for linea, lenguaje in bloques_de_codigo(md):
            if not lenguaje:
                fallos.append(
                    Hallazgo(Gravedad.ERROR, relativa(md), linea, "bloque de código sin lenguaje declarado", "codigo/lenguaje")
                )
    return fallos


CODIGO_EN_LINEA = re.compile(r"`[^`\n]*`")


def _html_sin_alt() -> list[Hallazgo]:
    """Las imágenes `<img>` REALES del Markdown deben llevar alt.

    Cuidado con los falsos positivos: media docena de líneas hablan de `<img>`
    en prosa o dentro de un ejemplo. Solo cuentan las etiquetas con `src=` que
    no estén ni en un bloque de código ni entre comillas invertidas.
    """
    fallos: list[Hallazgo] = []
    for md in sorted(DOCS.rglob("*.md")):
        dentro = False
        for numero, linea in enumerate(lineas_de(md), start=1):
            if re.match(r"^\s*(```+|~~~+)", linea):
                dentro = not dentro
                continue
            if dentro:
                continue
            limpia = CODIGO_EN_LINEA.sub("", linea)
            for etiqueta in re.findall(r"<img\b[^>]*>", limpia):
                if "src=" in etiqueta and "alt=" not in etiqueta:
                    fallos.append(Hallazgo(Gravedad.ERROR, relativa(md), numero, "`<img>` sin `alt`", "accesibilidad/alt"))
    return fallos


def _typos_de_archivo() -> list[Hallazgo]:
    """Erratas que se cuelan en nombres de fichero enlazados."""
    fallos: list[Hallazgo] = []
    for md in sorted(DOCS.rglob("*.md")):
        for numero, linea in enumerate(lineas_de(md), start=1):
            if re.search(r"\.mdd\b|\.m\b(?=[)\]])", linea):
                fallos.append(Hallazgo(Gravedad.ERROR, relativa(md), numero, "extensión de fichero sospechosa", "enlaces/typo"))
    return fallos



# --- Coherencia de la estructura de los capítulos -----------------------

QUIZ_WIDGET = "## 🧠 Pon a prueba tus conocimientos"
QUIZ_REPASO = "## 🧠 Quiz de repaso"
SECCION_QUIZ = re.compile(r"^## .*(?:Quiz|Pon a prueba|Repaso)[^\n]*$", re.M)


def _quizzes_coherentes() -> list[Hallazgo]:
    """Los 38 capítulos ordenan y titulan sus quizzes igual.

    Pasó de verdad: 15 capítulos tenían el desplegable antes del widget y
    otros después, con tres títulos distintos para lo mismo, y en el 17 el
    widget iba pegado al párrafo anterior sin encabezado. Ningún test lo veía.
    """
    fallos: list[Hallazgo] = []
    for md in sorted((DOCS / "capitulos").glob("*.md")):
        texto = md.read_text(encoding="utf-8", errors="ignore")
        titulos = [m.group(0) for m in SECCION_QUIZ.finditer(texto)]
        esperado = [QUIZ_WIDGET, QUIZ_REPASO]
        if titulos == [QUIZ_WIDGET]:
            continue  # solo widget: válido
        if titulos != esperado:
            fallos.append(
                Hallazgo(
                    Gravedad.ERROR,
                    relativa(md),
                    0,
                    "quizzes desordenados o mal titulados: " + " → ".join(titulos or ["ninguno"]),
                    "capitulo/quizzes",
                )
            )
        # El widget tiene que ir antes del resumen.
        if QUIZ_WIDGET in texto:
            pos_q = texto.index(QUIZ_WIDGET)
            pos_r = texto.find("## 🧾 Resumen")
            if pos_r != -1 and pos_q > pos_r:
                fallos.append(
                    Hallazgo(Gravedad.ERROR, relativa(md), 0, "el quiz va después del resumen", "capitulo/quizzes")
                )
    return fallos



def _historial_para_fechas() -> list[Hallazgo]:
    """El plugin de fechas necesita historial completo.

    `actions/checkout` hace por defecto un clon superficial. Con un solo
    commit, todas las páginas saldrían con la fecha del build y la fecha no
    significaría nada. Se comprueba aquí una vez, no en cada capítulo.
    """
    import subprocess

    try:
        proceso = subprocess.run(
            ["git", "rev-list", "--count", "HEAD"],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    commits = proceso.stdout.strip()
    if not commits.isdigit() or int(commits) >= 50:
        return []
    return [
        Hallazgo(
            Gravedad.AVISO,
            "repositorio",
            0,
            f"clon superficial ({commits} commits): las fechas de revisión saldrían todas iguales. "
            "Usa `actions/checkout` con `fetch-depth: 0`",
            "fechas/historial",
        )
    ]


def _ejecutar(comando: list[str]) -> tuple[int, str]:
    proceso = subprocess.run(comando, cwd=RAIZ, capture_output=True, text=True)
    return proceso.returncode, (proceso.stdout + proceso.stderr)


def ejecutar(completo: bool = False) -> Informe:
    inicio = time.time()
    hallazgos: list[Hallazgo] = []

    # 1. Contrato de los 38 capítulos
    for capitulo in sorted((DOCS / "capitulos").glob("*.md")):
        for regla in REGLAS_CAPITULO:
            hallazgos.extend(regla.evaluar(capitulo))

    # 2. Contrato de los 30 ejercicios
    for ejercicio in sorted((DOCS / "ejercicios").glob("*.md")):
        hallazgos.extend(revisar_ejercicio(ejercicio))

    # 3. Reglas transversales
    hallazgos.extend(_comprobar_ficheros_md_enlazados())
    hallazgos.extend(_bloques_sin_lenguaje_fuera_de_capitulos())
    hallazgos.extend(_html_sin_alt())
    hallazgos.extend(_typos_de_archivo())
    hallazgos.extend(_quizzes_coherentes())
    hallazgos.extend(_historial_para_fechas())
    hallazgos.extend(ficheros_sin_nav(RAIZ / "mkdocs.yml"))

    resumen = f"{len(hallazgos)} hallazgos ({sum(1 for h in hallazgos if h.gravedad is Gravedad.ERROR)} bloqueantes)."

    if completo:
        for nombre, comando in (
            ("mkdocs build --strict", [sys.executable, "-m", "mkdocs", "build", "--strict"]),
            ("unittest", [sys.executable, "-m", "unittest", "discover", "-s", "tests"]),
        ):
            codigo, salida = _ejecutar(comando)
            if codigo != 0:
                cola = "\n".join(salida.strip().splitlines()[-12:])
                hallazgos.append(
                    Hallazgo(Gravedad.ERROR, nombre, 0, f"falla:\n{cola}", "build/falla")
                )
        resumen += " Incluye build estricto y tests."

    return Informe("qa", hallazgos, resumen, int((time.time() - inicio) * 1000))


if __name__ == "__main__":
    informe = ejecutar(completo="--completo" in sys.argv)
    print(informe.texto())
    raise SystemExit(0 if informe.ok else 1)
