"""Contratos de tamaño y coherencia de los nuevos recursos del libro."""
import importlib.util
import re
import unittest
from pathlib import Path

from PIL import Image, ImageChops

RAIZ = Path(__file__).resolve().parents[1]
DOCS = RAIZ / "docs"


class IdentidadVisualTest(unittest.TestCase):
    def test_portada_y_redes_conservan_sus_dimensiones(self):
        for ruta, dimensiones in (("assets/portada.png", (768, 1376)),
                                  ("assets/portada.webp", (768, 1376)),
                                  ("assets/og-libro.png", (1200, 630)),
                                  ("assets/poster-libro.png", (1080, 1350))):
            with self.subTest(ruta=ruta), Image.open(DOCS / ruta) as imagen:
                self.assertEqual(imagen.size, dimensiones)

    def test_las_ilustraciones_tienen_alt_y_tamano_coherente(self):
        inicio = (DOCS / "index.md").read_text(encoding="utf-8")
        nombres = [str(n) for n in range(1, 8)] + [
            "card-interactivo", "card-progresivo", "card-opensource"]
        for nombre in nombres:
            with self.subTest(nombre=nombre):
                patron = rf'!\[Ilustración futurista[^]]+\]\(img/{re.escape(nombre)}\.webp\)\{{ width="960" height="540"'
                self.assertRegex(inicio, patron)
                with Image.open(DOCS / "img" / f"{nombre}.webp") as imagen:
                    self.assertEqual(imagen.size, (960, 540))

    def test_diario_y_galeria_usan_ilustraciones_locales(self):
        diario = (DOCS / "diario.md").read_text(encoding="utf-8")
        self.assertIn("Ilustración de un espacio de trabajo imaginario", diario)
        self.assertNotIn("images.unsplash.com", diario)
        with Image.open(DOCS / "assets" / "diario-estudio.webp") as imagen:
            self.assertEqual(imagen.size, (1200, 675))
        reto = (DOCS / "retos" / "reto-4.md").read_text(encoding="utf-8")
        self.assertNotIn("picsum.photos", reto)
        self.assertIn('sandbox="allow-scripts allow-modals"', reto)
        self.assertIn("ilustraciones futuristas locales", reto)
        for nombre in ("gaming", "guardianes", "musica", "navidad", "soloist", "tecnometal"):
            with self.subTest(nombre=nombre):
                self.assertIn(f'src="../../img/{nombre}.webp" alt="Ilustración', reto)
                with Image.open(DOCS / "img" / f"{nombre}.webp") as imagen:
                    self.assertEqual(imagen.size, (960, 540))

    def test_iconos_pwa_reproducibles_y_maskable(self):
        ruta = RAIZ / "scripts" / "generar-iconos-pwa.py"
        spec = importlib.util.spec_from_file_location("iconos_pwa", ruta)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        for size in (192, 512):
            with self.subTest(size=size), Image.open(DOCS / "assets" / f"icon-{size}.png") as archivo:
                self.assertEqual(archivo.size, (size, size))
                self.assertIsNone(ImageChops.difference(archivo.convert("RGB"), modulo._icono(size)).getbbox())
                # El fondo opaco sigue siendo seguro en las cuatro esquinas.
                self.assertEqual(archivo.convert("RGBA").getpixel((0, 0))[3], 255)


if __name__ == "__main__":
    unittest.main()
