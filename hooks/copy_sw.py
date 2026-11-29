"""
hooks/copy_sw.py
Publica el Service Worker en el sitio generado.

Fuente única de verdad: docs/sw.js

  site/sw.js                       -> el que registra el navegador
  site/javascripts/service-worker.js -> copia accesible desde javascripts/

Así el Service Worker sigue la misma convención de rutas relativas que el
resto del sitio (funciona igual en la raíz del dominio y en un subdirectorio).

Además sustituye el marcador `__HUELLA_ASSETS__` del CACHE_NAME por un hash
del contenido de los assets desplegados. Con `navigation.instant`, Material
pide el HTML por fetch y reemplaza el <body> sin recargar la página, y los
assets se sirven con Stale While Revalidate: si el nombre de la caché no
cambia, el visitante se queda con el CSS viejo y el HTML nuevo (le pasó al
formulario de contacto). La huella hace que el nombre cambie solo cuando
cambia algún asset, sin que nadie tenga que acordarse de subir un número.
"""
import hashlib
from pathlib import Path

MARCADOR = "__HUELLA_ASSETS__"

# Todo lo que el SW precarga y puede quedar desfasado respecto al HTML.
ASSETS = (
    "assets/css/custom.css",
    "assets/css/share.css",
    "assets/css/efectos.css",
    "assets/css/certificado.css",
    "assets/js/certificado.js",
    "assets/js/share.js",
    "assets/js/copiar-enlace.js",
    "assets/logo.svg",
    "assets/favicon.svg",
    "manifest.json",
)


def _huella(site_dir: Path) -> str:
    """Hash corto del contenido de los assets ya construidos."""
    h = hashlib.sha256()
    encontrados = 0
    for rel in ASSETS:
        ficha = site_dir / rel
        if ficha.is_file():
            encontrados += 1
            h.update(rel.encode("utf-8"))
            h.update(ficha.read_bytes())
    # Si un asset desaparece, la huella cambia igualmente.
    h.update(f"|{encontrados}/{len(ASSETS)}".encode("utf-8"))
    return h.hexdigest()[:12]


def on_post_build(config):
    site_dir = Path(config["site_dir"])
    src = Path(config["docs_dir"]).resolve() / "sw.js"

    if not src.is_file():
        print(f"[copy_sw] ERROR: no se encuentra el origen en {src}")
        return

    contenido = src.read_text(encoding="utf-8")
    if MARCADOR in contenido:
        contenido = contenido.replace(MARCADOR, _huella(site_dir))
    else:
        # Si alguien borra el marcador, el build tiene que decirlo, no callarse.
        print(f"[copy_sw] AVISO: {src.name} no contiene el marcador {MARCADOR}")

    dst_root = site_dir / "sw.js"
    dst_root.write_text(contenido, encoding="utf-8")
    print(f"[copy_sw] Copiado a {dst_root}")

    dst_js = site_dir / "javascripts" / "service-worker.js"
    dst_js.parent.mkdir(parents=True, exist_ok=True)
    dst_js.write_text(contenido, encoding="utf-8")
    print(f"[copy_sw] Copiado a {dst_js}")
