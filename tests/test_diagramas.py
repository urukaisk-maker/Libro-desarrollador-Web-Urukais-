"""
tests/test_diagramas.py
Blinda la carga de Mermaid y la sintaxis de los diagramas.

Dos cosas que ya fallaron y no deben repetirse:

1. La versión de Mermaid del navegador debe estar clavada y protegida con
   SRI para que una sustitución inesperada del artefacto del CDN no se ejecute.
2. `mkdocs build` no mira dentro de los diagramas. La CI los valida con el
   mismo parser versionado que usa el sitio (`npm run valida:diagramas`).
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MAIN = RAIZ / "overrides" / "main.html"
SITE = RAIZ / "site"


class VersionClavada(unittest.TestCase):
    def setUp(self):
        self.main = MAIN.read_text(encoding="utf-8")

    def test_hay_version_exacta(self):
        m = re.search(r"mermaid@(\d+)\.(\d+)\.(\d+)", self.main)
        self.assertIsNotNone(
            m, "main.html debe cargar Mermaid con una versión exacta (x.y.z)"
        )

    def test_no_se_carga_con_version_mayor_suelta(self):
        # Solo se acepta x.y.z. 'mermaid@11' haría que Material resolviera la
        # última 11.x publicada y podría romper diagramas sin tocar el repo.
        # Se ignoran los comentarios Jinja {# #}, donde el patrón se cita como
        # ejemplo de lo que NO hay que hacer.
        codigo = re.sub(r"\{#.*?#\}", "", self.main, flags=re.S)
        for m in re.finditer(r"mermaid@([\w.-]+)", codigo):
            version = m.group(1)
            self.assertRegex(
                version, r"^\d+\.\d+\.\d+$",
                f"mermaid@{version} no fija las tres partes de la versión",
            )

    def test_script_del_cdn_lleva_integridad_sri(self):
        import base64
        import hashlib

        codigo = re.sub(r"\{#.*?#\}", "", self.main, flags=re.S)
        etiqueta = re.search(r"<script[^>]*mermaid@11\.12\.0[^>]*>", codigo, re.S)
        self.assertIsNotNone(etiqueta, "no se encuentra la etiqueta de Mermaid fijada")
        sri = re.search(r"integrity=\"(sha384-[A-Za-z0-9+/]{64})\"", etiqueta.group(0))
        self.assertIsNotNone(sri, "falta la integridad SRI de Mermaid")
        self.assertIn('crossorigin="anonymous"', etiqueta.group(0))

        paquete = RAIZ / "node_modules" / "mermaid" / "dist" / "mermaid.min.js"
        if not paquete.is_file():
            self.skipTest("npm ci no ejecutado: no se puede comparar el SRI con el paquete")
        digest = base64.b64encode(hashlib.sha384(paquete.read_bytes()).digest()).decode("ascii")
        self.assertEqual(sri.group(1), "sha384-" + digest, "el SRI no corresponde al paquete bloqueado")

    def test_va_en_la_cabeza_y_antes_del_bundle(self):
        # El guard de Material es `typeof mermaid == "undefined"`, así que el
        # script tiene que ejecutarse ANTES del bundle o no sirve de nada.
        self.assertLess(
            self.main.index("{% block extrahead %}"),
            self.main.index("{% block scripts %}"),
        )
        cabeza = self.main.index("{% block extrahead %}")
        fin_cabeza = self.main.index("{% endblock %}", cabeza)
        script = self.main.index("cdn.jsdelivr.net/npm/mermaid@", cabeza)
        self.assertLess(
            script, fin_cabeza,
            "el script de Mermaid debe estar dentro de extrahead, no en scripts",
        )

    def test_no_se_carga_dos_veces(self):
        self.assertEqual(
            len(re.findall(r"npm/mermaid@", self.main)), 1,
            "cargar Mermaid dos veces rompe el inicializado de Material",
        )


class DiagramasEnElSitio(unittest.TestCase):
    """Se ejecuta después de `mkdocs build`."""

    def setUp(self):
        if not SITE.is_dir():
            self.skipTest("no hay site/: ejecuta mkdocs build antes")

    def test_los_bloques_mermaid_llegan_enteros(self):
        # Un diagrama con los saltos de línea convertidos en '\n' literales
        # llega a Mermaid como una sola línea y falla.
        for html in SITE.rglob("*.html"):
            texto = html.read_text(encoding="utf-8", errors="ignore")
            for m in re.finditer(r'<pre class="?mermaid"?><code>(.*?)</code></pre>', texto, re.S):
                cuerpo = m.group(1)
                if "\n" not in cuerpo and "\\n" in cuerpo:
                    self.fail(
                        f"{html.relative_to(SITE)}: el diagrama llega con "
                        f"'\\n' literales en vez de saltos de línea"
                    )

    def test_el_capitulo_21_conserva_su_diagrama(self):
        # Ese diagrama es el que rompió. Si el build lo pierde o lo parte, aquí
        # se ve antes de llegar al navegador.
        pagina = SITE / "capitulos" / "21-web-components" / "index.html"
        if not pagina.is_file():
            self.skipTest("capítulo 21 no construido")
        html = pagina.read_text(encoding="utf-8")
        m = re.search(r'<pre class="?mermaid"?><code>(.*?)</code></pre>', html, re.S)
        self.assertIsNotNone(m, "el capítulo 21 ya no tiene bloque mermaid")
        self.assertIn("stateDiagram-v2", m.group(1))
        self.assertIn("connectedCallback", m.group(1))


if __name__ == "__main__":
    unittest.main()
