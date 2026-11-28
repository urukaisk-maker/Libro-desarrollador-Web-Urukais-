"""
hooks/csp_headers.py — Genera cabeceras de seguridad para el sitio compilado.

Qué hace
--------
Después de compilar (`mkdocs build`) recorre el HTML final, calcula el hash
SHA-256 de cada `<script>` inline y escribe:

    site/_headers        -> cabeceras en formato Netlify / Cloudflare Pages
    site/_headers.txt    -> mismas cabeceras en texto plano legible

Así la `Content-Security-Policy` puede usar hashes (`'sha256-...'`) en lugar de
`'unsafe-inline'`, que es lo que de verdad protege frente a XSS.

Por qué hashes y no nonces
--------------------------
El sitio es 100 % estático y se sirve por GitHub Pages, que no permite inyectar
un nonce distinto en cada respuesta. Los hashes se calculan sobre el contenido
real del HTML compilado, así que siguen siendo válidos aunque el plugin
`minify` acorte el código.

Importante sobre GitHub Pages
-----------------------------
GitHub Pages NO permite configurar cabeceras HTTP. Este fichero está pensado
para que, si algún día el sitio se sirve con Netlify, Cloudflare Pages, Caddy o
Nginx, las cabeceras funcionen sin tocar nada. Mientras tanto sirve como
documentación viva y como fuente de verdad para `scripts/security-audit.py`.

Uso desde línea de comandos (sin compilar):
    python hooks/csp_headers.py site
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Orígenes externos que el sitio necesita de verdad.
# Cada entrada está justificada: si añades uno nuevo, documenta por qué.
# ---------------------------------------------------------------------------
EXTERNAL = {
    # El proxy propio: Worker de Cloudflare (¿fichero aparte? sí: workers/).
    # Si algún día el sitio se sirve desde un único dominio con /api, cambia
    # estas entradas por "'self'".
    "proxy_worker": ["https://urukais-ai-proxy.urukaisk.workers.dev"],
    # Tipografías (Google Fonts)
    "style_fonts": ["https://fonts.googleapis.com"],
    "font_fonts": ["https://fonts.gstatic.com"],
    # Comentarios (Giscus) -> script + iframe
    "script_giscus": ["https://giscus.app"],
    "frame_giscus": ["https://giscus.app"],
    # Buscador de música: API de iTunes + proxy propio en Cloudflare Workers
    # Ya no se llama a iTunes directamente: el Worker hace de intermediario,
    # añade caché y reduce la respuesta. Menos terceros desde el navegador.
    "connect_api": ["https://urukais-ai-proxy.urukaisk.workers.dev"],
    "media_api": ["https://urukais-ai-proxy.urukaisk.workers.dev"],
    "img_api": ["https://*.mzstatic.com"],  # carátulas de iTunes (las sirve Apple, no el Worker)
    # Google Analytics 4
    "script_ga": ["https://www.googletagmanager.com"],
    "connect_ga": [
        "https://www.google-analytics.com",
        "https://*.google-analytics.com",
        "https://*.analytics.google.com",
        "https://www.googletagmanager.com",
    ],
    "img_ga": ["https://*.google-analytics.com", "https://www.googletagmanager.com"],
    # Formularios externos (Formspree) y vídeos incrustados, si se usan
    "form_action": ["https://formspree.io"],
    "frame_video": ["https://www.youtube-nocookie.com", "https://www.youtube.com"],
}

# Tipos de script que SÍ se ejecutan (y por tanto necesitan hash).
EXECUTABLE_SCRIPT_TYPES = {"", "module", "text/javascript", "application/javascript"}

SCRIPT_TAG_RE = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.IGNORECASE | re.DOTALL)
TYPE_ATTR_RE = re.compile(r'\btype\s*=\s*["\']?([^"\'\s>]+)', re.IGNORECASE)
SRC_ATTR_RE = re.compile(r"\bsrc\s*=", re.IGNORECASE)


def _sha256_b64(text: str) -> str:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    return "sha256-" + base64.b64encode(digest).decode("ascii")


def collect_script_hashes(site_dir: Path) -> list[str]:
    """Devuelve los hashes únicos de todos los scripts inline ejecutables."""
    hashes: set[str] = set()
    for html in site_dir.rglob("*.html"):
        try:
            content = html.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for attrs, body in SCRIPT_TAG_RE.findall(content):
            if SRC_ATTR_RE.search(attrs):
                continue
            type_match = TYPE_ATTR_RE.search(attrs)
            script_type = type_match.group(1).lower() if type_match else ""
            # Los scripts no ejecutables (JSON-LD, plantillas) no llevan hash.
            if script_type not in EXECUTABLE_SCRIPT_TYPES:
                continue
            if not body.strip():
                continue
            hashes.add(_sha256_b64(body))
    return sorted(hashes)


def build_policy(script_hashes: list[str]) -> str:
    """Construye la directiva Content-Security-Policy."""
    script_src = ["'self'", *script_hashes]
    script_src += EXTERNAL["script_giscus"] + EXTERNAL["script_ga"]

    directives = [
        "default-src 'self'",
        "base-uri 'self'",
        "object-src 'none'",
        f"script-src {' '.join(dict.fromkeys(script_src))}",
        # Los estilos inline son necesarios para el tema y los widgets; el riesgo
        # de XSS por CSS es mucho menor que por JavaScript.
        "style-src 'self' 'unsafe-inline' " + " ".join(EXTERNAL["style_fonts"]),
        "font-src 'self' " + " ".join(EXTERNAL["font_fonts"]),
        "img-src 'self' data: " + " ".join(EXTERNAL["img_api"] + EXTERNAL["img_ga"]),
        "media-src 'self' blob: " + " ".join(EXTERNAL["media_api"]),
        "connect-src 'self' " + " ".join(EXTERNAL["connect_api"] + EXTERNAL["connect_ga"]),
        "frame-src 'self' " + " ".join(dict.fromkeys(EXTERNAL["frame_giscus"] + EXTERNAL["frame_video"])),
        "worker-src 'self' blob:",
        "manifest-src 'self'",
        "form-action 'self' " + " ".join(EXTERNAL["form_action"]),
        "frame-ancestors 'self'",
        "upgrade-insecure-requests",
    ]
    return "; ".join(directives)


def other_headers() -> dict[str, str]:
    """Cabeceras complementarias recomendadas."""
    return {
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "X-Frame-Options": "SAMEORIGIN",
        # El filtro XSS de los navegadores antiguos provoca más problemas que
        # soluciona: la protección real es la CSP de arriba.
        "X-XSS-Protection": "0",
        "Cross-Origin-Opener-Policy": "same-origin-allow-popups",
        "Cross-Origin-Resource-Policy": "same-origin",
        "Permissions-Policy": (
            "accelerometer=(), autoplay=(self), camera=(), display-capture=(), "
            "geolocation=(), gyroscope=(), microphone=(), payment=(), usb=()"
        ),
    }


def render_netlify(policy: str, headers: dict[str, str]) -> str:
    lines = ["/*"]
    lines.append(f"  Content-Security-Policy: {policy}")
    for name, value in headers.items():
        lines.append(f"  {name}: {value}")
    # Los assets con hash son inmutables: se pueden cachear mucho tiempo.
    lines += [
        "",
        "/assets/*",
        "  Cache-Control: public, max-age=31536000, immutable",
        "",
        "/*.html",
        "  Cache-Control: public, max-age=3600, must-revalidate",
        "",
    ]
    return "\n".join(lines)


# Cloudflare Pages: cada línea de _headers admite como máximo 2.000 caracteres.
# https://developers.cloudflare.com/pages/platform/limits/
MAX_HEADER_LINE = 2000


def write_outputs(site_dir: Path, policy: str, headers: dict[str, str], hashes: list[str]) -> None:
    site_dir.mkdir(parents=True, exist_ok=True)
    (site_dir / "_headers").write_text(render_netlify(policy, headers), encoding="utf-8")

    report = {
        "generated_by": "hooks/csp_headers.py",
        "inline_script_hashes": len(hashes),
        "headers": {"Content-Security-Policy": policy, **headers},
    }
    serialized = json.dumps(report, ensure_ascii=False, indent=2)
    (site_dir / "_headers.json").write_text(serialized, encoding="utf-8")

    # Copia versionada: la auditoría y las revisiones la leen sin compilar nada.
    repo_security_dir = Path(__file__).resolve().parents[1] / "security"
    repo_security_dir.mkdir(exist_ok=True)
    (repo_security_dir / "headers.json").write_text(serialized, encoding="utf-8")

    # Aviso temprano si la CSP se acerca al límite de Cloudflare Pages.
    csp_line = f"  Content-Security-Policy: {policy}"
    if len(csp_line) > MAX_HEADER_LINE:
        print(
            f"[csp_headers] ERROR: la CSP ocupa {len(csp_line)} caracteres y Cloudflare Pages "
            f"admite {MAX_HEADER_LINE} por línea. Acórtala (ver hooks/csp_headers.py)."
        )
    elif len(csp_line) > MAX_HEADER_LINE * 0.9:
        print(
            f"[csp_headers] AVISO: la CSP ocupa {len(csp_line)}/{MAX_HEADER_LINE} caracteres; "
            "queda poco margen en Cloudflare Pages."
        )


def write_preview_robots(site_dir: Path, site_url: str, is_preview: bool) -> None:
    """
    Las URLs de preview (*.pages.dev) no deben indexarse: competirían con el
    dominio real en Google y son entornos de prueba.

    · Si la build es del dominio real  -> robots.txt normal (Allow: /).
    · Si es una preview/hosting alternativo -> Disallow: /.
    """
    robots = site_dir / "robots.txt"
    base = (site_url or "https://libro.urukais.com").rstrip("/")
    if is_preview:
        robots.write_text(
            "# Preview de Cloudflare Pages: no indexar. Dominio real: "
            + base
            + "\nUser-agent: *\nDisallow: /\n",
            encoding="utf-8",
        )
        print("[csp_headers] robots.txt de preview escrito (Disallow: /)")
        return
    robots.write_text(
        "User-agent: *\nAllow: /\n\nSitemap: " + base + "/sitemap.xml\n",
        encoding="utf-8",
    )


def generate(site_dir: Path) -> tuple[str, list[str]]:
    hashes = collect_script_hashes(site_dir)
    policy = build_policy(hashes)
    write_outputs(site_dir, policy, other_headers(), hashes)
    return policy, hashes


def on_post_build(config):
    """Hook de MkDocs: se ejecuta al terminar de compilar el sitio."""
    site_dir = Path(config["site_dir"])
    policy, hashes = generate(site_dir)
    # CF_PAGES_BRANCH es la variable que define Cloudflare Pages: si la rama no
    # es la de producción, estamos ante una preview.
    is_preview = bool(os.environ.get("CF_PAGES_URL")) and not (
        os.environ.get("CF_PAGES_BRANCH", "").lower() in {"master", "main"}
    )
    write_preview_robots(site_dir, config.get("site_url", ""), is_preview)
    print(
        f"[csp_headers] CSP generada con {len(hashes)} hashes de scripts inline "
        f"-> {site_dir / '_headers'}"
    )


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "site")
    if not target.is_dir():
        print(f"[csp_headers] ERROR: no existe el directorio {target}. Ejecuta 'mkdocs build' antes.")
        sys.exit(1)
    p, h = generate(target)
    print(f"[csp_headers] {len(h)} hashes -> {target / '_headers'}")
    print(p[:400] + ("…" if len(p) > 400 else ""))
