"""
hooks/copy_sw.py — Publica el Service Worker y avisa si hay copias divergentes.

Origen único de verdad:  javascripts/service-worker.js
Destinos en el sitio:    site/sw.js                 (registro de la PWA)
                         site/javascripts/service-worker.js  (compatibilidad)

Las copias antiguas que vivían dentro de docs/ (docs/sw.js y
docs/javascripts/service-worker.js) se eliminan para que MkDocs no vuelva a
publicar una versión obsoleta encima de esta.

También escribe site/version.json con la versión de caché del SW, útil para
comprobar en producción qué versión está sirviendo el sitio.
"""

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "javascripts" / "service-worker.js"

# Copias legadas dentro de docs/ que ya no deben publicarse.
LEGACY = [
    ROOT / "docs" / "sw.js",
    ROOT / "docs" / "javascripts" / "service-worker.js",
]

CACHE_VERSION_RE = re.compile(r"CACHE_VERSION\s*=\s*['\"]([^'\"]+)['\"]")


def _warn(message: str) -> None:
    print(f"[copy_sw] AVISO: {message}")


def on_post_build(config):
    site_dir = Path(config["site_dir"])

    if not SRC.is_file():
        print(f"[copy_sw] ERROR: no existe el origen {SRC}")
        return

    source_text = SRC.read_text(encoding="utf-8")

    for legacy in LEGACY:
        if legacy.is_file():
            _warn(f"eliminando copia legada {legacy.relative_to(ROOT)} (usa javascripts/service-worker.js)")
            legacy.unlink()

    # sw.js en la raíz: es lo que registra el cliente.
    dst_root = site_dir / "sw.js"
    shutil.copy2(SRC, dst_root)
    print(f"[copy_sw] Copiado a {dst_root}")

    # Copia en javascripts/ (algunos tests y enlaces apuntan aquí).
    dst_js = site_dir / "javascripts" / "service-worker.js"
    dst_js.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC, dst_js)
    print(f"[copy_sw] Copiado a {dst_js}")

    # version.json: identifica qué versión de caché está activa.
    match = CACHE_VERSION_RE.search(source_text)
    version = match.group(1) if match else "desconocida"
    (site_dir / "version.json").write_text(
        json.dumps({"service_worker_cache": version}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
