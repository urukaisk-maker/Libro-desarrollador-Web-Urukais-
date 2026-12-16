"""Comprueba que la portada de urukais.com sigue cumpliendo el trato.

Esa página no se sirve desde este repositorio: `deploy/urukais.com/index.html`
se publica en urukaisk-maker.github.io (GitHub Pages, `CNAME urukais.com`).
Por eso nadie la mira al hacer un PR, y por eso acaba teniendo cosas que se
acordaron no tener.

Lo acordado para urukais.com: español, sin CSS ni JS locales, sin cookies de
terceros y sin analítica. Las dos fotografías salieron del HTML el 4 de
diciembre de 2026: en base64 eran 79,6 de los 99 KiB comprimidos que el
navegador tenía que bajar antes de pintar nada. Y que el navegador pueda
leerla entera: el 2 de diciembre de 2026 salió en blanco en todos los
dispositivos mientras `curl` devolvía 200 y el HTML completo.
"""

from __future__ import annotations

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
PORTADA = RAIZ / "deploy" / "urukais.com" / "index.html"


class PortadaUrukaisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = PORTADA.read_text(encoding="utf-8")

    def test_no_depende_de_css_ni_js_locales(self):
        """Sin ficheros propios de CSS o JS: si los hubiera, un fichero sería mentira.

        El retrato se sirve junto a la portada y la ilustración desde el libro;
        ninguna va incrustada en el HTML.
        """
        self.assertTrue(PORTADA.exists(), "falta deploy/urukais.com/index.html")
        locales = re.findall(
            r'<(?:link[^>]+href|script[^>]+src)=["\'](?!https?:|//|data:)([^"\']+)["\']',
            self.html,
        )
        locales = [ruta for ruta in locales if not urlsplit(ruta).path.endswith((".webp", ".png", ".jpg", ".svg"))]
        self.assertEqual(locales, [], f"la portada depende de ficheros locales: {locales}")

    def test_las_imagenes_no_se_incrustan_en_el_html(self):
        """En base64 pesaban 101 KiB crudos y bloqueaban el primer pintado."""
        self.assertNotIn("data:image/webp;base64,", self.html, "volvieron a incrustar una imagen")
        self.assertLess(len(self.html.encode()), 100_000, "el HTML ha vuelto a engordar")
        for nombre in ("retrato.webp", "ilustracion.webp"):
            fichero = PORTADA.parent / "assets" / nombre
            self.assertTrue(fichero.is_file(), f"falta {fichero}")
            if nombre == "retrato.webp":
                self.assertIn("assets/retrato.webp", self.html)
            datos = fichero.read_bytes()
            self.assertEqual(datos[:4], b"RIFF")
            self.assertEqual(datos[8:12], b"WEBP")
        # El retrato se precarga: es lo primero que se ve.
        self.assertIn('rel="preload" as="image" href="assets/retrato.webp?v=original"', self.html)

    def test_no_carga_analitica_ni_cookies_de_terceros(self):
        prohibido = ["googletagmanager", "google-analytics", "gtag(", "fbq(", "hotjar", "clarity"]
        encontrado = [m for m in prohibido if m.lower() in self.html.lower()]
        self.assertEqual(encontrado, [], f"la portada carga terceros no acordados: {encontrado}")

    def test_esta_en_espanol_y_declara_su_direccion(self):
        self.assertIn('lang="es"', self.html)
        # El canonical importa: urukais.com y urukaisk-maker.github.io no deben competir.
        self.assertIn('rel="canonical" href="https://urukais.com/"', self.html)

    def test_portada_destaca_tres_proyectos_y_archiva_el_resto(self):
        destacados = re.findall(
            r'<div class="tarjeta__bloque tarjeta__bloque--destacada">\s*'
            r'<a class="tarjeta"[^>]*>(.*?)</a>',
            self.html,
            re.S,
        )
        self.assertEqual(len(destacados), 3, "la portada debe destacar solo tres proyectos")
        for proyecto in ("Pardo Agenda", "La Colmena", "Urukais Music"):
            self.assertTrue(
                any(proyecto in bloque for bloque in destacados),
                f"falta {proyecto} entre los proyectos destacados",
            )
        archivados = re.findall(
            r'<div class="tarjeta__bloque tarjeta__bloque--archivo">', self.html
        )
        self.assertEqual(len(archivados), 4, "los otros proyectos deben quedar en el archivo secundario")
        self.assertLess(self.html.index('id="el-libro"'), self.html.index('id="proyectos"'))
        self.assertIn('id="titulo-portada"', self.html)
        self.assertIn("La web se", self.html)

    def test_efectos_decorativos_respetan_el_movimiento_reducido(self):
        """Los efectos no tapan los enlaces y solo se mueven con permiso del sistema."""
        bloque = re.search(r"/\* Cielo de puntos decorativos.*?</style>", self.html, re.S)
        self.assertIsNotNone(bloque)
        css = bloque.group(0)
        self.assertIn("pointer-events: none;", css)
        movimiento = re.search(
            r"@media \(prefers-reduced-motion: no-preference\)\s*\{(.*?)\n  \}", css, re.S
        )
        self.assertIsNotNone(movimiento, "las animaciones deben depender de la preferencia del sistema")
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)
        for nombre in ("cielo-respira", "orbita-suave", "retrato-flota"):
            self.assertIn(f"@keyframes {nombre}", css)
            self.assertRegex(movimiento.group(1), rf"animation:\s*{nombre}\b")

    def test_puente_de_inicio_enlaza_a_contenidos_reales(self):
        """La franja entre la presentación y el libro es útil y navegable."""
        puente = re.search(r'<div class="trayecto">(.*?)<section class="seccion seccion--libro"', self.html, re.S)
        self.assertIsNotNone(puente)
        html = puente.group(1)
        self.assertIn('aria-label="Comienza a aprender"', html)
        for ruta, archivo in (("introduccion", "introduccion.md"),
                              ("ejercicios", "ejercicios/index.md"),
                              ("proyectos-guiados", "proyectos-guiados.md")):
            self.assertIn(f'href="https://libro.urukais.com/{ruta}/"', html)
            self.assertTrue((RAIZ / "docs" / archivo).is_file())
        self.assertEqual(html.count('class="trayecto__enlace"'), 3)
        self.assertLess(self.html.index('class="envoltura hero__folio"'), self.html.index('class="trayecto"'))
        self.assertIn(".trayecto__enlace:focus-visible", self.html)

    def test_imagen_del_libro_entre_presentacion_y_proyecto(self):
        """La imagen es la gráfica real del libro y enlaza a su portada."""
        bloque = re.search(
            r'<a class="trayecto__cartel" href="https://libro\.urukais\.com/".*?</a>',
            self.html, re.S,
        )
        self.assertIsNotNone(bloque, "falta la imagen enlazada del libro")
        self.assertIn('src="https://libro.urukais.com/assets/og-libro.png"', bloque.group(0))
        self.assertIn('alt="Imagen del Libro del Desarrollador Web:', bloque.group(0))
        self.assertIn('loading="lazy"', bloque.group(0))
        with Image.open(RAIZ / "docs" / "assets" / "og-libro.png") as imagen:
            self.assertEqual(imagen.size, (1200, 630))
        self.assertLess(self.html.index('class="envoltura hero__folio"'), bloque.start())
        self.assertLess(bloque.end(), self.html.index('id="el-libro"'))

    def test_entrada_movil_muestra_retrato_y_controles_sin_partirlos(self):
        """En móvil, retrato y título comparten fila y los botones no se parten."""
        css = re.search(
            r"/\* En móvil el título y el retrato.*?@media \(max-width: 720px\) \{(.*?)\n  \}",
            self.html, re.S,
        )
        self.assertIsNotNone(css, "falta la distribución compacta para móvil")
        cuerpo = css.group(1)
        self.assertIn(".heroe__texto { display: contents; }", cuerpo)
        self.assertRegex(cuerpo, r"\.heroe h1 \{[^}]*grid-row:\s*2")
        self.assertRegex(cuerpo, r"\.hero__retrato \{[^}]*grid-row:\s*2")
        self.assertRegex(cuerpo, r"\.acciones \.boton \{[^}]*white-space:\s*nowrap")
        self.assertIn(".libro__portada", cuerpo)

    def test_portal_conecta_las_cinco_herramientas_del_libro(self):
        """Cada acceso apunta a contenido real sin cambiar las tarjetas de proyectos."""
        portal = re.search(r'<nav class="portal__rejilla".*?</nav>', self.html, re.S)
        self.assertIsNotNone(portal)
        self.assertIn('aria-label="Accesos al libro"', portal.group(0))
        for ruta in ("rutas", "retos", "diario", "videos", "agenda"):
            self.assertIn(f'href="https://libro.urukais.com/{ruta}/"', portal.group(0))
            self.assertTrue((RAIZ / "docs" / f"{ruta}.md").is_file(), f"falta {ruta}.md")
        self.assertEqual(portal.group(0).count('class="portal__enlace"'), 5)
        self.assertIn("Conoce el proceso", portal.group(0))  # El diario es de desarrollo.
        self.assertIn("Eventos y recordatorios", portal.group(0))
        self.assertIn(".portal__enlace:focus-visible", self.html)
        self.assertIn("@media (prefers-reduced-motion: reduce) { .portal__enlace:hover", self.html)

    def test_retrato_usa_la_version_de_mas_resolucion(self):
        """El retrato de la portada debe conservar detalle en el tamaño editorial."""
        retrato = re.search(
            r'<img class="hero__foto" src="assets/retrato\.webp\?v=original" '
            r'alt="[^"]+" width="(\d+)" height="(\d+)"',
            self.html,
        )
        self.assertIsNotNone(retrato, "falta el retrato WebP en la portada")
        with Image.open(PORTADA.parent / "assets" / "retrato.webp") as imagen:
            self.assertEqual(imagen.format, "WEBP")
            self.assertEqual(imagen.size, (403, 363))
        self.assertIn('alt="Retrato de Manuel Casimiro Carrasco, Urukais, desarrollador web"', self.html)
        self.assertIn('Desarrollador · autor', self.html)
        self.assertEqual(
            (PORTADA.parent / "assets" / "retrato.webp").read_bytes(),
            (RAIZ / "docs" / "assets" / "retrato-autor.webp").read_bytes(),
            "la portada debe mantener el retrato original del autor",
        )
        self.assertGreaterEqual(int(retrato.group(1)), 400)
        self.assertGreaterEqual(int(retrato.group(2)), 350)

    def test_retrato_deja_aire_sobre_la_cabeza(self):
        """El marco reserva margen arriba para no cortar el pelo al retrato."""
        marco = re.search(r"\.hero__foto-contenedor\s*\{([^}]+)\}", self.html, re.S)
        self.assertIsNotNone(marco, "falta el marco del retrato")
        padding = re.search(
            r"padding:\s*([\d.]+)rem\s+([\d.]+)rem\s+([\d.]+)rem",
            marco.group(1),
        )
        self.assertIsNotNone(padding, "el marco debe declarar padding superior, lateral e inferior")
        superior, _, inferior = map(float, padding.groups())
        self.assertGreater(superior, inferior, "el retrato necesita más aire por encima de la cabeza")

    def test_retrato_original_mantiene_el_rostro_centrado(self):
        """El rostro está desplazado a la izquierda en el lienzo original."""
        foto = re.search(r"\.hero__foto\s*\{([^}]+)\}", self.html, re.S)
        self.assertIsNotNone(foto, "falta el estilo del retrato")
        self.assertRegex(foto.group(1), r"object-position:\s*12%\s+32%")

    def test_cada_proyecto_enlaza_su_demo_y_su_codigo(self):
        """La tarjeta del centro de mando existía con una URL de despliegue vieja.

        Los proyectos de Vercel cambian de dominio al redesplegar (`-mmcq` es
        el que funciona). Y el repo no aparecía en ningún lado. Se comprueba
        que la demo enlazada es la buena y que el código está a un clic.
        """
        # La tarjeta entera, más el párrafo con el enlace al repo que va justo
        # debajo (dentro sería un <a> anidado, que es HTML inválido).
        bloque = re.search(
            r'<a class="tarjeta"[^>]*href="([^"]*centro-mando[^"]*)"[^>]*>(.*?)</a>\s*'
            r'(<p class="tarjeta__fuente">.*?</p>)?',
            self.html,
            re.S,
        )
        self.assertIsNotNone(bloque, "no hay tarjeta del centro de mando")
        url, cuerpo, fuente = bloque.group(1), bloque.group(2), bloque.group(3) or ""
        self.assertIn("-mmcq", url, "la demo enlazada no es el despliegue que funciona")
        self.assertIn(
            "github.com/urukaisk-maker/centro-mando-gamer-el-nino",
            fuente,
            "el código del proyecto no está enlazado junto a la tarjeta",
        )
        # Un <a> dentro de otro <a> rompe el enlace exterior.
        self.assertNotIn("<a ", cuerpo, "enlace anidado dentro de la tarjeta")
        self.assertNotIn('target="_blank"><a', cuerpo + fuente)

    def test_el_enlace_al_codigo_va_en_el_bloque_de_su_tarjeta(self):
        """El repo no puede ser una celda suelta de la rejilla.

        `.rejilla` es un grid: un `<p>` hijo suelto ocupa una celda propia y el
        «Código en GitHub» aparece flotando lejos de su proyecto. Se comprueba
        que cada `.tarjeta__bloque` tiene exactamente una tarjeta y que el
        enlace al repo está dentro del mismo bloque que la del centro de mando.
        """
        bloques = re.findall(
            r'<div class="tarjeta__bloque[^"]*">(.*?)\n\s*</div>', self.html, re.S
        )
        self.assertEqual(len(bloques), 7, "deben ser 7 bloques, uno por proyecto")
        for numero, bloque in enumerate(bloques, 1):
            tarjetas = len(re.findall(r'<a class="tarjeta"', bloque))
            self.assertEqual(tarjetas, 1, f"el bloque {numero} no tiene una sola tarjeta")

        con_repo = [b for b in bloques if "centro-mando-gamer-el-nino" in b and 'class="tarjeta"' in b]
        self.assertEqual(len(con_repo), 1, "el repo debe estar en el bloque del centro de mando")
        self.assertIn("Centro de Mando", con_repo[0])

    def test_los_enlaces_externos_abren_con_noopener(self):
        """`target="_blank"` sin `rel="noopener"` deja la pestaña de origen accesible."""
        sueltos = re.findall(r'<a[^>]+target="_blank"[^>]*>', self.html)
        sin_rel = [
            a for a in sueltos if "noopener" not in a and "noreferrer" not in a
        ]
        self.assertEqual(sin_rel, [], f"{len(sin_rel)} enlaces sin rel=noopener")

    def test_el_navegador_llega_al_contenido(self):
        """Regresión del 2 de diciembre de 2026: la portada salía en blanco.

        Al `<style>` le faltaba su `</style>`. El navegador lee el interior de
        `<style>` como texto crudo hasta el cierre, así que se tragó `</head>`,
        `<body>`, todo el contenido y el `<script>` como si fueran CSS, y no
        pintó nada. `curl` devolvía 200 y el HTML entero (no interpreta nada),
        por eso desde la terminal parecía que todo iba bien.

        `html.parser` trata `<style>` y `<script>` igual que el navegador: si
        falta un cierre, aquí tampoco aparece ninguna etiqueta del cuerpo.
        """

        class Etiquetas(HTMLParser):
            def __init__(self) -> None:
                super().__init__(convert_charrefs=True)
                self.vistas: set[str] = set()

            def handle_starttag(self, tag, attrs):
                self.vistas.add(tag)

        lector = Etiquetas()
        lector.feed(self.html)
        lector.close()
        for etiqueta in ("body", "header", "main", "h1", "section", "footer", "script"):
            self.assertIn(
                etiqueta,
                lector.vistas,
                f"el navegador no llegaría a <{etiqueta}>: ¿falta un </style> o un </script>?",
            )
        self.assertEqual(self.html.count("<style"), 1, "debe haber un solo bloque <style>")
        self.assertEqual(self.html.count("</style>"), 1, "el <style> debe cerrarse una vez")
        self.assertLess(
            self.html.index("</style>"), self.html.index("</head>"), "</style> va antes de </head>"
        )
        self.assertEqual(
            self.html.count("<script"), self.html.count("</script>"), "cada <script> debe cerrarse"
        )

    def test_cada_clase_tiene_su_estilo(self):
        """Regresión del mismo día: al rehacer el CSS se perdieron reglas.

        La falta de `</style>` saltaba a la vista. Lo que no se veía es que, al
        editar a mano un CSS de mil líneas, se habían ido también los estilos del
        buscador de música, del retrato y de «Sobre mí»: la página se pintaba,
        pero esas partes salían sin formato. Se comprueba que cada clase del HTML,
        y cada clase que el JS pone al vuelo, tiene al menos una regla CSS.
        Si una clase es solo un gancho para el JS, usa un id o un atributo data-*.
        """
        bloque = re.search(r"<style[^>]*>(.*?)</style>", self.html, re.S)
        self.assertIsNotNone(bloque, "no hay ningún bloque <style> cerrado")
        css = re.sub(r"/\*.*?\*/", "", bloque.group(1), flags=re.S)
        js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", self.html, re.S))
        cuerpo = re.sub(r"<script.*?</script>", "", self.html.split("<body", 1)[-1], flags=re.S)

        clases: set[str] = set()
        for valor in re.findall(r'class="([^"]+)"', cuerpo):
            clases.update(valor.split())
        # Las que pone el JS: className = "…", classList.add/toggle("…") y
        # class="…" dentro de las plantillas que genera (resultados, recientes).
        for valor in re.findall(
            r"""(?:className\s*=\s*|classList\.(?:add|toggle)\(\s*)['"`]([\w\- ]+)['"`]""", js
        ):
            clases.update(valor.split())
        for valor in re.findall(r"""class=\\?["']([\w\- ]+)\\?["']""", js):
            clases.update(valor.split())

        self.assertGreater(len(clases), 50, "no se han encontrado las clases de la portada")
        sin_estilo = sorted(
            c for c in clases if not re.search(r"\." + re.escape(c) + r"(?![\w-])", css)
        )
        self.assertEqual(sin_estilo, [], f"clases sin ninguna regla CSS: {sin_estilo}")

    def test_dialogo_movil_cabe_y_centra_las_tarjetas(self):
        """La ventana y la lista de resultados deben caber en un viewport móvil."""
        bloque = re.search(
            r"@media \(max-width: 720px\) \{\s*/\* En móvil queda como una tarjeta.*?^  \}",
            self.html,
            re.S | re.M,
        )
        self.assertIsNotNone(bloque, "falta el diseño móvil del diálogo de música")
        css = bloque.group(0)
        self.assertIn("width: min(440px, calc(100vw - 1.25rem));", css)
        self.assertIn("max-height: calc(100dvh - 1rem);", css)
        self.assertIn("margin: auto;", css, "el diálogo debe quedar centrado, no pegado abajo")
        self.assertIn(".museura__resultados", css)
        self.assertIn("max-height: min(190px, 28dvh);", css)
        self.assertIn("margin-inline: auto;", css, "la lista y sus tarjetas deben centrarse")

    def test_playlist_avanza_al_terminar_un_preview(self):
        """Tras una canción sigue con la siguiente y se detiene al acabar la lista."""
        evento = re.search(
            r'audioPreview\.addEventListener\("ended", function \(\) \{(.*?)\n      \}\);',
            self.html,
            re.S,
        )
        self.assertIsNotNone(evento, "falta el evento de fin del audio")
        self.assertIn("reproducirSiguienteAutomatico();", evento.group(1))
        siguiente = re.search(
            r"function reproducirSiguienteAutomatico\(\) \{(.*?)\n  \}", self.html, re.S
        )
        self.assertIsNotNone(siguiente, "falta la lógica de avance automático")
        self.assertIn("REPRO.indice + 1", siguiente.group(1))
        self.assertIn(
            "reproducirResultado(REPRO.lista[siguiente], siguiente, REPRO.lista)", siguiente.group(1)
        )
        self.assertIn("siguiente >= REPRO.lista.length", siguiente.group(1))
        self.assertIn('typeof item.src === "string" && item.src.trim()', self.html)

    def test_el_anio_del_pie_se_calcula_solo(self):
        """Nadie se acuerda de cambiar el © a mano cada enero.

        El año va en un `<span data-anio>` y lo rellena un `getFullYear()` al
        cargar. Si alguien vuelve a escribir «© 2026» a pelo, esta prueba lo
        caza antes de que la portada se quede congelada en el pasado.
        """
        self.assertIn("Hecho en Reus a mano y sin plantilla", self.html)
        self.assertRegex(self.html, r'©\s*<span data-anio>')
        self.assertIn('querySelectorAll("[data-anio]")', self.html)
        self.assertIn("new Date().getFullYear()", self.html)

    def test_la_seccion_sobre_mi_lleva_ilustracion(self):
        """La ilustración va al lado del HTML y se carga solo al acercarse."""
        figura = re.search(
            r'<figure class="sobre__figura">\s*<img src="https://libro\.urukais\.com/assets/ilustracion-portada\.webp"'
            r'\s*\n?\s*alt="([^"]+)"[^>]*width="(\d+)" height="(\d+)"',
            self.html,
        )
        self.assertIsNotNone(figura, "falta la ilustración de «Sobre mí»")
        imagen = (RAIZ / "docs" / "assets" / "ilustracion-portada.webp").read_bytes()
        self.assertEqual(imagen, (PORTADA.parent / "assets" / "ilustracion.webp").read_bytes())
        self.assertIn("Ilustración conceptual · aprender en comunidad", self.html)
        self.assertEqual(imagen[:4], b"RIFF")
        self.assertEqual(imagen[8:12], b"WEBP")  # VP8 (con pérdida) o VP8X
        self.assertGreater(len(figura.group(1)), 20, "la ilustración necesita un alt descriptivo")
        self.assertGreaterEqual(int(figura.group(2)), 900)
        self.assertGreaterEqual(int(figura.group(3)), 400)
        # La figura va después del titular y antes del texto: es el orden que
        # hace que en móvil la imagen rompa el muro de párrafos.
        self.assertLess(
            self.html.index('id="titulo-sobre"'),
            self.html.index('class="sobre__figura"'),
        )
        self.assertLess(
            self.html.index('class="sobre__figura"'),
            self.html.index('class="sobre__texto"'),
        )

    def test_proyectos_llevan_ilustraciones_identificadas_y_optimizadas(self):
        """Las imágenes son ilustraciones, no capturas de las aplicaciones."""
        proyectos = {
            "pardo": "https://pardo-agenda.vercel.app/",
            "colmena": "https://la-colmena-beige.vercel.app/",
            "musica": "https://thriving-otter-cc1e25.netlify.app/",
        }
        for nombre, url in proyectos.items():
            patron = (
                r'<a class="tarjeta" href="' + re.escape(url) + r'"[^>]*>'
                r'(.*?)</a>'
            )
            tarjeta = re.search(patron, self.html, re.S)
            self.assertIsNotNone(tarjeta, f"falta la tarjeta {nombre}")
            contenido = tarjeta.group(1)
            self.assertIn(f"https://libro.urukais.com/assets/proyecto-{nombre}.webp", contenido)
            self.assertIn('alt="Ilustración conceptual de ', contenido)
            self.assertIn('Ilustración conceptual</span>', contenido)
            self.assertIn('loading="lazy"', contenido)
            with Image.open(RAIZ / "docs" / "assets" / f"proyecto-{nombre}.webp") as imagen:
                self.assertEqual(imagen.format, "WEBP")
                self.assertEqual(imagen.size, (960, 696))
            self.assertLess((RAIZ / "docs" / "assets" / f"proyecto-{nombre}.webp").stat().st_size, 250_000)

    def test_las_zonas_tactiles_llegan_a_24_px(self):
        """Ningún control visible por debajo de 24x24 px (WCAG 2.2, 2.5.8).

        Lighthouse seguía marcando «Touch targets» en móvil: los enlaces del
        pie medían ~17 px, y los del contacto y las tarjetas ~19 px.
        """
        selectores = (
            ".pie__enlaces a",
            ".nav a",
            ".contacto__link",
            ".tarjeta__fuente a",
            ".museura__limpiar",
            ".museura__reciente",
            ".museura__seek",
        )
        for selector in selectores:
            cumple = False
            for aparicion in re.finditer(re.escape(selector) + r"(?![\w-])", self.html):
                ventana = self.html[aparicion.end() : aparicion.end() + 400]
                llave = ventana.find("{")
                cierre = ventana.find("}", llave + 1) if llave != -1 else -1
                if llave != -1 and cierre != -1 and "min-height: 24px" in ventana[llave:cierre]:
                    cumple = True
                    break
            self.assertTrue(cumple, f"{selector} sin zona táctil mínima de 24 px")

    def test_la_fuente_llega_en_un_solo_archivo_variable(self):
        """Seis pesos estáticos de Inter pesaban 238 KiB; el eje variable, uno."""
        self.assertIn("family=Inter:wght@400..900", self.html)
        self.assertNotIn("wght@400;500;600;700;800;900", self.html)
        self.assertEqual(
            len(re.findall(r"fonts\.googleapis\.com/css2\?family=Inter", self.html)),
            2,
            "debería haber una carga y su versión <noscript>, nada más",
        )
        # El woff2 se precarga: si no, la fuente espera a que responda el CSS.
        self.assertRegex(
            self.html,
            r'<link rel="preload" href="https://fonts\.gstatic\.com/s/inter/v\d+/[^"]+\.woff2" '
            r'as="font" type="font/woff2" crossorigin>',
        )

    def test_la_fuente_de_respaldo_casa_con_las_metricas_de_inter(self):
        """Con font-display: swap, un respaldo con las mismas métricas evita el CLS."""
        respaldo = re.search(r"@font-face\s*\{([^}]*Inter fallback[^}]*)\}", self.html, re.S)
        self.assertIsNotNone(respaldo, "falta el @font-face de «Inter fallback»")
        cuerpo = respaldo.group(1)
        for metrica in ("ascent-override", "descent-override", "line-gap-override", "size-adjust"):
            self.assertIn(metrica, cuerpo, f"al respaldo le falta {metrica}")
        self.assertIn('"Inter fallback"', self.html.split("</style>")[0].split("@font-face")[0] + self.html)
        self.assertRegex(
            self.html, r"font-family:\s*Inter,\s*\"Inter fallback\"", "la pila no usa el respaldo"
        )


if __name__ == "__main__":
    unittest.main()
