"""
tests/test_links.py
Comprueba que todos los enlaces y recursos internos del sitio generado existen.

Se ejecuta DESPUÉS de `mkdocs build` (ver .github/workflows/ci.yml).

Excluye el contenido dentro de <pre>, <code> y <textarea>: esos fragmentos son
ejemplos de código (rutas como "styles.css" o "app.js") y no recursos reales.
"""

import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlparse
SITE = Path(__file__).resolve().parents[1] / "site"

SKIP_PREFIXES = ("http://", "https://", "mailto:", "tel:", "data:", "javascript:", "#", "//")
CODE_BLOCKS = re.compile(r"<(pre|code|textarea)\b.*?</\1>", re.S | re.I)
ATTR = re.compile(r'(?:href|src)\s*=\s*["\']([^"\']+)["\']', re.I)


def _resolve(page: Path, target: str) -> bool:
    path = unquote(urlparse(target).path)
    if not path:
        return True
    base = SITE if path.startswith("/") else page.parent
    dest = (base / path.lstrip("/")).resolve()
    if dest.is_dir():
        return (dest / "index.html").is_file()
    if dest.suffix == "":
        return dest.with_suffix(".html").is_file() or (dest / "index.html").is_file()
    return dest.is_file()


class InternalLinksTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not SITE.is_dir():
            raise unittest.SkipTest("No hay site/; ejecuta `mkdocs build` antes.")

    def test_no_broken_internal_links(self):
        broken = []
        for page in SITE.rglob("*.html"):
            html = CODE_BLOCKS.sub("", page.read_text(encoding="utf-8", errors="ignore"))
            for target in ATTR.findall(html):
                if target.startswith(SKIP_PREFIXES):
                    continue
                if not _resolve(page, target):
                    broken.append(f"{page.relative_to(SITE)} -> {target}")
        self.assertEqual(broken, [], "Enlaces internos roto(s):\n" + "\n".join(sorted(set(broken))))

    def test_no_leftover_escaped_markup(self):
        """El doble escapado (\\", \\`) rompía tablas, avisos y bloques de código.

        Se excluye el código en línea y los bloques de código: ahí las secuencias
        pueden aparecer a propósito (p. ej. documentando el propio fallo). El
        control del código fuente lo hace `scripts/corregir-escapado.py --check`.
        """
        offenders = []
        for page in SITE.rglob("*.html"):
            html = CODE_BLOCKS.sub("", page.read_text(encoding="utf-8", errors="ignore"))
            if '\\"' in html or "\\`" in html or "\\x27" in html:
                offenders.append(str(page.relative_to(SITE)))
        self.assertEqual(offenders, [], "Escapado sin reparar en: " + ", ".join(offenders))


if __name__ == "__main__":
    unittest.main()


class AnclasTests(unittest.TestCase):
    """Comprueba que los enlaces con fragmento (#ancla) apuntan a algo real."""

    @classmethod
    def setUpClass(cls):
        if not SITE.is_dir():
            raise unittest.SkipTest("No hay site/; ejecuta `mkdocs build` antes.")

    def test_no_broken_anchors(self):
        roto = []
        for page in SITE.rglob("*.html"):
            html = CODE_BLOCKS.sub("", page.read_text(encoding="utf-8", errors="ignore"))
            ids = set(re.findall(r'id\s*=\s*["\']?([^\s"\'>]+)', page.read_text(errors="ignore")))
            for m in re.finditer(r'href\s*=\s*["\']([^"\']*#[^"\']+)["\']', html):
                u = m.group(1)
                if u.startswith(("http", "mailto:", "//")):
                    continue
                path, _, frag = u.partition("#")
                if not frag:
                    continue
                destino = page
                if path:
                    dest = (SITE / path.lstrip("/")) if path.startswith("/") else (page.parent / path).resolve()
                    if dest.is_dir():
                        dest = dest / "index.html"
                    elif dest.suffix == "":
                        dest = dest.with_suffix(".html")
                    if not dest.exists():
                        continue  # ya lo cubre test_no_broken_internal_links
                    destino = dest
                    ids = set(re.findall(r'id\s*=\s*["\']?([^\s"\'>]+)', destino.read_text(errors="ignore")))
                if unquote(frag) not in ids:
                    roto.append(f"{page.relative_to(SITE)} → {u}")
        self.assertEqual(roto, [], "Anclas rotas:\n" + "\n".join(sorted(set(roto))[:20]))

    def test_print_page_has_no_corrupted_tags(self):
        """mkdocs-print-site-plugin genera `<h2 i<page_key>-d=...>` con ids de 1 letra."""
        page = (SITE / "print_page" / "index.html").read_text(encoding="utf-8", errors="ignore")
        corruptos = re.findall(r'<[a-z0-9]+ i[a-z][a-z0-9-]{3,}="', page)
        self.assertEqual(corruptos, [], f"Etiquetas con el atributo `id` corrupto: {corruptos[:3]}")

    def test_no_python_source_dumped_in_pages(self):
        """No debe quedar código generador (open(...).write(contenido)) en el contenido."""
        offenders = []
        for md in (SITE.parent / "docs").rglob("*.md"):
            txt = md.read_text(encoding="utf-8", errors="ignore")
            # Solo es un fallo si el fichero TERMINA con el script
            # (el changelog lo menciona en prosa, no lo pega).
            if txt.rstrip().endswith(chr(34)):  # script pegado: termina en comilla
                offenders.append(str(md.relative_to(SITE.parent)))
        self.assertEqual(offenders, [], "Código Python pegado en: " + ", ".join(offenders))
