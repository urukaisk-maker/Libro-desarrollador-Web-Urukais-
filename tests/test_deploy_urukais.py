"""Comprueba que la portada de urukais.com sigue cumpliendo el trato.

Esa página no se sirve desde este repositorio: se sube a mano por FTP al
alojamiento gratuito de OVH. Por eso nadie la mira al hacer un PR, y por eso
acaba teniendo cosas que se acordaron no tener.

Lo acordado para urukais.com: español, un único fichero subible por FTP, sin
cookies de terceros y sin analítica.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PORTADA = RAIZ / "deploy" / "urukais.com" / "index.html"


class PortadaUrukaisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = PORTADA.read_text(encoding="utf-8")

    def test_es_un_unico_fichero_subible_por_ftp(self):
        """Sin CSS ni JS locales: si los hubiera, subir «un fichero» sería mentira."""
        self.assertTrue(PORTADA.exists(), "falta deploy/urukais.com/index.html")
        locales = re.findall(
            r'<(?:link[^>]+href|script[^>]+src)=["\'](?!https?:|//|data:)([^"\']+)["\']',
            self.html,
        )
        self.assertEqual(locales, [], f"la portada depende de ficheros locales: {locales}")

    def test_no_carga_analitica_ni_cookies_de_terceros(self):
        prohibido = ["googletagmanager", "google-analytics", "gtag(", "fbq(", "hotjar", "clarity"]
        encontrado = [m for m in prohibido if m.lower() in self.html.lower()]
        self.assertEqual(encontrado, [], f"la portada carga terceros no acordados: {encontrado}")

    def test_esta_en_espanol_y_declara_su_direccion(self):
        self.assertIn('lang="es"', self.html)
        # El canonical importa: la copia de OVH y la de GH Pages no deben competir.
        self.assertIn('rel="canonical" href="https://urukais.com/"', self.html)

    def test_los_enlaces_externos_abren_con_noopener(self):
        """`target="_blank"` sin `rel="noopener"` deja la pestaña de origen accesible."""
        sueltos = re.findall(r'<a[^>]+target="_blank"[^>]*>', self.html)
        sin_rel = [
            a for a in sueltos if "noopener" not in a and "noreferrer" not in a
        ]
        self.assertEqual(sin_rel, [], f"{len(sin_rel)} enlaces sin rel=noopener")


if __name__ == "__main__":
    unittest.main()
