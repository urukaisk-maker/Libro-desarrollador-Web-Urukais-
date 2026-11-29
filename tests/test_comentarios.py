"""
tests/test_comentarios.py
Blinda la integración de giscus y el bloque de compartir.

Tres reglas que ya se rompieron una vez y no deben volver a romperse:

1. El bloque de compartir debe tener UNA sola fuente (`assets/js/share.js`).
   Antes estaba duplicado: el partial inyectaba sus botones y share.js también.
2. `share.js` debe estar realmente cargado: al moverlo de `main.html` a
   `extra_javascript` se quedó sin registrar y los botones desaparecieron
   del sitio entero en silencio.
3. La categoría de giscus debe ser de tipo Announcement. giscus recomienda
   esa categoría para que solo los mantenedores y la app creen discusiones;
   cambiarla por `General` abriría la creación manual al público.
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PARTIAL = RAIZ / "overrides" / "partials" / "comments.html"
MAIN = RAIZ / "overrides" / "main.html"
MKDOCS = RAIZ / "mkdocs.yml"
# giscus lo lee con la API de contenidos de GitHub, desde la RAÍZ DEL REPO,
# no desde el sitio desplegado (services/github/getFile.ts). No lo muevas a docs/.
GISCUS_JSON = RAIZ / "giscus.json"
SHARE_JS = RAIZ / "docs" / "assets" / "js" / "share.js"


class CompartirFuenteUnica(unittest.TestCase):
    def test_partial_no_duplica_markup_de_compartir(self):
        html = PARTIAL.read_text(encoding="utf-8")
        # El <div class="share-buttons"> lo crea share.js, no el partial.
        self.assertNotIn(
            'class="share-buttons"', html,
            "comments.html vuelve a inyectar el markup de compartir: "
            "share.js ya lo hace y se duplicarían los botones",
        )
        self.assertNotIn(
            "share-buttons__title", html,
            "comments.html define estilos/markup de compartir que ya están en share.css",
        )

    def test_share_js_cargado_una_sola_vez(self):
        mkdocs = MKDOCS.read_text(encoding="utf-8")
        en_extra = re.search(r"^extra_javascript:\n((?:\s+- .*\n)+)", mkdocs, re.M)
        self.assertIsNotNone(en_extra, "mkdocs.yml no tiene extra_javascript")
        registros = [
            l for l in en_extra.group(1).splitlines() if "share.js" in l
        ]
        self.assertEqual(
            len(registros), 1,
            f"share.js debe estar registrado exactamente una vez en extra_javascript, hay {len(registros)}",
        )

    def test_share_js_no_se_carga_tambien_desde_main(self):
        html = MAIN.read_text(encoding="utf-8")
        self.assertNotIn(
            "assets/js/share.js", html,
            "share.js se carga dos veces (main.html + extra_javascript)",
        )

    def test_share_js_existe_y_tiene_guard(self):
        codigo = SHARE_JS.read_text(encoding="utf-8")
        # Sin el guard, dos cargas inyectarían dos bloques de botones.
        self.assertIn("querySelector('.share-buttons')", codigo)
        self.assertIn("prefers-reduced-motion", (RAIZ / "docs/assets/css/share.css").read_text(encoding="utf-8"))


class ConfiguracionGiscus(unittest.TestCase):
    def setUp(self):
        self.partial = PARTIAL.read_text(encoding="utf-8")

    def test_categoria_es_announcement(self):
        categoria = re.search(r"setAttribute\('data-category', '([^']+)'\)", self.partial)
        self.assertIsNotNone(categoria, "no se encuentra data-category en comments.html")
        self.assertEqual(
            categoria.group(1), "Announcements",
            "giscus recomienda una categoría de tipo Announcement; "
            "con una categoría abierta cualquier lector podría crear discusiones",
        )

    def test_categoria_y_repo_van_en_par(self):
        # Si una cambia sin la otra, giscus falla al cargar sin decir nada.
        self.assertIn("data-repo-id', 'R_kgDOVF4YjQ'", self.partial)
        self.assertIn("data-category-id', 'DIC_kwDOVF4Yjc4DIHN2'", self.partial)

    def test_carga_diferida(self):
        # Sin el gate de interacción, giscus mete un iframe de terceros
        # en cada visita y en cada navegación SPA.
        self.assertIn("giscusUserInteracted", self.partial)
        self.assertIn("IntersectionObserver", self.partial)

    def test_giscus_json_en_la_raiz_del_repositorio(self):
        self.assertTrue(
            GISCUS_JSON.is_file(),
            "falta giscus.json en la raíz del repo: sin él, cualquier origen "
            "puede montar el widget contra las discusiones de este repo",
        )
        self.assertFalse(
            (RAIZ / "docs" / "giscus.json").exists(),
            "giscus.json NO va en docs/: giscus lo busca en la raíz del repo",
        )
        import json
        datos = json.loads(GISCUS_JSON.read_text(encoding="utf-8"))
        origenes = datos.get("origins", [])
        self.assertTrue(origenes, "giscus.json debe restringir los orígenes")
        for origen in origenes:
            self.assertFalse(
                origen.endswith("/"),
                f"el origen {origen!r} no debe acabar en '/': giscus compara con window.origin",
            )
        self.assertIn("https://libro.urukais.com", origenes)


class FormularioDeContacto(unittest.TestCase):
    def setUp(self):
        self.md = (RAIZ / "docs" / "contacto.md").read_text(encoding="utf-8")

    def test_tiene_salida_sin_cliente_de_correo(self):
        # El formulario original solo hacía mailto: y no enviaba nada.
        self.assertIn("btn-issue", self.md, "el formulario necesita una salida que no dependa del gestor de correo")

    def test_valida_antes_de_construir_el_mensaje(self):
        # Antes se apoyaba en reportValidity(); ahora hay validación por campo
        # con mensaje propio, que es más útil que el globo del navegador.
        self.assertIn("validarTodo", self.md)
        self.assertIn("aria-invalid", self.md)

    def test_anuncio_de_estado_accesible(self):
        self.assertIn('aria-live="polite"', self.md, "el feedback del envío debe anunciarse a lectores de pantalla")

    def test_clases_con_estilos_definidos(self):
        css = (RAIZ / "docs" / "assets" / "css" / "custom.css").read_text(encoding="utf-8")
        for clase in ("contact-form", "contact-field", "contact-actions", "contact-feedback"):
            self.assertIn(f".{clase}", css, f"la clase .{clase} se usa en contacto.md pero no tiene estilos")


if __name__ == "__main__":
    unittest.main()
