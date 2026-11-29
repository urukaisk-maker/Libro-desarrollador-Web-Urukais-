"""Tipos compartidos por todos los agentes.

Un `Hallazgo` es una frase accionable con fichero y línea. Un `Informe` es el
resultado de un agente. La regla del proyecto: un agente NUNCA falla el build
por una norma que el libro aún no cumple; eso se reporta como aviso y se anota
en el roadmap.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

# Directorio raíz del repositorio (scripts/agentes/modelo.py -> repo)
RAIZ = Path(__file__).resolve().parents[2]
DOCS = RAIZ / "docs"
SITE = RAIZ / "site"


class Gravedad(str, Enum):
    """Orden de prioridad. `ERROR` bloquea la fusión, `AVISO` no."""

    ERROR = "error"
    AVISO = "aviso"
    INFO = "info"

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Hallazgo:
    """Un problema concreto, con su ubicación para poder ir a arreglarlo."""

    gravedad: Gravedad
    fichero: str
    linea: int
    mensaje: str
    regla: str = ""

    def __str__(self) -> str:
        ubicacion = f"{self.fichero}:{self.linea}" if self.linea else self.fichero
        marca = self.regla or self.gravedad.value
        return f"  [{marca}] {ubicacion} — {self.mensaje}"


@dataclass
class Informe:
    """Salida de un agente."""

    agente: str
    hallazgos: list[Hallazgo] = field(default_factory=list)
    resumen: str = ""
    duracion_ms: int = 0

    @property
    def errores(self) -> list[Hallazgo]:
        return [h for h in self.hallazgos if h.gravedad is Gravedad.ERROR]

    @property
    def avisos(self) -> list[Hallazgo]:
        return [h for h in self.hallazgos if h.gravedad is Gravedad.AVISO]

    @property
    def informacion(self) -> list[Hallazgo]:
        return [h for h in self.hallazgos if h.gravedad is Gravedad.INFO]

    @property
    def ok(self) -> bool:
        return not self.errores

    def texto(self) -> str:
        estado = "OK" if self.ok else f"BLOQUEADO ({len(self.errores)} errores)"
        lineas = [
            f"### {self.agente}: {estado}",
            self.resumen,
            *[str(h) for h in self.errores],
            *[str(h) for h in self.avisos],
        ]
        return "\n".join(ln for ln in lineas if ln)


def lineas_de(ruta: Path) -> list[str]:
    """Lee un fichero de texto tolerando codificaciones raras."""
    return ruta.read_text(encoding="utf-8", errors="ignore").splitlines()


def relativa(ruta: Path) -> str:
    """Ruta relativa al repositorio, para mensajes legibles."""
    try:
        return str(ruta.resolve().relative_to(RAIZ))
    except ValueError:
        return str(ruta)
