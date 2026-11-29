"""Generador de códigos QR para los materiales gráficos del libro.

Se usa `segno` (Python puro, ~100 KB) en vez de implementar el estándar a mano.

Por qué: se escribió una implementación propia siguiendo la ISO/IEC 18004 y,
tras varias iteraciones, descodificaba bien. Pero eran 200 líneas de
matemáticas delicadas —Reed-Solomon, zigzag, información de formato— donde un
error produce un QR que se ve perfecto y ningún lector reconoce. Para tres
imágenes promocionales no compensa mantener eso: `segno` está probado y es una
dependencia pequeña.

Ver `tests/test_qr.py`: el test comprueba que el QR resultante DESCODIFICA.
"""

from __future__ import annotations

try:
    import segno
except ImportError as error:  # solo necesario para regenerar los materiales
    raise ImportError(
        "Falta `segno`, que solo hace falta para regenerar el póster:\n"
        "    pip install -r requirements-dev.txt"
    ) from error


def matriz_qr(texto: str, nivel_error: str = "l") -> list[list[bool]]:
    """Devuelve la matriz de módulos del QR (True = módulo negro).

    Nivel de corrección L (7 %): suficiente para imprimir un QR de 2 cm en un
    póster y que siga leyéndose con una cámara de móvil.

    `micro=False` es deliberado: segno genera micro-QR para textos cortos, y
    muchos lectores (incluida la cámara de Android) no los reconocen.
    """
    if len(texto.encode("utf-8")) > 2953:
        raise ValueError("URL demasiado larga para un QR")
    codigo = segno.make(texto, error=nivel_error, boost_error=False, micro=False)
    return [[bool(modulo) for modulo in fila] for fila in codigo.matrix]


def version_qr(texto: str) -> int:
    """Versión del QR resultante (1 = 21x21, 2 = 25x25...)."""
    return segno.make(texto, error="l", boost_error=False, micro=False).version
