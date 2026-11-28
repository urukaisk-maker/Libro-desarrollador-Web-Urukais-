"""
hooks/copy_js.py — Publica los scripts de nivel de sitio.

Cada año, el JS del sitio se editaba en dos sitios a la vez (`javascripts/` y
`docs/javascripts/`) y las versiones acababan divergiendo (el modo oscuro
funcionaba en un fichero y no en el otro). Este hook fija una sola fuente:

    javascripts/*.js   (fuente única, fuera de docs/)
        ↓  on_post_build
    site/javascripts/*.js

`docs/javascripts/` queda solo para ficheros que se enlazan **desde una página
concreta** con <script> (quiz, logros, música, registro del SW), porque MkDocs
ya los copia tal cual al sitio.
"""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "javascripts"

# Ficheros que ya publica otro hook y no deben copiarse dos veces.
EXCLUDE = {"service-worker.js"}


def on_post_build(config):
    site_dir = Path(config["site_dir"])
    dst_dir = site_dir / "javascripts"
    dst_dir.mkdir(parents=True, exist_ok=True)

    copiados = []
    for src in sorted(SRC_DIR.glob("*.js")):
        if src.name in EXCLUDE:
            continue
        shutil.copy2(src, dst_dir / src.name)
        copiados.append(src.name)

    if copiados:
        print(f"[copy_js] Publicados en site/javascripts: {', '.join(copiados)}")
