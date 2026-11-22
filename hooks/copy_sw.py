"""
hooks/copy_sw.py
Copia el Service Worker a la raíz del sitio (sw.js) y a javascripts/
para que el test de smoke pueda encontrarlo.
"""
import shutil
from pathlib import Path


def on_post_build(config):
    site_dir = Path(config["site_dir"])
    src = Path(__file__).resolve().parents[1] / "javascripts" / "service-worker.js"

    if not src.is_file():
        print(f"[copy_sw] ERROR: source not found at {src}")
        return

    # Copy to site root as sw.js (for PWA registration)
    dst_root = site_dir / "sw.js"
    shutil.copy2(src, dst_root)
    print(f"[copy_sw] Copied to {dst_root}")

    # Copy to javascripts/ (for test expectations)
    dst_js = site_dir / "javascripts" / "service-worker.js"
    dst_js.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst_js)
    print(f"[copy_sw] Copied to {dst_js}")