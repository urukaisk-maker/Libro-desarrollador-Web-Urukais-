#!/usr/bin/env python3
"""Genera iconos PWA desde la misma geometría que assets/favicon.svg.

Solo necesita Pillow. El símbolo permanece dentro de la zona segura maskable.
Uso: .venv/bin/python scripts/generar-iconos-pwa.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parents[1] / "docs" / "assets"


def _icono(size: int) -> Image.Image:
    escala = size * 4 / 64
    def p(x, y):
        return (round(x * escala), round(y * escala))
    imagen = Image.new("RGB", (size * 4, size * 4), "#11102c")
    d = ImageDraw.Draw(imagen)
    # Libro abierto y lomo luminoso; dimensiones compartidas con favicon.svg.
    d.polygon([p(32,46),p(25,42),p(16,41),p(16,18),p(24,18),p(32,23),
               p(40,18),p(48,18),p(48,41),p(39,42)], fill="#251c53")
    borde = [p(32,46),p(25,42),p(16,41),p(16,18),p(24,18),p(32,23),
             p(40,18),p(48,18),p(48,41),p(39,42),p(32,46)]
    d.line(borde, fill="#77eafa", width=round(2.4 * escala), joint="curve")
    for puntos in [[(32,24),(32,44)],[(20,23),(24,23),(28,25)],
                   [(44,23),(40,23),(36,25)],[(20,29),(24,29),(28,31)],
                   [(44,29),(40,29),(36,31)]]:
        d.line([p(*v) for v in puntos], fill="#a6eaf8", width=round(1.5 * escala), joint="curve")
    d.ellipse([p(30,12),p(34,16)], fill="#ffcc94")
    return imagen.resize((size,size), Image.Resampling.LANCZOS)


def main() -> int:
    for size in (192, 512):
        destino = ASSETS / f"icon-{size}.png"
        _icono(size).save(destino, optimize=True)
        print(f"[iconos-pwa] Generado {destino.relative_to(ASSETS.parents[1])} ({size}×{size})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
