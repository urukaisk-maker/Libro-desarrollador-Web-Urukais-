"""
hooks/glightbox_defer.py
Añade defer al <script> de glightbox DESPUÉS de todos los plugins (minify incluido).
Usa on_post_build para tocar los HTML ya minificados.
"""
import re
from pathlib import Path


def on_post_build(config):
    """Añade `defer` al <script> de GLightbox en todas las páginas generadas."""
    site_dir = Path(config["site_dir"])

    pattern = re.compile(
        r'<script\b([^>]*\bsrc\s*=\s*["\']?[^"\'\s>]*glightbox[^"\'\s>]*["\']?[^>]*)>',
        re.IGNORECASE,
    )

    def add_defer(match):
        attrs = match.group(1)
        if re.search(r'\bdefer\b', attrs, re.IGNORECASE):
            return match.group(0)
        return f'<script defer{attrs}>'

    modified = 0
    for html_file in site_dir.rglob("*.html"):
        try:
            text = html_file.read_text(encoding="utf-8")
            new_text = pattern.sub(add_defer, text)
            if new_text != text:
                html_file.write_text(new_text, encoding="utf-8")
                modified += 1
        except (OSError, UnicodeDecodeError) as exc:
            print(f"[glightbox_defer] Aviso: {html_file}: {exc}")

    if modified:
        print(f"[glightbox_defer] defer añadido en {modified} archivos HTML")