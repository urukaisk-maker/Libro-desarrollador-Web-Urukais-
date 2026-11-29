#!/usr/bin/env python3
"""Orquestador de los cinco agentes del Libro del Desarrollador Web.

Uso:

    .venv/bin/python scripts/orquestador.py               # los cinco agentes
    .venv/bin/python scripts/orquestador.py qa seguridad  # solo esos
    .venv/bin/python scripts/orquestador.py --json        # salida para CI
    .venv/bin/python scripts/orquestador.py qa --completo # incluye build + tests

Código de salida: 1 si algún agente BLOQUEA (tiene hallazgos de gravedad
`error`), 0 si todo son avisos o información.

Diseño deliberado:

  - Los agentes corren en paralelo (ThreadPoolExecutor) pero no comparten
    estado: cada uno recibe el repo en modo lectura y devuelve un `Informe`.
  - Solo `qa` puede bloquear; el resto informa. Si un agente nuevo empieza a
    bloquear por normas que el libro aún no cumple, el PR se vuelve imposible.
  - Todo se puede reproducir en local sin claves de API ni conexión.

Ver `docs/gobernanza.md` para el contrato de cada rol y quién revisa qué.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from agentes import analista, practica, qa, seguridad, seo
from agentes.modelo import Gravedad, Informe

AGENTES = {
    "qa": qa.ejecutar,
    "seo": seo.ejecutar,
    "seguridad": seguridad.ejecutar,
    "practica": practica.ejecutar,
    "analista": analista.ejecutar,
}

# Quién puede bloquear una fusión. El resto solo informa.
BLOQUEANTES = {"qa"}


def ejecutar_agente(nombre: str, completo: bool) -> Informe:
    try:
        return AGENTES[nombre](completo=completo)
    except Exception as error:  # un agente roto no debe tumbar el resto
        return Informe(nombre, [], f"El agente falló: {error!r}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Orquestador de agentes del libro")
    parser.add_argument(
        "agentes",
        nargs="*",
        default=None,
        metavar="AGENTE",
        help=f"subconjunto de: {', '.join(AGENTES)} (por defecto, todos)",
    )
    parser.add_argument("--json", action="store_true", help="salida JSON (para CI)")
    parser.add_argument("--completo", action="store_true", help="incluye build estricto y tests en qa")
    args = parser.parse_args(argv)

    # `choices` no vale aquí: argparse también valida el valor por defecto
    # (`nargs="*"` produce `[]`) y rechazaría la ejecución sin argumentos.
    desconocidos = [a for a in (args.agentes or []) if a not in AGENTES]
    if desconocidos:
        parser.error(f"agente desconocido: {', '.join(desconocidos)}. Disponibles: {', '.join(AGENTES)}")

    seleccion = args.agentes or list(AGENTES)  # None o [] => los cinco
    inicio = time.time()

    with ThreadPoolExecutor(max_workers=len(seleccion)) as pool:
        informes = list(pool.map(lambda n: ejecutar_agente(n, args.completo), seleccion))

    bloqueados = [i.agente for i in informes if i.agente in BLOQUEANTES and not i.ok]

    if args.json:
        print(
            json.dumps(
                {
                    "ok": not bloqueados,
                    "bloqueados": bloqueados,
                    "duracion_ms": int((time.time() - inicio) * 1000),
                    "informes": [
                        {
                            "agente": i.agente,
                            "ok": i.ok,
                            "resumen": i.resumen,
                            "errores": [
                                {"fichero": h.fichero, "linea": h.linea, "mensaje": h.mensaje, "regla": h.regla}
                                for h in i.errores
                            ],
                            "avisos": [
                                {"fichero": h.fichero, "linea": h.linea, "mensaje": h.mensaje, "regla": h.regla}
                                for h in i.avisos
                            ],
                            "informacion": [
                                {"fichero": h.fichero, "linea": h.linea, "mensaje": h.mensaje, "regla": h.regla}
                                for h in i.informacion
                            ],
                        }
                        for i in informes
                    ],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"# Orquestador — {len(seleccion)} agentes en paralelo\n")
        for informe in informes:
            print(informe.texto())
            print()
        total = sum(len(i.hallazgos) for i in informes)
        print(f"--- {total} hallazgos en {time.time() - inicio:.1f}s ---")
        if bloqueados:
            print(f"BLOQUEADO por: {', '.join(bloqueados)}")
        else:
            print("Ningún agente bloquea la fusión.")

    return 1 if bloqueados else 0


if __name__ == "__main__":
    sys.exit(main())
