"""Agente `practica`: ejercicios, quizzes y cobertura de práctica.

El diagnóstico del proyecto (noviembre 2026) encontró que solo **13 de 38**
capítulos tienen ejercicio asociado. Este agente convierte ese dato en un plan
concreto: qué ejercicios faltan, con qué plantilla y en qué orden.

No escribe contenido: genera el encargo. Redactar un ejercicio requiere criterio
humano (o una sesión con IA) y revisión; el agente dice QUÉ falta, no lo inventa.
"""

from __future__ import annotations

import re
import time

from .contratos import SECCIONES_EJERCICIO, secciones
from .modelo import DOCS, Gravedad, Hallazgo, Informe, relativa

PLANTILLA = (
    "Objetivo",
    "Solución",
    "Conceptos clave",
    "Retos extra",
    "Errores frecuentes",
)


def _numeros_con_ejercicio() -> set[str]:
    """Números de capítulo que tienen ejercicio (ignora el índice y las subpáginas)."""
    return {
        p.stem.split("-")[0]
        for p in (DOCS / "ejercicios").glob("*.md")
        if p.stem.split("-")[0].isdigit()
    }


def _capitulos() -> dict[str, object]:
    return {p.stem.split("-")[0]: p for p in sorted((DOCS / "capitulos").glob("*.md"))}


def ejecutar(completo: bool = False) -> Informe:
    """`completo=True` añade un informe por ejercicio (plantilla, longitud...)."""
    inicio = time.time()
    hallazgos: list[Hallazgo] = []

    con_ejercicio = _numeros_con_ejercicio()
    capitulos = _capitulos()
    sin = [n for n in capitulos if n not in con_ejercicio]

    for numero in sin:
        ruta = capitulos[numero]
        hallazgos.append(
            Hallazgo(
                Gravedad.AVISO,
                relativa(ruta),  # type: ignore[arg-type]
                0,
                f"sin ejercicio asociado (crear `docs/ejercicios/{numero}-...md`)",
                "practica/cobertura",
            )
        )

    # ¿Algún ejercicio huérfano (sin capítulo)?
    for numero in sorted(con_ejercicio - set(capitulos)):
        hallazgos.append(
            Hallazgo(Gravedad.AVISO, f"docs/ejercicios/{numero}-*.md", 0, "ejercicio sin capítulo correspondiente", "practica/huerfano")
        )

    if completo:
        for ruta in sorted((DOCS / "ejercicios").glob("*.md")):
            if ruta.name == "index.md":
                continue
            titulos = [t for _, t in secciones(ruta)]
            faltan = [s for s in SECCIONES_EJERCICIO if not any(s in t for t in titulos)]
            if faltan:
                hallazgos.append(
                    Hallazgo(Gravedad.AVISO, relativa(ruta), 0, f"plantilla incompleta: falta {', '.join(faltan)}", "practica/plantilla")
                )
            texto = ruta.read_text(encoding="utf-8", errors="ignore")
            if not re.search(r"```", texto):
                hallazgos.append(Hallazgo(Gravedad.AVISO, relativa(ruta), 0, "no incluye ningún bloque de código", "practica/codigo"))

    resumen = (
        f"{len(con_ejercicio & set(capitulos))}/{len(capitulos)} capítulos con ejercicio; "
        f"faltan {len(sin)}. Plantilla: {' → '.join(PLANTILLA)}."
    )
    return Informe("practica", hallazgos, resumen, int((time.time() - inicio) * 1000))
