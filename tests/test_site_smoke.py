from html.parser import HTMLParser
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


class ElementParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class BuiltSiteSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playground = (SITE / "playground" / "index.html").read_text(encoding="utf-8")
        cls.exercises = (SITE / "ejercicios-playground" / "index.html").read_text(encoding="utf-8")
        cls.home = (SITE / "index.html").read_text(encoding="utf-8")
        cls.playground_elements = ElementParser()
        cls.playground_elements.feed(cls.playground)
        cls.exercise_elements = ElementParser()
        cls.exercise_elements.feed(cls.exercises)

    def test_ultimas_entradas_enlazan_a_los_articulos_del_diario(self):
        """Los enlaces de portada deben llegar a los dos artículos publicados."""
        diario = ElementParser()
        diario.feed((SITE / "diario" / "index.html").read_text(encoding="utf-8"))
        portada = ElementParser()
        portada.feed(self.home)
        ids = {atributos.get("id") for _, atributos in diario.elements}
        enlaces = {atributos.get("href") for etiqueta, atributos in portada.elements if etiqueta == "a"}
        for ancla in ("check-verde-web-publicada", "dos-sitios-dos-despliegues"):
            with self.subTest(ancla=ancla):
                self.assertIn(ancla, ids)
                self.assertIn(f"diario/#{ancla}", enlaces)

    def test_videos_tienen_enlaces_y_no_precargan_youtube(self):
        """Los enlaces sirven sin JS y el reproductor no se carga sin interacción."""
        parser = ElementParser()
        parser.feed((SITE / "videos" / "index.html").read_text(encoding="utf-8"))
        tarjetas = [attrs for tag, attrs in parser.elements if tag == "a" and "video-tarjeta" in (attrs.get("class") or "").split()]
        self.assertEqual(len(tarjetas), 3)
        self.assertTrue(all(attrs.get("href", "").startswith("https://www.youtube.com/watch?v=") for attrs in tarjetas))
        self.assertFalse(any(tag == "iframe" and "youtube" in attrs.get("src", "") for tag, attrs in parser.elements))
        self.assertIn("videos.js", (SITE / "videos" / "index.html").read_text(encoding="utf-8"))
        self.assertIn("videos/", self.home)

    def test_acceso_a_videos_en_menu_desde_portada_y_subpagina(self):
        """El enlace rápido del menú debe resolver en todos los niveles."""
        from urllib.parse import urljoin

        for html, url in ((self.home, "https://ejemplo.test/"),
                          ((SITE / "agenda" / "index.html").read_text(encoding="utf-8"), "https://ejemplo.test/agenda/")):
            parser = ElementParser()
            parser.feed(html)
            enlaces = [attrs for tag, attrs in parser.elements
                       if tag == "a" and "uru-pm__link" in (attrs.get("class") or "").split()]
            self.assertEqual(sum(urljoin(url, a.get("href", "")) == "https://ejemplo.test/videos/" for a in enlaces), 1)

    def test_main_playground_has_valid_controls_and_preview(self):
        ids = {attrs.get("id") for _, attrs in self.playground_elements.elements}
        self.assertTrue({"pg-html", "pg-css", "pg-js", "pg-run", "pg-reset", "pg-output"}.issubset(ids))
        self.assertIn("playground__editor", [attrs.get("class") for _, attrs in self.playground_elements.elements])

    def test_six_exercise_editors_have_run_buttons_and_previews(self):
        run_buttons = [attrs for tag, attrs in self.exercise_elements.elements if tag == "button" and "data-run" in attrs]
        previews = [attrs for tag, attrs in self.exercise_elements.elements if tag == "iframe" and "data-output" in attrs]
        self.assertEqual(len(run_buttons), 6)
        self.assertEqual(len(previews), 6)

    def test_playground_runner_is_loaded_on_both_pages(self):
        self.assertIn("playground.js", self.playground)
        self.assertIn("playground.js", self.exercises)

    def test_playground_iframes_keep_an_opaque_origin(self):
        """El código del lector no debe compartir origen ni almacenamiento con el libro."""
        for pagina, elementos in (
            ("playground", self.playground_elements.elements),
            ("ejercicios-playground", self.exercise_elements.elements),
        ):
            marcos = [attrs for tag, attrs in elementos if tag == "iframe"]
            self.assertTrue(marcos, f"{pagina}: no se encontró el iframe de ejecución")
            for atributos in marcos:
                sandbox = set((atributos.get("sandbox") or "").split())
                with self.subTest(pagina=pagina, sandbox=sandbox):
                    self.assertIn("allow-scripts", sandbox)
                    self.assertNotIn("allow-same-origin", sandbox)
                    self.assertNotIn("allow-top-navigation", sandbox)
                    self.assertNotIn("allow-top-navigation-by-user-activation", sandbox)

    def test_exercise_page_has_no_accidentally_appended_source(self):
        self.assertNotIn("open('docs/ejercicios-playground.md'", self.exercises)
        self.assertNotIn("contenido = '''", self.exercises)
        # Title appears in: main h2, left sidebar nav (2), right sidebar toc (2)
        self.assertEqual(self.exercises.count("Ejercicio 1: Saludo personalizado"), 5)

    def test_service_worker_is_registered_and_built(self):
        """El SW publicado en javascripts/ es el SW real; el registro va en su propio fichero."""
        sw = (SITE / "javascripts" / "service-worker.js").read_text(encoding="utf-8")
        self.assertIn("self.addEventListener('fetch'", sw)
        self.assertIn("self.addEventListener('install'", sw)
        self.assertTrue((SITE / "sw.js").is_file())

        registration = (SITE / "javascripts" / "service-worker-registration.js").read_text(
            encoding="utf-8"
        )
        self.assertIn("navigator.serviceWorker.register", registration)
        self.assertIn("new URL('../sw.js', scriptUrl)", registration)
        self.assertNotIn("register('/sw.js')", registration)
        self.assertIn("service-worker-registration.js", self.home)

    def test_service_worker_uses_relative_urls(self):
        """El SW debe funcionar igual en la raíz del dominio y en un subdirectorio."""
        sw = (SITE / "sw.js").read_text(encoding="utf-8")
        self.assertNotRegex(
            sw,
            r"['\"]/(?:assets|index\.html|manifest\.json)[^'\"]*['\"]",
            "El Service Worker usa rutas absolutas; deberían ser relativas (./...).",
        )

    def test_cache_name_lleva_huella_de_los_assets(self):
        """El CACHE_NAME tiene que cambiar cuando cambian los assets.

        Con `navigation.instant` Material sustituye el <body> sin recargar y
        los assets se sirven con Stale While Revalidate. Si el nombre de la
        caché no cambia, el visitante ve el HTML nuevo con el CSS viejo: eso
        es lo que dejó el formulario de contacto sin estilos.
        """
        sw = (SITE / "sw.js").read_text(encoding="utf-8")
        copia = (SITE / "javascripts" / "service-worker.js").read_text(encoding="utf-8")

        self.assertNotIn("__HUELLA_ASSETS__", sw, "El hook no sustituyó la huella en sw.js")
        self.assertNotIn("__HUELLA_ASSETS__", copia, "El hook no sustituyó la huella en javascripts/")
        self.assertEqual(sw, copia, "Las dos copias del SW deben ser idénticas")

        m = re.search(r"CACHE_NAME\s*=\s*['\"]libro-urukais-([0-9a-f]{12})['\"]", sw)
        self.assertIsNotNone(m, "CACHE_NAME no lleva la huella de 12 caracteres")

        # La huella del build tiene que coincidir con el contenido actual.
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "copy_sw", ROOT / "hooks" / "copy_sw.py"
        )
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        self.assertEqual(
            m.group(1),
            modulo._huella(SITE),
            "CACHE_NAME no corresponde a los assets construidos",
        )

    def test_cifras_de_la_portada_cuadran_con_el_contenido(self):
        """Las cifras de la portada se desincronizan solas al crecer el libro.

        Pasó de verdad: la portada decía «14 diagramas» justo encima de otro
        párrafo que decía «32», y «30 ejercicios» con 38 escritos. Se cuentan
        los artefactos reales, no se repiten los números.
        """
        home = (SITE / "index.html").read_text(encoding="utf-8")

        def celda(valor):
            return re.search(rf"<td[^>]*>\s*{re.escape(valor)}\s*</td>", home) is not None

        # Diagramas: bloques mermaid en docs/.
        bloques = 0
        for md in (ROOT / "docs").rglob("*.md"):
            bloques += md.read_text(encoding="utf-8").count("```mermaid")
        self.assertEqual(bloques, 35, "El número de diagramas del libro cambió")
        self.assertTrue(celda(str(bloques)), f"La portada no dice {bloques} diagramas")
        self.assertFalse(celda("14"), "La portada repite la cifra vieja de diagramas")

        # Y en la fuente: sin esto, el test solo vigila el último build y un
        # cambio en docs/index.md pasaría desapercibido hasta reconstruir.
        # La prosa de la portada también cuenta: dijo «4 apéndices» en tres
        # sitios distintos mientras la tabla ya decía 3.
        for ruta in (ROOT / "docs" / "index.md", ROOT / "README.md"):
            prosa = ruta.read_text(encoding="utf-8")
            self.assertNotIn("4 apéndices", prosa, f"{ruta.name} sigue diciendo 4 apéndices")
            self.assertNotIn("cuatro apéndices", prosa, f"{ruta.name} sigue diciendo cuatro apéndices")
            self.assertNotIn("30 ejercicios", prosa, f"{ruta.name} sigue diciendo 30 ejercicios")
            self.assertNotIn("14 diagramas Mermaid", prosa, f"{ruta.name} sigue diciendo 14 diagramas")

        fuente = (ROOT / "docs" / "index.md").read_text(encoding="utf-8")
        fila = re.search(r"\|\s*\*\*Diagramas Mermaid\*\*\s*\|\s*(\d+)\s*\|", fuente)
        self.assertIsNotNone(fila, "Falta la fila de diagramas en docs/index.md")
        self.assertEqual(fila.group(1), str(bloques), f"docs/index.md no dice {bloques} diagramas")

        # Ejercicios: un fichero por capítulo.
        ejercicios = list((ROOT / "docs" / "ejercicios").glob("[0-9]*.md"))
        self.assertEqual(len(ejercicios), 38, "Debe haber un ejercicio por capítulo")
        self.assertTrue(celda("38 (uno por capítulo)"), "La portada no dice 38 ejercicios")

        # Apéndices: los ficheros, sin contar el índice.
        apendices = [f for f in (ROOT / "docs" / "apendices").glob("*.md") if f.name != "index.md"]
        self.assertEqual(len(apendices), 3)
        self.assertIn("3 apéndices", home)

    def test_el_avatar_del_autor_no_es_una_imagen_de_curso(self):
        """La página del autor mostraba la miniatura de un curso como retrato.

        `docs/autor.md` usaba `img/1.jpg`, que es una imagen promocional de
        1280×720 con los logos de HTML5/CSS3/JS. Y `.autor-hero__avatar` no
        tenía CSS: se veía a tamaño completo y se ampliaba en el lightbox.
        Ahora se usa la fotografía original del autor con texto alternativo.
        """
        fuente = (ROOT / "docs" / "autor.md").read_text(encoding="utf-8")
        self.assertNotIn(
            "img/1.jpg",
            fuente,
            "docs/autor.md vuelve a usar la miniatura del curso como retrato",
        )

        pagina = (SITE / "autor" / "index.html").read_text(encoding="utf-8")
        self.assertIn("autor-hero__avatar", pagina)
        self.assertNotIn("img/1.jpg", pagina, "La página del autor sirve la imagen del curso")
        autor = ElementParser()
        autor.feed(pagina)
        fotos = [attrs for tag, attrs in autor.elements if tag == "img" and "autor-hero__avatar" in attrs.get("class", "").split()]
        self.assertEqual(len(fotos), 1)
        self.assertEqual(fotos[0].get("src"), "../assets/retrato-autor.webp")
        self.assertEqual(fotos[0].get("alt"), "Fotografía de Manuel Casimiro Carrasco, Urukais")
        from PIL import Image
        with Image.open(SITE / "assets" / "retrato-autor.webp") as retrato:
            self.assertEqual(retrato.size, (403, 363))

        css = (SITE / "assets" / "css" / "custom.css").read_text(encoding="utf-8")
        self.assertIn(".autor-hero__avatar", css, "El avatar no tiene estilos: se verá a tamaño natural")

    def test_la_imagen_de_compartir_tiene_la_proporcion_correcta(self):
        """og:image tiene que ser 1.91:1 (1200x630) y existir.

        Antes apuntaba a `portada.png`, que es 768x1376 —vertical—. Al compartir
        el enlace, las redes recortan o descartan la imagen: la tarjeta sale sin
        foto. Y nadie lo nota, porque el enlace funciona.
        """
        from PIL import Image

        og = SITE / "assets" / "og-libro.png"
        self.assertTrue(og.is_file(), "Falta la imagen de previsualización")
        with Image.open(og) as imagen:
            self.assertEqual(imagen.size, (1200, 630))

        # El minificador quita las comillas: la aserción no puede depender de ellas.
        home = (SITE / "index.html").read_text(encoding="utf-8")
        self.assertIn("assets/og-libro.png", home)
        self.assertNotIn("assets/portada.png\"", home.split("og:image")[1][:200])
        self.assertRegex(home, r"og:image:width.{0,3}content=.?1200")
        self.assertRegex(home, r"og:image:height.{0,3}content=.?630")

    def test_los_botones_de_copiar_tienen_quien_les_escuche(self):
        """82 botones «Copiar enlace» estaban en el sitio sin ningún listener.

        Existían en 41 páginas con su atributo `data-copy-url` y se podían pulsar
        sin que ocurriera nada: el lector creía haber copiado y pegaba lo que
        tuviera antes. Además, share.css ya traía `.share-btn.copied` esperando
        un script que nunca se escribió. Este test impide que vuelva a pasar:
        si hay botones de copiar, el script tiene que estar cargado y declarado.
        """
        paginas = list(SITE.rglob("*.html"))
        con_boton = [p for p in paginas if "data-copy-url" in p.read_text(encoding="utf-8")]
        self.assertTrue(con_boton, "Ya no hay botones de copiar: revisa si el test sigue teniendo sentido")

        script = SITE / "assets" / "js" / "copiar-enlace.js"
        self.assertTrue(script.is_file(), "Falta el script que hace funcionar los botones")

        for pagina in con_boton[:10]:
            html = pagina.read_text(encoding="utf-8")
            with self.subTest(pagina=str(pagina.relative_to(SITE))):
                self.assertIn(
                    "assets/js/copiar-enlace.js",
                    html,
                    "Hay botones de copiar pero la página no carga su script",
                )

        css = (SITE / "assets" / "css" / "share.css").read_text(encoding="utf-8")
        self.assertIn(".share-btn.copied", css)

    def test_el_quiz_no_revela_la_respuesta_en_el_html(self):
        """`data-answer="b"` resolvía el quiz sin pensar, y sin abrir la consola.

        Basta con «ver código fuente» o inspeccionar el elemento: la letra
        correcta estaba escrita al lado de la pregunta. Ahora la marca vive en
        la propia opción (`data-correct`), que es lo que un widget de quiz hace
        normalmente, y el script la deduce de ahí.

        Los desplegables «??? success» NO se tocan: hay 34 preguntas que solo
        existen ahí y son contenido del libro, no un duplicado del widget.
        """
        capitulos = list(SITE.glob("capitulos/*/index.html"))
        self.assertGreater(len(capitulos), 30)

        con_quiz = 0
        for pagina in capitulos:
            html = pagina.read_text(encoding="utf-8")
            if "quiz-question" not in html:
                continue
            con_quiz += 1
            with self.subTest(pagina=pagina.parent.name):
                self.assertNotIn(
                    "data-answer",
                    html,
                    "La respuesta correcta vuelve a estar escrita en el HTML",
                )
                if "quiz-option" in html:
                    self.assertIn("data-correct", html, "Ninguna opción marcada como correcta")

        self.assertGreater(con_quiz, 30, "Se esperaban quizzes en casi todos los capítulos")

    def test_404_page_is_not_empty(self):
        page = (SITE / "404.html").read_text(encoding="utf-8")
        self.assertIn("Página no encontrada", page)
        self.assertIn("Volver al inicio", page)

    def test_la_portada_tiene_una_sola_portada(self):
        """docs/index.md llevaba el README pegado: dos H1 y una sección repetida.

        El visitante veía «¿Por qué este libro?» dos veces seguidas, y quien
        navega con lector de pantalla oía dos encabezados de nivel 1 en la
        misma página. Además partía el orden de encabezados (H1 → H2 → H1).
        """
        home = (SITE / "index.html").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"<h1[ >]", home)), 1, "la portada tiene más de un H1")
        self.assertEqual(
            len(re.findall(r"id=por-que-este-libro[ >]", home)),
            1,
            "«¿Por qué este libro?» aparece dos veces",
        )
        self.assertNotIn("por-que-este-libro_1", home, "secci\u00f3n duplicada en la portada")

    def test_la_agenda_no_repite_la_pagina_entera(self):
        """docs/agenda.md contenía el documento dos veces, con el mismo id.

        Dos `#agenda-calendario` en la misma página: el navegador solo
        inicializa el primero, así que el segundo quedaba como un hueco vacío.
        """
        fuente = (ROOT / "docs" / "agenda.md").read_text(encoding="utf-8")
        self.assertEqual(fuente.count('id="agenda-calendario"'), 1)
        self.assertEqual(fuente.count("# 📅 Agenda de Eventos"), 1)

        pagina = (SITE / "agenda" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(pagina.count("id=agenda-calendario"), 1)
        self.assertIn("fullcalendar", pagina, "el calendario se quedó sin su script")

        # El HTML y el script tenían que hablar del mismo id: initCalendar
        # buscaba #calendar (que no existe en ninguna página) y el calendario
        # salía vacío con el script cargado. Además los eventos oficiales viven
        # fuera de la lógica, en su fichero de datos, registrado en mkdocs.yml.
        custom = (SITE / "assets" / "js" / "custom.js").read_text(encoding="utf-8")
        self.assertIn("agenda-calendario", custom, "initCalendar no apunta al id real del HTML")
        self.assertIn("URUKAIS_AGENDA.confirmados()", custom, "el calendario no usa el filtro compartido")
        agenda_js = (SITE / "javascripts" / "agenda.js").read_text(encoding="utf-8")
        self.assertIn("URUKAIS_AGENDA_EVENTOS", agenda_js, "la agenda no lee el fichero de datos")
        self.assertIn("agenda-eventos", pagina, "la agenda no carga su fichero de datos")
        datos = ROOT / "docs" / "assets" / "js" / "agenda-eventos.js"
        self.assertTrue(datos.is_file(), "falta assets/js/agenda-eventos.js")
        self.assertIn(
            "assets/js/agenda-eventos.js",
            (ROOT / "mkdocs.yml").read_text(encoding="utf-8"),
            "agenda-eventos.js no está en extra_javascript",
        )

    def test_el_aviso_de_privacidad_no_choca_con_la_casilla(self):
        """El H2 «Privacidad» y la casilla del formulario compartían id."""
        fuente = (ROOT / "docs" / "contacto.md").read_text(encoding="utf-8")
        self.assertIn("{#aviso-privacidad}", fuente)
        pagina = (SITE / "contacto" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"id=privacidad[ >]", pagina)), 1)
        self.assertIn("id=aviso-privacidad", pagina)


if __name__ == "__main__":
    unittest.main()
