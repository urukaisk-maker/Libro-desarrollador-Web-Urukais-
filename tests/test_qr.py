"""Tests del generador de QR.

Un QR roto no da error: se ve bien y no se puede leer. Por eso el test lo
descodifica de verdad con OpenCV (dependencia solo de desarrollo: si no está,
se omite) en lugar de comprobar que la matriz tiene 25 filas.
"""

import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

try:
    from qr import matriz_qr, version_qr  # noqa: E402

    HAY_SEGNO = True
except ImportError:  # la CI instala solo requirements.txt
    HAY_SEGNO = False

try:
    import cv2
    import numpy as np

    HAY_OPENCV = True
except ImportError:  # pragma: no cover
    HAY_OPENCV = False


def _a_imagen(matriz):
    """Convierte la matriz en imagen con margen blanco (quiet zone = 4)."""
    n = len(matriz)
    escala, quiet = 10, 4
    imagen = np.full(((n + 2 * quiet) * escala,) * 2, 255, dtype=np.uint8)
    for fila in range(n):
        for col in range(n):
            if matriz[fila][col]:
                y, x = (fila + quiet) * escala, (col + quiet) * escala
                imagen[y : y + escala, x : x + escala] = 0
    return imagen


@unittest.skipUnless(HAY_SEGNO, "segno no instalado (pip install -r requirements-dev.txt)")
class QRTests(unittest.TestCase):
    def test_tamano_por_version(self):
        # Versión 1 = 21x21, versión 2 = 25x25
        self.assertEqual(len(matriz_qr("HOLA")), 21)
        self.assertEqual(len(matriz_qr("https://libro.urukais.com")), 25)
        self.assertEqual(version_qr("HOLA"), 1)

    def test_url_demasiado_larga(self):
        with self.assertRaises(ValueError):
            matriz_qr("x" * 4000)

    @unittest.skipUnless(HAY_OPENCV, "OpenCV no instalado")
    def test_descodifica(self):
        for texto in ("https://libro.urukais.com", "https://libro.urukais.com/presentacion/"):
            with self.subTest(texto=texto):
                leido, _, _ = cv2.QRCodeDetector().detectAndDecode(_a_imagen(matriz_qr(texto)))
                self.assertEqual(leido, texto, "El QR no descodifica: no vale para imprimir")

    def test_poster_tiene_qr_legible(self):
        """El QR del póster ya generado debe descodificar (no solo la matriz)."""
        poster = RAIZ / "docs" / "assets" / "poster-libro.png"
        if not poster.is_file() or not HAY_OPENCV:
            self.skipTest("Sin póster generado u OpenCV")
        leido, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(poster)))
        self.assertEqual(leido, "https://libro.urukais.com")


if __name__ == "__main__":
    unittest.main()
