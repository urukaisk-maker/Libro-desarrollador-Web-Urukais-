#!/usr/bin/env python3
"""Genera el póster promocional del libro (1080 x 1350, formato vertical de chat).

Por qué este formato: WhatsApp y Telegram recortan las imágenes muy anchas o
muy altas; 4:5 vertical se ve entera en el móvil sin abrir nada.

Uso:
    .venv/bin/python scripts/poster/generar_poster.py

El QR se genera aquí mismo (sin servicios externos) y apunta a
https://libro.urukais.com
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "scripts"))

from qr import matriz_qr  # noqa: E402

SALIDA = RAIZ / "docs" / "assets" / "poster-libro.png"
# Alias antiguo conservado para enlaces externos; siempre muestra el cartel actual.
ALIAS = RAIZ / "docs" / "assets" / "portada-libro-urukais-2026-11-30.png"
PORTADA = RAIZ / "docs" / "assets" / "portada.png"
URL = "https://libro.urukais.com"

ANCHO, ALTO = 1080, 1350
FONDO = (9, 13, 22)
CIELO = (56, 189, 248)
AMBAR = (250, 204, 21)
BLANCO = (248, 250, 252)
GRIS = (148, 163, 184)
VERDE = (52, 211, 153)

FUENTES = Path("/usr/share/fonts/truetype/dejavu")
BOLD = FUENTES / "DejaVuSans-Bold.ttf"
REGULAR = FUENTES / "DejaVuSans.ttf"


def fuente(ruta: Path, tam: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(ruta), tam)


def centrado(dibujo: ImageDraw.ImageDraw, y: int, texto: str, f: ImageFont.FreeTypeFont, color) -> int:
    ancho = dibujo.textlength(texto, font=f)
    dibujo.text(((ANCHO - ancho) / 2, y), texto, font=f, fill=color)
    return y


def fondo_degradado() -> Image.Image:
    """Degradado vertical sutil + halo azul, como la web."""
    imagen = Image.new("RGB", (ANCHO, ALTO), FONDO)
    dibujo = ImageDraw.Draw(imagen, "RGBA")
    for y in range(ALTO):
        factor = y / ALTO
        dibujo.line(
            [(0, y), (ANCHO, y)],
            fill=(int(9 + 12 * factor), int(13 + 14 * factor), int(22 + 26 * factor)),
        )
    # Halos
    dibujo.ellipse([-380, -320, 620, 460], fill=(56, 189, 248, 20))
    dibujo.ellipse([420, 1020, 1500, 1900], fill=(129, 140, 248, 18))
    return imagen


def dibujar_qr(dibujo: ImageDraw.ImageDraw, x: int, y: int, lado: int) -> None:
    """Dibuja el QR nítido.

    Ojo: el módulo debe medir un número entero de píxeles. Redondear a la baja
    deja huecos de menos de un píxel y los lectores dejan de verlo.
    """
    matriz = matriz_qr(URL)
    modulos = len(matriz)
    quiet = 4
    total = modulos + quiet * 2
    escala = lado // total          # píxeles por módulo, entero
    real = escala * total           # lado efectivo, múltiplo exacto

    dibujo.rounded_rectangle([x, y, x + real, y + real], radius=12, fill=(255, 255, 255))
    for fila, linea in enumerate(matriz):
        for columna, valor in enumerate(linea):
            if valor:
                x0 = x + (columna + quiet) * escala
                y0 = y + (fila + quiet) * escala
                dibujo.rectangle([x0, y0, x0 + escala - 1, y0 + escala - 1], fill=(9, 13, 22))


def main() -> None:
    lienzo = fondo_degradado().convert("RGBA")
    dibujo = ImageDraw.Draw(lienzo)

    # --- Cabecera ---
    f_marca = fuente(BOLD, 26)
    marca = "URUKAIS  ·  LIBRO DEL DESARROLLADOR WEB"
    centrado(dibujo, 46, marca, f_marca, (56, 189, 248))

    # --- Portada del libro ---
    portada = Image.open(PORTADA).convert("RGBA")
    alto_portada = 560
    ancho_portada = int(portada.width * alto_portada / portada.height)
    portada = portada.resize((ancho_portada, alto_portada), Image.LANCZOS)
    x_portada = (ANCHO - ancho_portada) // 2
    y_portada = 96

    # Sombra a partir del alfa real de la portada (no un rectángulo): evita
    # los bordes fantasma que deja el fondo blanco recortado.
    alfa = portada.getchannel("A").point(lambda a: 255 if a > 200 else 0)
    sombra = Image.new("RGBA", (ancho_portada + 120, alto_portada + 120), (0, 0, 0, 0))
    negro = Image.new("RGBA", alfa.size, (0, 0, 0, 170))
    sombra.paste(negro, (60, 60), alfa)
    sombra = sombra.filter(ImageFilter.GaussianBlur(22))
    lienzo.alpha_composite(sombra, (x_portada - 60, y_portada - 40))
    lienzo.alpha_composite(portada, (x_portada, y_portada))

    # --- Titular ---
    y = 700
    f_titulo = fuente(BOLD, 62)
    f_sub = fuente(REGULAR, 30)
    centrado(dibujo, y, "Aprende desarrollo web", f_titulo, BLANCO)
    centrado(dibujo, y + 74, "desde cero, en español", f_titulo, AMBAR)

    y_sub = y + 168
    for linea in ("Gratis, sin registro, en español.", "Con rutas guiadas y ejercicios."):
        centrado(dibujo, y_sub, linea, f_sub, GRIS)
        y_sub += 42

    # --- Cifras ---
    y_cifras = y_sub + 26
    f_num = fuente(BOLD, 44)
    f_eti = fuente(REGULAR, 21)
    columnas = [
        ("38", "capítulos"),
        ("7", "niveles"),
        ("4", "rutas guiadas"),
        ("0 €", "de coste"),
    ]
    ancho_col = ANCHO // len(columnas)
    for indice, (numero, etiqueta) in enumerate(columnas):
        centro_x = ancho_col * indice + ancho_col // 2
        ancho_num = dibujo.textlength(numero, font=f_num)
        dibujo.text((centro_x - ancho_num / 2, y_cifras), numero, font=f_num, fill=CIELO)
        ancho_eti = dibujo.textlength(etiqueta, font=f_eti)
        dibujo.text((centro_x - ancho_eti / 2, y_cifras + 56), etiqueta, font=f_eti, fill=GRIS)

    # --- Pie: QR + enlace ---
    y_pie = 1180
    lado_qr = 150
    dibujar_qr(dibujo, 96, y_pie, lado_qr)

    f_url = fuente(BOLD, 40)
    f_pie = fuente(REGULAR, 25)
    dibujo.text((246, y_pie + 8), "libro.urukais.com", font=f_url, fill=BLANCO)
    dibujo.text((246, y_pie + 60), "Escanea o entra desde el móvil.", font=f_pie, fill=GRIS)
    dibujo.text((246, y_pie + 92), "Licencia MIT · Material abierto", font=f_pie, fill=VERDE)

    # Filete superior
    dibujo.rectangle([0, 0, ANCHO, 6], fill=(56, 189, 248))

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    lienzo.convert("RGB").save(SALIDA, optimize=True)
    ALIAS.write_bytes(SALIDA.read_bytes())
    print("póster:", SALIDA, lienzo.size)


if __name__ == "__main__":
    main()
