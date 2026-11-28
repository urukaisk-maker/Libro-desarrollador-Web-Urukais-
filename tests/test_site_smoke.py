from html.parser import HTMLParser
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


class ElementParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class BuiltSiteSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playground = (SITE / "playground" / "index.html").read_text(encoding="utf-8")
        cls.exercises = (SITE / "ejercicios-playground" / "index.html").read_text(encoding="utf-8")
        cls.home = (SITE / "index.html").read_text(encoding="utf-8")
        cls.playground_elements = ElementParser()
        cls.playground_elements.feed(cls.playground)
        cls.exercise_elements = ElementParser()
        cls.exercise_elements.feed(cls.exercises)

    def test_main_playground_has_valid_controls_and_preview(self):
        ids = {attrs.get("id") for _, attrs in self.playground_elements.elements}
        self.assertTrue({"pg-html", "pg-css", "pg-js", "pg-run", "pg-reset", "pg-output"}.issubset(ids))
        self.assertIn("playground__editor", [attrs.get("class") for _, attrs in self.playground_elements.elements])

    def test_six_exercise_editors_have_run_buttons_and_previews(self):
        run_buttons = [attrs for tag, attrs in self.exercise_elements.elements if tag == "button" and "data-run" in attrs]
        previews = [attrs for tag, attrs in self.exercise_elements.elements if tag == "iframe" and "data-output" in attrs]
        self.assertEqual(len(run_buttons), 6)
        self.assertEqual(len(previews), 6)

    def test_playground_runner_is_loaded_on_both_pages(self):
        self.assertIn("playground.js", self.playground)
        self.assertIn("playground.js", self.exercises)

    def test_exercise_page_has_no_accidentally_appended_source(self):
        self.assertNotIn("open('docs/ejercicios-playground.md'", self.exercises)
        self.assertNotIn("contenido = '''", self.exercises)
        # Title appears in: main h2, left sidebar nav (2), right sidebar toc (2)
        self.assertEqual(self.exercises.count("Ejercicio 1: Saludo personalizado"), 5)

    def test_service_worker_is_registered_and_built(self):
        # El registro vive en service-worker-registration.js; el SW se publica en
        # site/sw.js desde javascripts/service-worker.js (fuente única).
        registration_script = (SITE / "javascripts" / "service-worker-registration.js").read_text(encoding="utf-8")
        self.assertIn("serviceWorker", registration_script)
        self.assertIn(".register(", registration_script)

        worker = (SITE / "sw.js").read_text(encoding="utf-8")
        self.assertIn("addEventListener('fetch'", worker)
        # Guardarraíles de seguridad del SW: no cachear terceros ni respuestas opacas.
        self.assertIn("response.type !== 'basic'", worker)

        self.assertTrue((SITE / "sw.js").is_file())
        self.assertIn("service-worker-registration.js", self.home)

    def test_pwa_metadata_present(self):
        # El plugin minify deja los atributos sin comillas: acceptamos ambos.
        self.assertRegex(self.home, r'rel="?manifest"?')
        self.assertIn("theme-color", self.home)
        self.assertTrue((SITE / "manifest.json").is_file())

    def test_third_party_scripts_never_loaded_eagerly(self):
        """Giscus y Google Analytics deben quedar detrás del consentimiento."""
        self.assertIn('data-md-component="consent"', self.home)
        # GA se incluye como plantilla, pero solo se ejecuta si hay consentimiento.
        self.assertIn("__consent", self.home)
        # Giscus no debe aparecer como <script src> en el HTML: se inyecta por JS.
        self.assertNotIn('<script src="https://giscus.app/client.js"', self.home)

    def test_external_links_are_hardened(self):
        """Ningún target=_blank del sitio compilado sin noopener."""
        import re

        offenders = []
        for html_file in SITE.rglob("*.html"):
            text = html_file.read_text(encoding="utf-8", errors="replace")
            for tag in re.findall(r"<a\b[^>]*>", text, re.IGNORECASE):
                if 'target="_blank"' not in tag and "target=_blank" not in tag:
                    continue
                if "noopener" in tag or "noreferrer" in tag:
                    continue
                offenders.append(f"{html_file.relative_to(SITE)}: {tag[:120]}")
        self.assertEqual(offenders, [], "Enlaces target=_blank sin noopener:\n" + "\n".join(offenders[:20]))

    def test_site_talks_to_its_own_proxy_not_to_apple(self):
        """El navegador no debe llamar a iTunes directamente: lo hace el Worker."""
        music = (SITE / "javascripts" / "music-search.js").read_text(encoding="utf-8")
        self.assertIn("/itunes-search", music)
        self.assertIn("/audio-proxy", music)
        self.assertNotIn("itunes.apple.com/search", music)

    def test_csp_allows_the_worker_and_nothing_extra(self):
        import json

        policy = json.loads((SITE / "_headers.json").read_text(encoding="utf-8"))
        csp = policy["headers"]["Content-Security-Policy"]
        self.assertIn("https://urukais-ai-proxy.urukaisk.workers.dev", csp)
        self.assertNotIn("https://itunes.apple.com", csp)

    def test_preview_robots_is_generated(self):
        robots = (SITE / "robots.txt").read_text(encoding="utf-8")
        if "Preview de Cloudflare Pages" in robots:
            self.assertIn("Disallow: /", robots)
        else:
            self.assertIn("Sitemap: https://libro.urukais.com/sitemap.xml", robots)

    def test_security_headers_are_generated(self):
        headers = SITE / "_headers"
        self.assertTrue(headers.is_file(), "Falta site/_headers (hook csp_headers.py)")
        content = headers.read_text(encoding="utf-8")
        self.assertIn("Content-Security-Policy", content)
        self.assertIn("Strict-Transport-Security", content)
        self.assertIn("X-Content-Type-Options: nosniff", content)
        csp = content.split("Content-Security-Policy:")[1].split("\n")[0]
        script_src = next((part for part in csp.split(";") if part.strip().startswith("script-src")), "")
        self.assertTrue(script_src, "La CSP no declara script-src")
        # script-src no puede relajarse con unsafe-inline ni unsafe-eval.
        self.assertNotIn("'unsafe-inline'", script_src)
        self.assertNotIn("'unsafe-eval'", script_src)
        # Debe apoyarse en hashes de los scripts inline.
        self.assertIn("sha256-", script_src)

    def test_no_dead_assets_referenced(self):
        """Un CSS/JS enlazado que no existe en site/ es un 404 garantizado.

        Se ignoran los bloques de código resaltados (span class=...): ahí hay
        ejemplos didácticos con rutas como styles.css que no son del sitio.
        """
        import re

        # Un recurso real llega con comillas o espacios alrededor; descartamos el
        # ruido de los resaltados de código (<span class=nb>) buscando solo
        # etiquetas link/script completas.
        tag_re = re.compile(
            r"<(?:link|script)\b[^>]*?(?:href|src)=[\"']?([^\"'\s>]+)[\"']?[^>]*>",
            re.IGNORECASE,
        )
        missing = []
        for html_file in SITE.rglob("*.html"):
            text = html_file.read_text(encoding="utf-8", errors="replace")
            # Recortamos los bloques de código para no analizar el resaltado.
            text = re.sub(r"<code[^>]*>.*?</code>", "", text, flags=re.DOTALL)
            for ref in tag_re.findall(text):
                if not ref.endswith((".css", ".js")):
                    continue
                if ref.startswith(("http://", "https://", "//", "data:", "mailto:")):
                    continue
                clean = ref.split("?")[0].split("#")[0]
                if not clean:
                    continue
                target = (SITE / clean.lstrip("/")) if clean.startswith("/") else (html_file.parent / clean)
                if not target.resolve().is_file():
                    missing.append(f"{html_file.relative_to(SITE)} -> {ref}")
        self.assertEqual(missing, [], "Recursos enlazados inexistentes:\n" + "\n".join(sorted(set(missing))[:20]))

    def test_code_fences_are_balanced(self):
        """Un fence sin cerrar convierte el resto de la página en un bloque de código."""
        import re

        broken = []
        for md_file in (ROOT / "docs").rglob("*.md"):
            inside = False
            fence_char = None
            for line in md_file.read_text(encoding="utf-8").splitlines():
                match = re.match(r"^\s*(```+|~~~+)", line)
                if not match:
                    continue
                if not inside:
                    inside, fence_char = True, match.group(1)[0]
                elif match.group(1)[0] == fence_char:
                    inside = False
            if inside:
                broken.append(str(md_file.relative_to(ROOT)))
        self.assertEqual(broken, [], "Bloques de código sin cerrar:\n" + "\n".join(broken))

    def test_no_escaped_code_fences(self):
        """El contenido no debe llevar backticks escapados (\`\`\`)."""
        offenders = []
        for md_file in (ROOT / "docs").rglob("*.md"):
            if "\\`" in md_file.read_text(encoding="utf-8"):
                offenders.append(str(md_file.relative_to(ROOT)))
        self.assertEqual(offenders, [], "Backticks escapados en:\n" + "\n".join(offenders))


if __name__ == "__main__":
    unittest.main()
