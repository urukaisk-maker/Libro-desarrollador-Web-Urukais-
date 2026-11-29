"""Prepara la portada para el póster: recorta la cabecera y quita el fondo blanco.

La portada original es un PNG con fondo blanco puro alrededor del libro. Sobre
el fondo oscuro del póster ese blanco se ve como un marco, así que se vuelve
transparente lo que sea casi blanco y esté conectado con el borde.
"""

from collections import deque
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parents[2]
PORTADA = RAIZ / "docs" / "assets" / "portada.png"
SALIDA = Path("/tmp/portada_recortada.png")

# Píxeles más claros que esto se consideran fondo (0-255)
UMBRAL_BLANCO = 246


def _quitar_fondo(imagen: Image.Image) -> Image.Image:
    """Inunda desde los bordes y hace transparente el blanco conectado."""
    imagen = imagen.convert("RGBA")
    ancho, alto = imagen.size
    pixeles = imagen.load()
    visto = [[False] * ancho for _ in range(alto)]
    cola: deque[tuple[int, int]] = deque()

    for x in range(ancho):
        cola.append((x, 0))
        cola.append((x, alto - 1))
    for y in range(alto):
        cola.append((0, y))
        cola.append((ancho - 1, y))

    while cola:
        x, y = cola.popleft()
        if not (0 <= x < ancho and 0 <= y < alto) or visto[y][x]:
            continue
        visto[y][x] = True
        r, g, b, _ = pixeles[x, y]
        if r < UMBRAL_BLANCO or g < UMBRAL_BLANCO or b < UMBRAL_BLANCO:
            continue  # es parte del libro, no del fondo
        pixeles[x, y] = (255, 255, 255, 0)
        cola.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))

    return imagen


def preparar() -> Path:
    imagen = Image.open(PORTADA).convert("RGB")
    # La franja superior (título quemado + filete) se sustituye por el del póster.
    # Los bordes laterales traen una línea gris de 1 px del propio PNG.
    recortada = imagen.crop((26, 72, imagen.width - 14, imagen.height - 8))
    sin_fondo = _quitar_fondo(recortada)
    # El PNG original trae una sombra suave pegada: por debajo de 60 de alfa
    # son restos que sobre fondo oscuro se ven como polvo.
    datos = sin_fondo.getdata()
    sin_fondo.putdata([(r, g, b, 0) if a < 60 else (r, g, b, a) for r, g, b, a in datos])
    sin_fondo.save(SALIDA)
    print("portada preparada:", sin_fondo.size, "->", SALIDA)
    return SALIDA


if __name__ == "__main__":
    preparar()
