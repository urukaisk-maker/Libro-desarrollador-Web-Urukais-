"""Google Analytics no puede cargarse antes de que el lector lo acepte.

Lo que había
------------
`mkdocs.yml` declaraba `analytics.provider: google`, y Material incrustaba el
snippet de gtag.js en las 126 páginas. Las cookies `_ga` se instalaban al abrir
cualquier página, antes de leer el aviso. El aviso tenía un solo botón,
«Entendido»: pedía permiso para algo ya hecho y no permitía decir que no.

Lo que se comprueba aquí
------------------------
1. **En el HTML construido**: que no haya ni una etiqueta de Google inyectada
   por Material, que el identificador siga viniendo de mkdocs.yml (un solo
   sitio donde vive) y que el aviso tenga los dos botones.
2. **Ejecutando el script con jsdom**: que sin elección ni al rechazar no se
   cargue nada, que «Aceptar» cargue una sola vez y que se pueda revocar el
   consentimiento, bloquear GA y borrar las cookies accesibles.
3. Que la prosa de privacidad no contradiga al código.

La capa 2 se salta sola si no hay `site/` construido, para no atar los tests de
Python a un `mkdocs build` previo.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MKDOCS = RAIZ / "mkdocs.yml"
MAIN = RAIZ / "overrides" / "main.html"
PLANTILLA_VACIA = RAIZ / "overrides" / "partials" / "integrations" / "analytics" / "custom.html"
SCRIPT = RAIZ / "docs" / "assets" / "js" / "analitica-consentida.js"
FOOTER = RAIZ / "overrides" / "partials" / "footer.html"
SITE = RAIZ / "site"


class ConfiguracionNoInyecta(unittest.TestCase):
    def setUp(self):
        self.mkdocs = MKDOCS.read_text(encoding="utf-8")

    def test_el_proveedor_es_custom_no_google(self):
        # Con `provider: google`, Material emite gtag.js en el <head> y no hay
        # forma de pararlo desde el JS del sitio: la cookie ya está puesta.
        self.assertRegex(
            self.mkdocs,
            r"analytics:\s*\n\s*provider:\s*custom",
            "con provider: google, Material inyecta GA antes de preguntar",
        )

    def test_la_plantilla_del_proveedor_custom_esta_vacia(self):
        # Material busca esta plantilla y la imprime tal cual. Si alguien mete
        # el snippet de Google aquí, se salta el consentimiento por completo.
        self.assertTrue(PLANTILLA_VACIA.exists(), "falta la plantilla de analytics/custom.html")
        codigo = re.sub(r"\{#.*?#\}", "", PLANTILLA_VACIA.read_text(encoding="utf-8"), flags=re.S)
        self.assertEqual(codigo.strip(), "", "la plantilla de analytics no debe imprimir nada")

    def test_el_identificador_sigue_en_mkdocs_yml(self):
        # Duplicarlo en el JS significaría dos sitios que actualizar.
        self.assertIn("G-61PDYH5BZN", self.mkdocs)
        self.assertNotIn("G-61PDYH5BZN", SCRIPT.read_text(encoding="utf-8"))

    def test_el_aviso_tiene_aceptar_y_rechazar(self):
        main = MAIN.read_text(encoding="utf-8")
        for boton in ("acceptCookies", "rejectCookies"):
            self.assertIn(f'id="{boton}"', main)
        # El de rechazar tiene que ser un botón de verdad, no un enlace escondido.
        self.assertIn("cookie-banner__btn--secondary", main)

    def test_el_pie_tiene_entrada_para_cambiar_de_idea(self):
        self.assertIn("uru-cookies", FOOTER.read_text(encoding="utf-8"))


class Comportamiento(unittest.TestCase):
    """Ejecuta el script de verdad. Sin Node o sin site/, se salta."""

    @classmethod
    def setUpClass(cls):
        import os

        cls.node = shutil.which("node")
        if not cls.node or not (SITE / "index.html").exists():
            raise unittest.SkipTest("hace falta node y un site/ construido")

        # jsdom no se instala hasta más tarde en CI (npm install va después de
        # los tests de Python). Sin él, esto se salta: un test que falla por el
        # entorno es peor que uno que no corre.
        cls.jsdom_path = str(RAIZ / "node_modules" / "jsdom")
        entorno = dict(os.environ)
        if (RAIZ / "node_modules" / "jsdom").is_dir():
            entorno["JSDOM_PATH"] = cls.jsdom_path
        sonda = subprocess.run(
            [cls.node, "-e", "require(process.env.JSDOM_PATH || 'jsdom')"],
            capture_output=True, text=True, timeout=30, env=entorno, cwd=RAIZ,
        )
        if sonda.returncode != 0:
            raise unittest.SkipTest(
                "jsdom no disponible todavía (npm install corre después en CI)"
            )

    def ejecuta(self, eleccion: str | None) -> dict:
        """Devuelve cuántos scripts de Google hay, si el aviso se ve, etc."""
        programa = r"""
const { JSDOM } = require(process.env.JSDOM_PATH || 'jsdom');
const fs = require('fs');
const html = fs.readFileSync(process.argv[1], 'utf8');
const js = fs.readFileSync(process.argv[2], 'utf8');
const eleccion = process.argv[3] === 'ninguna' ? null : process.argv[3];
const accion = process.argv[4] || '';

const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'https://libro.urukais.com/' });
const w = dom.window;
const m = new Map();
if (eleccion) m.set('uru-analitica', eleccion);
Object.defineProperty(w, 'localStorage', { value: {
  getItem: (k) => (m.has(k) ? m.get(k) : null),
  setItem: (k, v) => m.set(k, String(v)),
  removeItem: (k) => m.delete(k),
  clear: () => m.clear(),
}, configurable: true });

w.document.cookie = '_ga=prueba; path=/';
w.eval(js);
const banner = w.document.getElementById('cookieBanner');
const visibles = () => banner.classList.contains('cookie-banner--visible');
const google = () => [...w.document.querySelectorAll('script[src]')]
  .filter((s) => (s.getAttribute('src') || '').includes('googletagmanager')).length;

const salida = { antes: google(), visibleAntes: visibles() };
if (accion === 'rechazar') w.document.getElementById('rejectCookies').click();
if (accion === 'aceptar') w.document.getElementById('acceptCookies').click();
if (accion === 'revocar') {
  w.document.querySelector('.uru-cookies').click();
  w.document.getElementById('rejectCookies').click();
}
salida.despues = google();
salida.visibleDespues = visibles();
salida.guardado = m.get('uru-analitica') || null;
salida.dataLayer = Array.isArray(w.dataLayer) ? w.dataLayer.map((args) => Array.from(args)) : [];
salida.bloqueado = w['ga-disable-G-61PDYH5BZN'] === true;
salida.cookies = w.document.cookie;
console.log(JSON.stringify(salida));
"""
        import json
        import os

        entorno = dict(os.environ)
        # jsdom puede estar en node_modules (CI) o suelto vía NODE_PATH (aquí).
        if (RAIZ / "node_modules" / "jsdom").is_dir():
            entorno["JSDOM_PATH"] = self.jsdom_path
        proceso = subprocess.run(
            [self.node, "-e", programa, str(SITE / "index.html"), str(SCRIPT),
             eleccion or "ninguna", self.accion or ""],
            capture_output=True,
            text=True,
            timeout=60,
            env=entorno,
            cwd=RAIZ,
        )
        self.assertEqual(proceso.returncode, 0, proceso.stderr[-800:])
        return json.loads(proceso.stdout.strip().splitlines()[-1])

    accion = ""

    def test_quien_no_ha_elegido_no_carga_google(self):
        self.accion = ""
        datos = self.ejecuta(None)
        self.assertEqual(datos["antes"], 0, "Google cargado antes de preguntar")
        self.assertEqual(datos["despues"], 0)
        self.assertTrue(datos["visibleAntes"], "el aviso tiene que verse")

    def test_rechazar_no_carga_google(self):
        self.accion = "rechazar"
        datos = self.ejecuta(None)
        self.assertEqual(datos["despues"], 0)
        self.assertFalse(datos["visibleDespues"], "el aviso debe cerrarse al rechazar")
        self.assertEqual(datos["guardado"], "no")

    def test_aceptar_carga_google_una_sola_vez(self):
        self.accion = "aceptar"
        datos = self.ejecuta(None)
        self.assertEqual(datos["despues"], 1, "ni cero ni dos: un script de Google")
        self.assertEqual(datos["guardado"], "si")
        self.assertGreaterEqual(len(datos["dataLayer"]), 1, "gtag no llegó a configurarse")

    def test_si_ya_rechazo_no_se_le_pregunta_ni_carga(self):
        self.accion = ""
        datos = self.ejecuta("no")
        self.assertFalse(datos["visibleAntes"])
        self.assertEqual(datos["despues"], 0)

    def test_puede_retirar_el_consentimiento_y_borrar_cookies(self):
        self.accion = "revocar"
        datos = self.ejecuta("si")
        self.assertEqual(datos["guardado"], "no")
        self.assertTrue(datos["bloqueado"], "GA debe quedar deshabilitado tras revocar")
        self.assertNotIn("_ga", datos["cookies"], "la cookie analítica no se eliminó")
        self.assertTrue(
            any(
                len(comando) > 2 and comando[:2] == ["consent", "update"]
                and comando[2].get("analytics_storage") == "denied"
                for comando in datos["dataLayer"]
            ),
            "no se envió a gtag la actualización de consentimiento denegado",
        )

    def test_si_ya_acepto_carga_sin_preguntar(self):
        self.accion = ""
        datos = self.ejecuta("si")
        self.assertFalse(datos["visibleAntes"], "ya dijo que sí: no se le repite")
        self.assertEqual(datos["antes"], 1)


class LaProsaNoContradice(unittest.TestCase):
    def test_la_politica_ya_no_dice_que_se_ejecuta_siempre(self):
        licencia = (RAIZ / "docs" / "licencia.md").read_text(encoding="utf-8")
        self.assertNotIn("Se ejecuta en todas las páginas", licencia)
        self.assertIn("Aceptar", licencia)
        self.assertIn("puedes cambiarla", licencia)


if __name__ == "__main__":
    unittest.main()
