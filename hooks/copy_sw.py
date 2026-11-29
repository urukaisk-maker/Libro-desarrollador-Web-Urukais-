"""
hooks/copy_sw.py
Publica el Service Worker en el sitio generado.

Fuente única de verdad: docs/sw.js

  site/sw.js                       -> el que registra el navegador
  site/javascripts/service-worker.js -> copia accesible desde javascripts/

Así el Service Worker sigue la misma convención de rutas relativas que el
resto del sitio (funciona igual en la raíz del dominio y en un subdirectorio).
"""
import shutil
from pathlib import Path


def on_post_build(config):
    site_dir = Path(config["site_dir"])
    src = Path(config["docs_dir"]).resolve() / "sw.js"

    if not src.is_file():
        print(f"[copy_sw] ERROR: no se encuentra el origen en {src}")
        return

    dst_root = site_dir / "sw.js"
    shutil.copy2(src, dst_root)
    print(f"[copy_sw] Copiado a {dst_root}")

    dst_js = site_dir / "javascripts" / "service-worker.js"
    dst_js.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst_js)
    print(f"[copy_sw] Copiado a {dst_js}")
