"""Los formularios de colaboración tienen que llevar a algún sitio real.

Lo que había
------------
`proyectos-lectores`, `hall-of-fame` y `retos-comunidad` llevaban
`action="https://formspree.io/f/TU_FORM_ID"`: el identificador de ejemplo de
Formspree, sin sustituir nunca. Al enviar, el navegador salía del sitio y
aterrizaba en un 404. Quien se molestaba en rellenarlo perdía lo escrito.

Y además contradecían la política de privacidad del propio libro («no hay
servidores de terceros ni formularios que guarden nada»): Formspree es
justamente eso.

Lo que se comprueba
-------------------
1. Que no quede ningún marcador de posición en un `action`, ni aquí ni en el
   futuro (`TU_`, `XXXX`, `example.com` como destino de un formulario).
2. Que los tres formularios estén conectados: dos salidas reales (correo e
   issue), ningún `submit` que pueda navegar a ningún sitio.
3. Ejecutando el script: que un formulario vacío no abra nada y marque el
   primer campo que falta, y que relleno abra el issue con los datos dentro.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOCS = RAIZ / "docs"
SCRIPT = DOCS / "assets" / "js" / "colaborar.js"
MKDOCS = RAIZ / "mkdocs.yml"
SITE = RAIZ / "site"

FORMULARIOS = {
    "proyectos-lectores.md": "proyecto-form",
    "hall-of-fame.md": "hall-form",
    "retos-comunidad.md": "reto-form",
}

#: Marcadores de posición típicos que nunca deberían sobrevivir a un `action`.
PLACEHOLDERS = re.compile(r"TU_[A-Z_]+|XXXX|your-form-id|formspree\.io/f/YOUR|example\.com")


class SinMarcadoresDePosicion(unittest.TestCase):
    def test_ningun_action_apunta_a_un_ejemplo(self):
        culpables = []
        for ruta in DOCS.rglob("*.md"):
            texto = ruta.read_text(encoding="utf-8", errors="ignore")
            for action in re.findall(r'<form[^>]*action=["\']([^"\']+)["\']', texto):
                if PLACEHOLDERS.search(action):
                    culpables.append(f"{ruta.name}: {action}")
        self.assertEqual(
            culpables,
            [],
            "un formulario apunta a un marcador de posición: quien lo rellene pierde lo escrito",
        )

    def test_la_palabra_formspree_no_sobrevive_en_el_contenido(self):
        # Puede aparecer en un comentario del JS explicando qué había, y en el
        # changelog, que cuenta lo que pasó y no se reescribe. En el contenido
        # del libro no, porque promete lo contrario.
        for ruta in DOCS.rglob("*.md"):
            if ruta.name == "changelog.md":
                continue
            self.assertNotIn("formspree.io", ruta.read_text(encoding="utf-8").lower())


class Conectados(unittest.TestCase):
    def test_el_script_se_carga(self):
        self.assertIn("assets/js/colaborar.js", MKDOCS.read_text(encoding="utf-8"))

    def test_los_tres_formularios_han_perdido_el_action(self):
        for fichero, clase in FORMULARIOS.items():
            texto = (DOCS / fichero).read_text(encoding="utf-8")
            etiqueta = re.search(rf'<form class="{clase}"[^>]*>', texto)
            self.assertIsNotNone(etiqueta, f"no se encuentra el formulario {clase} en {fichero}")
            self.assertNotIn("action", etiqueta.group(0))

    def test_el_script_cubre_los_tres(self):
        js = SCRIPT.read_text(encoding="utf-8")
        for clase in FORMULARIOS.values():
            self.assertIn(f"'{clase}'", js, f"{clase} no está en colaborar.js")


class EstilosDelFormulario(unittest.TestCase):
    """«Proponer un reto» salía sin estilos: campos a ancho completo, uno por
    fila, con la flecha nativa del <select> y el asterisco en rojo suelto."""

    @classmethod
    def setUpClass(cls):
        cls.md = (DOCS / "retos-comunidad.md").read_text(encoding="utf-8")
        cls.css = (DOCS / "assets" / "css" / "custom.css").read_text(encoding="utf-8")

    def test_el_formulario_tiene_rejilla_de_dos_columnas(self):
        regla = re.search(r"\.md-typeset \.hall-form,\s*\n\.md-typeset \.reto-form \{(.*?)\}", self.css, re.S)
        self.assertIsNotNone(regla)
        self.assertIn("grid-template-columns", regla.group(1))
        self.assertIn("repeat(2", regla.group(1))

    def test_la_descripcion_ocupa_la_fila_entera(self):
        self.assertIn("reto-field--desc", self.md, "la descripción debe ocupar las dos columnas")
        self.assertIn(".reto-field--desc", self.css)

    def test_el_select_lleva_flecha_propia(self):
        """La nativa cambia de tamaño según el navegador y descuadra la altura."""
        self.assertIn("appearance: none", self.css)
        self.assertIn(".reto-field select", self.css)

    def test_el_asterisco_de_obligatorio_tiene_estilo(self):
        self.assertIn(".reto-field .required", self.css)
        self.assertIn('<span class="required">*</span>', self.md)

    def test_los_botones_de_salida_van_agrupados(self):
        self.assertIn(".colaborar-acciones", self.css)
        self.assertIn("justify-content: flex-end", self.css)

    def test_en_movil_una_sola_columna(self):
        self.assertIn("max-width: 44.9375em", self.css, "sin esto, dos columnas en un móvil")


class Comportamiento(unittest.TestCase):
    """Ejecuta el script con jsdom. Se salta si no hay sitio construido o jsdom."""

    @classmethod
    def setUpClass(cls):
        cls.node = shutil.which("node")
        if not cls.node or not (SITE / "hall-of-fame" / "index.html").exists():
            raise unittest.SkipTest("hace falta node y un site/ construido")
        cls.jsdom_path = str(RAIZ / "node_modules" / "jsdom")
        entorno = dict(os.environ)
        if (RAIZ / "node_modules" / "jsdom").is_dir():
            entorno["JSDOM_PATH"] = cls.jsdom_path
        sonda = subprocess.run(
            [cls.node, "-e", "require(process.env.JSDOM_PATH || 'jsdom')"],
            capture_output=True, text=True, timeout=30, env=entorno, cwd=RAIZ,
        )
        if sonda.returncode != 0:
            raise unittest.SkipTest("jsdom no disponible todavía")

    def ejecuta(self, rellenar: bool) -> dict:
        programa = r"""
const { JSDOM } = require(process.env.JSDOM_PATH || 'jsdom');
const fs = require('fs');
const dom = new JSDOM(fs.readFileSync(process.argv[1], 'utf8'), {
  runScripts: 'outside-only', url: 'https://libro.urukais.com/hall-of-fame/',
});
const w = dom.window;
Object.defineProperty(w, 'localStorage', { value: {
  getItem: () => null, setItem() {}, removeItem() {}, clear() {},
}, configurable: true });

let abierto = null;
w.open = (u) => { abierto = u; return null; };
w.HTMLAnchorElement.prototype.click = function () {
  if (String(this.href).startsWith('mailto:')) abierto = this.href;
};

w.eval(fs.readFileSync(process.argv[2], 'utf8'));
const form = w.document.querySelector('form.hall-form');
const salida = { botones: [...form.querySelectorAll('.colaborar-acciones button')].map(b => b.textContent.trim()) };
salida.submits = form.querySelectorAll('button[type="submit"]').length;

if (process.argv[3] === 'rellenar') {
  form.querySelector('#hall-nombre').value = 'Ana García';
  form.querySelector('#hall-fecha').value = '2026-11-30';
  form.querySelector('#hall-pais').value = 'España';
}

form.querySelector('.colaborar-acciones button:last-child').click();
salida.abierto = abierto;
salida.aviso = (form.querySelector('.colaborar-aviso') || {}).textContent || '';
salida.invalidos = [...form.querySelectorAll('[aria-invalid="true"]')].map(c => c.id);
salida.foco = w.document.activeElement ? w.document.activeElement.id : null;
console.log(JSON.stringify(salida));
"""
        entorno = dict(os.environ)
        if (RAIZ / "node_modules" / "jsdom").is_dir():
            entorno["JSDOM_PATH"] = self.jsdom_path
        proceso = subprocess.run(
            [self.node, "-e", programa,
             str(SITE / "hall-of-fame" / "index.html"), str(SCRIPT),
             "rellenar" if rellenar else "vacio"],
            capture_output=True, text=True, timeout=60, env=entorno, cwd=RAIZ,
        )
        self.assertEqual(proceso.returncode, 0, proceso.stderr[-600:])
        return json.loads(proceso.stdout.strip().splitlines()[-1])

    def test_hay_dos_salidas_y_ningun_submit(self):
        datos = self.ejecuta(rellenar=False)
        self.assertEqual(len(datos["botones"]), 2, datos["botones"])
        self.assertEqual(datos["submits"], 0, "un submit podría navegar a cualquier sitio")

    def test_sin_rellenar_no_abre_nada_y_marca_lo_que_falta(self):
        datos = self.ejecuta(rellenar=False)
        self.assertIsNone(datos["abierto"], "se ha abierto algo con campos obligatorios vacíos")
        self.assertIn("hall-nombre", datos["invalidos"])
        self.assertEqual(datos["foco"], "hall-nombre", "el foco debe ir al primer campo que falta")
        self.assertIn("Faltan", datos["aviso"])

    def test_relleno_abre_el_issue_con_los_datos_dentro(self):
        datos = self.ejecuta(rellenar=True)
        self.assertIsNotNone(datos["abierto"])
        self.assertTrue(datos["abierto"].startswith("https://github.com/"), datos["abierto"])
        self.assertIn("Hall%20of%20Fame", datos["abierto"])
        for valor in ("Ana%20Garc%C3%ADa", "Espa%C3%B1a", "2026-11-30"):
            self.assertIn(valor, datos["abierto"], f"falta «{valor}» en el issue")

    def test_el_titulo_del_reto_ocupa_la_fila_entera(self):
        """Su marcador no cabe en media columna y se cortaba a mitad de frase.

        En una captura del navegador real se leía «Ej: Generador de contraseñas
        se…». Con la clase `--ancho` el campo usa las dos columnas de la
        rejilla, donde el texto entra entero.
        """
        html = (SITE / "retos-comunidad" / "index.html").read_text(encoding="utf-8")
        campo = re.search(
            # El minificador deja `for=reto-titulo` sin comillas.
            r'<div class="reto-field[^"]*"[^>]*>\s*<label\s+for=["\']?reto-titulo', html
        )
        self.assertIsNotNone(campo, "no encuentro el campo del título")
        self.assertIn(
            "reto-field--ancho",
            campo.group(0),
            "el título del reto debe ocupar la fila entera",
        )
        css = (SITE / "assets" / "css" / "custom.css").read_text(encoding="utf-8")
        self.assertRegex(
            css,
            r"\.reto-field--ancho[^{]*\{[^}]*grid-column:\s*1\s*/\s*-1",
            "la clase --ancho no tiene regla de fila entera",
        )


if __name__ == "__main__":
    unittest.main()
