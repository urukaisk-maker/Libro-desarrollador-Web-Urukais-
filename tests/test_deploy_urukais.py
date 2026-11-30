"""Comprueba que la portada de urukais.com sigue cumpliendo el trato.

Esa página no se sirve desde este repositorio: `deploy/urukais.com/index.html`
se publica en urukaisk-maker.github.io (GitHub Pages, `CNAME urukais.com`).
Por eso nadie la mira al hacer un PR, y por eso acaba teniendo cosas que se
acordaron no tener.

Lo acordado para urukais.com: español, un único fichero sin dependencias
locales, sin cookies de terceros y sin analítica.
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

    def test_es_un_unico_fichero_sin_dependencias_locales(self):
        """Sin CSS ni JS locales: si los hubiera, «un fichero» sería mentira."""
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
        # El canonical importa: urukais.com y urukaisk-maker.github.io no deben competir.
        self.assertIn('rel="canonical" href="https://urukais.com/"', self.html)

    def test_cada_proyecto_enlaza_su_demo_y_su_codigo(self):
        """La tarjeta del centro de mando existía con una URL de despliegue vieja.

        Los proyectos de Vercel cambian de dominio al redesplegar (`-mmcq` es
        el que funciona). Y el repo no aparecía en ningún lado. Se comprueba
        que la demo enlazada es la buena y que el código está a un clic.
        """
        # La tarjeta entera, más el párrafo con el enlace al repo que va justo
        # debajo (dentro sería un <a> anidado, que es HTML inválido).
        bloque = re.search(
            r'<a class="tarjeta"[^>]*href="([^"]*centro-mando[^"]*)"[^>]*>(.*?)</a>\s*'
            r'(<p class="tarjeta__fuente">.*?</p>)?',
            self.html,
            re.S,
        )
        self.assertIsNotNone(bloque, "no hay tarjeta del centro de mando")
        url, cuerpo, fuente = bloque.group(1), bloque.group(2), bloque.group(3) or ""
        self.assertIn("-mmcq", url, "la demo enlazada no es el despliegue que funciona")
        self.assertIn(
            "github.com/urukaisk-maker/centro-mando-gamer-el-nino",
            fuente,
            "el código del proyecto no está enlazado junto a la tarjeta",
        )
        # Un <a> dentro de otro <a> rompe el enlace exterior.
        self.assertNotIn("<a ", cuerpo, "enlace anidado dentro de la tarjeta")
        self.assertNotIn('target="_blank"><a', cuerpo + fuente)

    def test_el_enlace_al_codigo_va_en_el_bloque_de_su_tarjeta(self):
        """El repo no puede ser una celda suelta de la rejilla.

        `.rejilla` es un grid: un `<p>` hijo suelto ocupa una celda propia y el
        «Código en GitHub» aparece flotando lejos de su proyecto. Se comprueba
        que cada `.tarjeta__bloque` tiene exactamente una tarjeta y que el
        enlace al repo está dentro del mismo bloque que la del centro de mando.
        """
        bloques = re.findall(
            r'<div class="tarjeta__bloque[^"]*">(.*?)\n\s*</div>', self.html, re.S
        )
        self.assertEqual(len(bloques), 7, "deben ser 7 bloques, uno por proyecto")
        for numero, bloque in enumerate(bloques, 1):
            tarjetas = len(re.findall(r'<a class="tarjeta"', bloque))
            self.assertEqual(tarjetas, 1, f"el bloque {numero} no tiene una sola tarjeta")

        con_repo = [b for b in bloques if "centro-mando-gamer-el-nino" in b and 'class="tarjeta"' in b]
        self.assertEqual(len(con_repo), 1, "el repo debe estar en el bloque del centro de mando")
        self.assertIn("Centro de Mando", con_repo[0])

    def test_los_enlaces_externos_abren_con_noopener(self):
        """`target="_blank"` sin `rel="noopener"` deja la pestaña de origen accesible."""
        sueltos = re.findall(r'<a[^>]+target="_blank"[^>]*>', self.html)
        sin_rel = [
            a for a in sueltos if "noopener" not in a and "noreferrer" not in a
        ]
        self.assertEqual(sin_rel, [], f"{len(sin_rel)} enlaces sin rel=noopener")


if __name__ == "__main__":
    unittest.main()
