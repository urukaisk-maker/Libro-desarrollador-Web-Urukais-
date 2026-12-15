"""
tests/test_errata_privacidad.py
Blinda el enlace de errata por página y el aviso de privacidad.

Lo que ya se rompió y no debe repetirse:

1. El banner de cookies tenía la clase base en display:none y ningún script lo
   gestionaba: el botón «Aceptar» no hacía nada y el aviso nunca se vio. Ahora
   se muestra y se descarta de verdad.

   OJO: en el primer intento di por hecho que Google Analytics no existía, y me
   equivoqué: sí está configurado en mkdocs.yml (extra.analytics). Los tests de
   aquí abajo vigilan que la prosa no vuelva a decir lo contrario.

   Segundo episodio: estaba, pero se cargaba antes de preguntar. El aviso tenía
   un solo botón («Entendido») y gtag.js viajaba en el <head> de las 126
   páginas. Ahora hay opt-in real y sus pruebas viven en
   tests/test_analitica_consentida.py.
2. La «política de privacidad» enlazaba a #licencia, que es la licencia MIT.
3. errata.js puede quedarse sin registrar en extra_javascript y desaparecer
   del sitio en silencio (ya pasó con share.js).
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MKDOCS = RAIZ / "mkdocs.yml"
MAIN = RAIZ / "overrides" / "main.html"
CUSTOM_CSS = RAIZ / "docs" / "assets" / "css" / "custom.css"
ERRATA_JS = RAIZ / "docs" / "assets" / "js" / "errata.js"
AVISO_JS = RAIZ / "docs" / "assets" / "js" / "analitica-consentida.js"
CONTACTO = RAIZ / "docs" / "contacto.md"
LICENCIA = RAIZ / "docs" / "licencia.md"


class ErrataPorPagina(unittest.TestCase):
    def setUp(self):
        self.js = ERRATA_JS.read_text(encoding="utf-8")
        self.mkdocs = MKDOCS.read_text(encoding="utf-8")

    def test_registrado_en_extra_javascript(self):
        bloque = re.search(r"^extra_javascript:\n((?:\s+- .*\n)+)", self.mkdocs, re.M)
        self.assertIsNotNone(bloque)
        registros = [l for l in bloque.group(1).splitlines() if "errata.js" in l]
        self.assertEqual(len(registros), 1, f"errata.js debe registrarse una vez, hay {len(registros)}")

    def test_usa_title_y_body_no_solo_template(self):
        # Con blank_issues_enabled: false, un enlace con solo ?template= se
        # queda en el selector sin rellenar nada.
        self.assertIn("?title=", self.js)
        self.assertIn("&body=", self.js)

    def test_el_cuerpo_lleva_la_pagina_y_el_capitulo(self):
        # El valor está en no tener que describir dónde está el fallo.
        self.assertIn("location.href", self.js)
        self.assertIn("document.title", self.js)

    def test_etiqueta_errata_declarada(self):
        self.assertIn("labels=", self.js, "el issue debería llegar clasificado como errata")

    def test_respeta_reduced_motion(self):
        self.assertIn("prefers-reduced-motion", CUSTOM_CSS.read_text(encoding="utf-8"))

    def test_una_sola_inyeccion_por_navegacion(self):
        # Patrón SPA: si no se limpia, los enlaces se acumulan al navegar.
        self.assertIn("getElementById('errata-reportar')", self.js)
        self.assertIn("document$.subscribe", self.js)


class AvisoDePrivacidad(unittest.TestCase):
    def setUp(self):
        self.main = MAIN.read_text(encoding="utf-8")
        self.js = AVISO_JS.read_text(encoding="utf-8")
        self.css = CUSTOM_CSS.read_text(encoding="utf-8")

    def test_el_aviso_no_niega_la_analitica(self):
        # El sitio SÍ carga GA4 (mkdocs.yml -> extra.analytics). Un aviso que
        # diga «sin rastreadores» o «sin cookies» sería falso.
        self.assertNotIn("sin rastreadores", self.main.lower())
        self.assertNotIn("No se mide", self.main)

    def test_no_anuncia_cookies_que_no_existen(self):
        # El texto puede hablar de cookies, pero no para decir que las usa
        # siempre: ahora se pregunta antes.
        self.assertNotIn("Este sitio usa cookies", self.main)
        self.assertIn("Aceptar", self.main)
        self.assertIn("Rechazar", self.main)

    def test_enlaza_a_la_seccion_de_privacidad(self):
        self.assertIn("licencia/#privacidad", self.main)

    def test_los_botones_estan_conectados(self):
        # Antes el botón existía y ningún script lo escuchaba.
        for boton in ("acceptCookies", "rejectCookies"):
            self.assertIn(boton, self.js)
            self.assertIn(boton, self.main)
        self.assertIn("addEventListener", self.js)

    def test_opt_in_sin_parpadeo(self):
        # Base display:none + clase visible solo cuando el JS confirma.
        self.assertIn("cookie-banner--visible", self.css)
        self.assertIn("cookie-banner--visible", self.js)

    def test_sobrevive_sin_localstorage(self):
        # Modo privado: no debe romperse ni entrar en bucle. leer() y guardar()
        # van envueltos en try/catch y devuelven un valor usable.
        self.assertIn("function leer()", self.js)
        self.assertIn("function guardar(", self.js)
        self.assertGreaterEqual(self.js.count("catch (e)"), 2)


class PrivacidadCoherenteConLaConfiguracion(unittest.TestCase):
    """La política no puede contradecir a mkdocs.yml."""

    def _usa_analitica(self):
        return bool(re.search(r"^\s*analytics:\s*$", MKDOCS.read_text(encoding="utf-8"), re.M))

    def test_si_hay_analitica_la_privacidad_lo_dice(self):
        if not self._usa_analitica():
            self.skipTest("no hay analítica configurada")
        texto = LICENCIA.read_text(encoding="utf-8")
        self.assertIn("Google Analytics", texto,
                      "mkdocs.yml carga analítica y la política de privacidad no la menciona")
        self.assertNotIn("No se mide", texto)
        self.assertNotIn("no instala cookies", texto.lower())

    def test_el_aviso_de_privacidad_no_la_niega(self):
        if not self._usa_analitica():
            self.skipTest("no hay analítica configurada")
        main = MAIN.read_text(encoding="utf-8").lower()
        self.assertNotIn("sin cookies y sin rastreadores", main)


class PrivacidadAccesible(unittest.TestCase):
    def test_seccion_privacidad_en_la_pagina_legal(self):
        self.assertIn("## 🔐 Privacidad", LICENCIA.read_text(encoding="utf-8"))

    def test_contacto_enlaza_a_privacidad_no_a_licencia(self):
        contacto = CONTACTO.read_text(encoding="utf-8")
        self.assertNotIn('href="../#licencia"', contacto)
        self.assertIn("licencia.md#privacidad", contacto)


class CifrasDelProyecto(unittest.TestCase):
    """Las cifras se quedaron congeladas tras ampliar ejercicios y diagramas."""

    def _cuenta(self, patron, fichero="docs"):
        total = 0
        for ruta in (RAIZ / fichero).rglob("*.md"):
            total += sum(1 for _ in re.finditer(patron, ruta.read_text(encoding="utf-8", errors="ignore")))
        return total

    def test_ejercicios_reales(self):
        ejercicios = [p for p in (RAIZ / "docs" / "ejercicios").glob("*.md") if p.name != "index.md"]
        self.assertEqual(len(ejercicios), 38, "el número de ejercicios cambió: actualiza portada, prensa y presentación")

    def test_diagramas_reales(self):
        total = self._cuenta(r"```mermaid")
        self.assertEqual(total, 35, "el número de diagramas cambió: actualiza portada, prensa y presentación")

    def test_cifras_actuales_en_material_publico(self):
        """La presentación y prensa también reflejan el número real de bloques."""
        total = self._cuenta(r"```mermaid")
        expected = {
            "README.md": f"Diagramas Mermaid | {total} bloques",
            "docs/prensa.md": f"{total} diagramas",
            "docs/resumen-proyecto.md": f"{total}/{total}",
            "docs/presentacion.html": f"{total} diagramas Mermaid",
            "deploy/urukais.com/index.html": f"<dt>{total}</dt><dd>diagramas</dd>",
        }
        for fichero, texto in expected.items():
            with self.subTest(fichero=fichero):
                self.assertIn(texto, (RAIZ / fichero).read_text(encoding="utf-8"))

    def test_menu_del_proyecto_coincide(self):
        # Tercera copia de las mismas cifras, en overrides/main.html.
        # Se me escapó en el primer barrido: solo miraba docs/.
        main = (RAIZ / "overrides" / "main.html").read_text(encoding="utf-8")
        numeros = re.findall(
            r'uru-pm__stat-value">(\d+)</span>\s*<span class="uru-pm__stat-label">(\w+)',
            main,
        )
        self.assertEqual(
            numeros,
            [("38", "Capítulos"), ("7", "Niveles"), ("38", "Ejercicios"), ("35", "Diagramas")],
            "el menú del proyecto repite las cifras y se desincroniza",
        )

    def test_portada_coincide_con_la_realidad(self):
        index = (RAIZ / "docs" / "index.md").read_text(encoding="utf-8")
        # Las cifras del bloque de stats deben ser 38 / 7 / 38 / 35.
        numeros = re.findall(
            r'book-stat__number">(\d+)</span>\s*<span class="book-stat__label">(\w+)',
            index,
        )
        self.assertEqual(
            numeros,
            [("38", "Capítulos"), ("7", "Niveles"), ("38", "Ejercicios"), ("35", "Diagramas")],
            "las cifras de la portada no coinciden con lo que hay de verdad",
        )


if __name__ == "__main__":
    unittest.main()
