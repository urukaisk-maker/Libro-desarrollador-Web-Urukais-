"""
hooks/glightbox_defer.py
Añade defer al <script> de glightbox que mkdocs-glightbox inyecta sin defer.
"""
import re
from pathlib import Path


def on_post_page(output, page, config):
    """
    Añade defer al <script src="...glightbox...js"> si no lo tiene.
    """
    # Capturar cualquier <script src="...glightbox..."> sin defer
    pattern = re.compile(
        r'<script\s+src=(["\'])([^"\']*glightbox[^"\']*\.js)\1(?![^>]*\bdefer\b)',
        re.IGNORECASE
    )

    def add_defer(match):
        quote = match.group(1)
        src = match.group(2)
        return f'<script defer src={quote}{src}{quote}'

    new_output = pattern.sub(add_defer, output)
    return new_output