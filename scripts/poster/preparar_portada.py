"""Prepara una copia de la portada actual para usos de maquetación.

La nueva portada ocupa todo el lienzo y no tiene un marco blanco que quitar;
conservarla completa evita recortar su título y su ilustración. El generador
principal del póster ya usa directamente docs/assets/portada.png.
"""
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parents[2]
PORTADA = RAIZ / "docs" / "assets" / "portada.png"
SALIDA = Path("/tmp/portada_recortada.png")


def preparar() -> Path:
    with Image.open(PORTADA) as imagen:
        imagen.convert("RGBA").save(SALIDA)
    print("portada preparada:", SALIDA)
    return SALIDA


if __name__ == "__main__":
    preparar()
