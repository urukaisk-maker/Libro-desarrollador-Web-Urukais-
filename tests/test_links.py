"""
tests/test_links.py
Comprueba que todos los enlaces y recursos internos del sitio generado existen.

Se ejecuta DESPUÉS de `mkdocs build` (ver .github/workflows/ci.yml).

Excluye el contenido dentro de <pre>, <code> y <textarea>: esos fragmentos son
ejemplos de código (rutas como "styles.css" o "app.js") y no recursos reales.
"""

import json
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

    def test_jsonld_valido(self):
        """Los datos estructurados tienen que ser JSON parseable.

        El HTML del sitio sale minificado (`<script type=application/ld+json>`
        sin comillas), así que la búsqueda no puede exigir comillas: en la
        primera versión de esta comprobación no encontraba ni un bloque.
        """
        if not SITE.is_dir():
            self.skipTest("Sin site/")
        patron = re.compile(r"<script type=application/ld\+json>(.*?)</script>", re.S)
        fallos = []
        for pagina in sorted(SITE.rglob("*.html")):
            for bloque in patron.findall(pagina.read_text(encoding="utf-8", errors="ignore")):
                try:
                    json.loads(bloque)
                except json.JSONDecodeError as error:
                    fallos.append(f"{pagina.relative_to(SITE)}: {error}")
        self.assertEqual(fallos, [], "JSON-LD inválido: " + "; ".join(fallos[:3]))

    def test_portada_tiene_datos_de_libro(self):
        """Sin schema.org, Google trata el libro como una web cualquiera."""
        if not SITE.is_dir():
            self.skipTest("Sin site/")
        portada = (SITE / "index.html").read_text(encoding="utf-8", errors="ignore")
        self.assertIn('"@type": "Book"', portada.replace('"@type":"', '"@type": "'))
        self.assertIn("BreadcrumbList", portada)


class DonacionesTests(unittest.TestCase):
    """La página de apoyo solo puede ofrecer un pago que existe y funciona.

    Durante meses enlazó a buymeacoffee.com/urukais, que devuelve 404, y además
    prometía cuotas mensuales en Substack que no existen. Una página que pide
    dinero y no lo puede cobrar es peor que una que no pide nada.

    Ahora sí hay pasarela real: Buy Me a Coffee con el usuario `urukaisky`.
    La prueba comprueba que el enlace correcto esté presente y que no quede
    ningún otro enlace de pago muerto.
    """

    def setUp(self):
        self.apoya = (Path(__file__).resolve().parents[1] / "docs" / "apoya.md").read_text(
            encoding="utf-8"
        )

    def test_la_pasarela_es_la_real(self):
        self.assertIn("buymeacoffee.com/urukaisky", self.apoya)

    def test_no_hay_otra_pasarela_muerta(self):
        # `buymeacoffee.com/urukaisky` contiene `buymeacoffee.com/urukais` como
        # subcadena: hay que asegurar que no quede el enlace viejo (404).
        self.assertNotRegex(self.apoya, r"buymeacoffee\.com/urukais(?!ky)")
        self.assertNotIn("paypal.me", self.apoya.lower())
        self.assertNotIn("ko-fi", self.apoya.lower())

    def test_no_promete_precios_ni_cuotas(self):
        for promesa in ("3 € —", "5 € —", "15 € —", "3 €/mes", "10 €/mes", "25 €/mes"):
            with self.subTest(promesa=promesa):
                self.assertNotIn(
                    promesa,
                    self.apoya,
                    f"Cobrar «{promesa}» sin pasarela de pago es prometer lo que no se puede cumplir",
                )

    def test_la_tabla_de_transparencia_dice_que_hoy_no_entra_dinero(self):
        self.assertIn("Hoy no entra dinero por esta página", self.apoya)

    def test_el_portfolio_es_el_que_tiene_fichas(self):
        """El pie y la página de autor enlazaban a una web de plantilla.

        `silly-boba-dc057e.netlify.app` sigue publicada pero conserva los textos
        de relleno de la plantilla («clonados con el mismo nombre», servicios
        «placeholder»). El portfolio real, con ficha por proyecto, es el de
        Vercel. Un enlace de identidad a una web a medio hacer resta más de lo
        que suma.
        """
        raiz = Path(__file__).resolve().parents[1]
        for rel in ("docs/autor.md", "overrides/partials/footer.html", "mkdocs.yml"):
            with self.subTest(fichero=rel):
                texto = (raiz / rel).read_text(encoding="utf-8")
                self.assertNotIn(
                    "silly-boba-dc057e",
                    texto,
                    f"{rel} enlaza al portfolio de plantilla",
                )

    def test_los_enlaces_de_identidad_son_los_reales(self):
        """Los enlaces que dicen «esto es mi canal» tienen que serlo.

        Encontrados en una pasada: un enlace rotulado `urukais.com` que apuntaba
        al portfolio de Vercel, y un canal de YouTube `@urukaisk` que no existe
        (el real es el de la cuenta, con su ID de canal). Un enlace de identidad
        roto es de los peores: el lector no puede comprobar si el fallo es suyo.
        """
        docs = Path(__file__).resolve().parents[1] / "docs"
        agenda = (docs / "agenda.md").read_text(encoding="utf-8")
        portada = (docs / "index.md").read_text(encoding="utf-8")

        self.assertNotIn("youtube.com/@urukaisk", agenda, "Ese canal no existe")
        self.assertIn("youtube.com/channel/UCt8Wwz9KOwsq5VN-q2MnSWg", agenda)

        self.assertNotIn(
            "[urukais.com](https://urukais-portafolio",
            portada,
            "El texto dice urukais.com pero el enlace va al portfolio",
        )

    def test_el_camino_alternativo_es_el_correo(self):
        self.assertIn("mailto:urukaisk@gmail.com", self.apoya)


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


class ServiciosExternosTests(unittest.TestCase):
    """Tropiezos ya conocidos: no repetirlos.

    El 29/11/2026 la página de música y el botón «Explícame» de los capítulos
    llamaban a un proxy de Cloudflare que ya no existe. El usuario solo veía
    "Error" y no había forma de saber por qué.
    """

    MUERTOS = ("urukais-ai-proxy.urukaisk.workers.dev",)

    def test_sin_endpoints_muertos_en_codigo_activo(self):
        offenders = []
        for fichero in list((SITE.parent / "docs").rglob("*.js")):
            for numero, linea in enumerate(fichero.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                limpia = linea.strip()
                if limpia.startswith(("//", "*", "/*")):
                    continue
                for muerto in self.MUERTOS:
                    if muerto in limpia and not limpia.startswith(("var AI_URL", "const ", "let ")):
                        offenders.append(f"{fichero.name}:{numero}")
        self.assertEqual(offenders, [], "Endpoint muerto en código activo: " + ", ".join(offenders))

    def test_music_search_esta_cargado(self):
        """Estaba escrito pero no registrado en mkdocs.yml: nadie lo ejecutaba."""
        config = (SITE.parent / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertIn("javascripts/music-search.js", config)

    def test_el_buscador_tiene_estilos(self):
        """Sin CSS el reproductor salía como HTML crudo."""
        css = (SITE.parent / "docs" / "assets" / "css" / "custom.css").read_text(encoding="utf-8")
        for clase in (".music-player {", ".music-result", ".music-search-input", ".music-estado"):
            self.assertIn(clase, css, f"Falta el estilo {clase}")


class MarkdownTests(unittest.TestCase):
    """Fallos de formato que MkDocs no considera error y publica tal cual."""

    def test_bloques_de_codigo_cerrados(self):
        """Un fence sin cerrar publica el ``` y todo lo siguiente como texto.

        Pasó en `diario.md`: la entrada terminaba con un `<script>` suelto y un
        literal "```html" visible en la página.
        """
        offenders = []
        for md in sorted((SITE.parent / "docs").rglob("*.md")):
            abierto = 0
            for linea in md.read_text(encoding="utf-8", errors="ignore").splitlines():
                sangria = len(linea) - len(linea.lstrip())
                if sangria >= 4:
                    continue  # dentro de una admonición o de una lista no abre bloque
                golpe = linea.strip()
                if not golpe.startswith("```"):
                    continue
                largo = len(golpe) - len(golpe.lstrip("`"))
                if not abierto:
                    abierto = largo
                elif largo >= abierto:
                    abierto = 0
            if abierto:
                offenders.append(str(md.relative_to(SITE.parent)))
        self.assertEqual(offenders, [], "Bloque de código sin cerrar: " + ", ".join(offenders))

    def test_sin_fences_visibles_en_el_html(self):
        """Si el HTML contiene ```, es que se publicó como texto."""
        if not SITE.is_dir():
            self.skipTest("Sin site/")
        offenders = []
        for pagina in SITE.rglob("*.html"):
            html = pagina.read_text(encoding="utf-8", errors="ignore")
            # Una mención dentro de <code>```js</code> es legítima: se está
            # hablando de la convención. Lo que no vale es el fence suelto.
            if "```" in re.sub(r"<code>.*?</code>", "", html, flags=re.S):
                offenders.append(str(pagina.relative_to(SITE)))
        self.assertEqual(offenders, [], "Fence publicado como texto: " + ", ".join(offenders[:5]))
