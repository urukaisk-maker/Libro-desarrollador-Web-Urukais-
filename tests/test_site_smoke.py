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
        """El SW publicado en javascripts/ es el SW real; el registro va en su propio fichero."""
        sw = (SITE / "javascripts" / "service-worker.js").read_text(encoding="utf-8")
        self.assertIn("self.addEventListener('fetch'", sw)
        self.assertIn("self.addEventListener('install'", sw)
        self.assertTrue((SITE / "sw.js").is_file())

        registration = (SITE / "javascripts" / "service-worker-registration.js").read_text(
            encoding="utf-8"
        )
        self.assertIn("navigator.serviceWorker.register", registration)
        self.assertIn("service-worker-registration.js", self.home)

    def test_service_worker_uses_relative_urls(self):
        """El SW debe funcionar igual en la raíz del dominio y en un subdirectorio."""
        sw = (SITE / "sw.js").read_text(encoding="utf-8")
        self.assertNotRegex(
            sw,
            r"['\"]/(?:assets|index\.html|manifest\.json)[^'\"]*['\"]",
            "El Service Worker usa rutas absolutas; deberían ser relativas (./...).",
        )

    def test_404_page_is_not_empty(self):
        page = (SITE / "404.html").read_text(encoding="utf-8")
        self.assertIn("Página no encontrada", page)
        self.assertIn("Volver al inicio", page)


if __name__ == "__main__":
    unittest.main()
