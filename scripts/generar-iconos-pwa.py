#!/usr/bin/env python3
"""
scripts/generar-iconos-pwa.py
=============================

Genera los iconos PNG de la PWA (192×192 y 512×512) a partir de la geometría
de docs/assets/favicon.svg, sin dependencias externas (solo Pillow).

Se usan para que el manifest tenga iconos PNG rasterizados, que es lo que
requieren Chrome/Android para instalar la app y para el splash screen.

Uso:
    python3 scripts/generar-iconos-pwa.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parents[1] / "docs" / "assets"
SIZES = (192, 512)

# Paleta del favicon.svg
GRAD_START = (99, 102, 241)
GRAD_END = (245, 158, 11)
SPINE = (67, 56, 202)
RIBBON = (251, 191, 36)
BACKGROUND = (26, 26, 46)


def _lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def _draw_icon(size: int) -> Image.Image:
    # Se dibuja a 8x y se reduce para suavizar bordes (antialias).
    scale = 8
    s = size * scale
    img = Image.new("RGBA", (s, s), BACKGROUND + (255,))
    draw = ImageDraw.Draw(img)

    def unit(v: float) -> float:
        """Convierte coordenadas del viewBox 0..64 a píxeles."""
        return v / 64 * s

    # Fondo con degradado diagonal.
    grad = Image.new("RGBA", (s, s))
    gdraw = ImageDraw.Draw(grad)
    for y in range(s):
        gdraw.line([(0, y), (s, y)], fill=_lerp((26, 26, 46), (40, 36, 78), y / s) + (255,))
    img = Image.alpha_composite(img, grad)
    draw = ImageDraw.Draw(img)

    # Lomo.
    draw.rounded_rectangle(
        [unit(8), unit(10), unit(14), unit(54)], radius=unit(2), fill=SPINE + (255,)
    )

    # Portada con degradado: se pinta por bandas verticales.
    cover = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(cover)
    x0, x1 = int(unit(14)), int(unit(56))
    for x in range(x0, x1):
        colour = _lerp(GRAD_START, GRAD_END, (x - x0) / max(1, x1 - x0))
        cdraw.line([(x, unit(10)), (x, unit(54))], fill=colour + (255,))
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [unit(14), unit(10), unit(56), unit(54)], radius=unit(2), fill=255
    )
    img.paste(cover, (0, 0), mask)

    # Brillo superior (solo la franja de arriba, translúcido).
    shine = Image.new("RGBA", (s, s), (255, 255, 255, 0))
    ImageDraw.Draw(shine).rectangle(
        [unit(14), unit(10), unit(56), unit(18)], fill=(255, 255, 255, 64)
    )
    img.alpha_composite(Image.composite(shine, Image.new("RGBA", (s, s), (0, 0, 0, 0)), mask))

    # Líneas de texto.
    for y, width, alpha in ((22, 28, 230), (28, 22, 190), (34, 26, 155), (40, 18, 115)):
        line = Image.new("RGBA", (s, s), (255, 255, 255, 0))
        ImageDraw.Draw(line).rounded_rectangle(
            [unit(20), unit(y), unit(20 + width), unit(y + 2.5)],
            radius=unit(1.25),
            fill=(255, 255, 255, alpha),
        )
        img.alpha_composite(line)

    # Marcador.
    draw.polygon(
        [(unit(44), unit(10)), (unit(44), unit(22)), (unit(48), unit(19)),
         (unit(52), unit(22)), (unit(52), unit(10))],
        fill=RIBBON + (255,),
    )

    return img.resize((size, size), Image.LANCZOS)


def main() -> int:
    for size in SIZES:
        dest = ASSETS / f"icon-{size}.png"
        _draw_icon(size).save(dest, optimize=True)
        print(f"[iconos-pwa] Generado {dest.relative_to(ASSETS.parents[1])} ({size}×{size})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
