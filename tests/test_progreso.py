"""
tests/test_progreso.py
Blinda el sistema de progreso, que estaba roto de tres formas a la vez:

1. Dos sistemas sin comunicación: custom.js escribía rutas en
   'completed_chapters' mientras logros.js y certificado.js leían números de
   'urukais_cap_completados'. Marcar un capítulo no servía de nada.
2. Progreso regalado: logros.js marcaba capítulo, ejercicio y reto como
   completados solo por VISITAR la página, lo que vaciaba el certificado.
3. Certificado imposible: su script se cargaba en todas las páginas, pero el
   que calcula el progreso (logros.js) solo existía en logros.md.

Las comprobaciones son estáticas a propósito: se ejecutan en CI sin navegador.
El comportamiento se validó aparte con jsdom (marcar, desmarcar, persistencia).
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MKDOCS = RAIZ / "mkdocs.yml"
PROGRESO = RAIZ / "docs" / "assets" / "js" / "progreso.js"
MARCAR = RAIZ / "docs" / "assets" / "js" / "marcar-progreso.js"
CUSTOM = RAIZ / "docs" / "assets" / "js" / "custom.js"
LOGROS = RAIZ / "docs" / "javascripts" / "logros.js"
CERTIFICADO = RAIZ / "docs" / "assets" / "js" / "certificado.js"


def _extra_javascript():
    texto = MKDOCS.read_text(encoding="utf-8")
    bloque = re.search(r"^extra_javascript:\n((?:\s+- .*\n)+)", texto, re.M)
    assert bloque, "mkdocs.yml no tiene extra_javascript"
    return [l.strip().lstrip("- ") for l in bloque.group(1).splitlines()]


class FuenteUnica(unittest.TestCase):
    def test_modulo_de_progreso_existe_y_se_carga(self):
        self.assertTrue(PROGRESO.is_file())
        self.assertIn("assets/js/progreso.js", _extra_javascript())

    def test_progreso_carga_antes_que_quien_lo_usa(self):
        orden = _extra_javascript()
        i_progreso = orden.index("assets/js/progreso.js")
        for dependiente in ("assets/js/marcar-progreso.js",):
            self.assertLess(
                i_progreso, orden.index(dependiente),
                f"{dependiente} usa window.Progreso y debe cargarse después",
            )

    def test_custom_js_ya_no_escribe_su_propia_clave(self):
        # Se conserva la mención en el comentario de cabecera, así que se
        # comprueba el uso real (getItem/setItem).
        codigo = CUSTOM.read_text(encoding="utf-8")
        self.assertNotRegex(codigo, r"(get|set)Item\(\s*['\"]completed_chapters")
        self.assertNotIn("function initDashboard", codigo)
        self.assertNotIn("function initChapterComplete", codigo)

    def test_logros_delega_en_el_modulo(self):
        codigo = LOGROS.read_text(encoding="utf-8")
        self.assertIn("window.Progreso", codigo)
        # marcarCapituloCompletado no debe crear su propio array desde cero
        bloque = codigo[codigo.index("window.marcarCapituloCompletado"):]
        bloque = bloque[:bloque.index("};")]
        self.assertNotIn("guardarArray(KEY_CAPITULOS", bloque, "vuelve a escribir la clave por su cuenta")


class NadaSeMarcaSolo(unittest.TestCase):
    def test_no_hay_auto_marca_al_visitar(self):
        codigo = LOGROS.read_text(encoding="utf-8")
        self.assertNotIn("function detectarRutaActual", codigo)
        # El patrón del bug: marcar a partir de la ruta sin acción del usuario
        self.assertNotRegex(
            codigo,
            r"marcarCapituloCompletado\(parseInt\(match",
            "visitar una página vuelve a marcar el capítulo como completado",
        )

    def test_el_boton_lo_crea_un_solo_modulo(self):
        self.assertIn("uru-btn-marcar", MARCAR.read_text(encoding="utf-8"))
        for otro in (CUSTOM, LOGROS):
            self.assertNotIn("uru-btn-marcar", otro.read_text(encoding="utf-8"))
            self.assertNotIn("chapter-complete-btn", otro.read_text(encoding="utf-8"))

    def test_el_boton_permite_desmarcar(self):
        codigo = MARCAR.read_text(encoding="utf-8")
        self.assertIn("aria-pressed", codigo)
        self.assertIn("alternar", codigo)


class CertificadoPuedeEmitirse(unittest.TestCase):
    def test_logros_se_carga_en_todas_las_paginas(self):
        # Si solo se cargara en logros.md, el certificado no podría leer nada.
        self.assertIn("javascripts/logros.js", _extra_javascript())

    def test_certificado_y_logros_leen_la_misma_clave(self):
        clave_logros = re.search(r"KEY_CAPITULOS\s*=\s*'([^']+)'", LOGROS.read_text(encoding="utf-8"))
        clave_cert = re.search(r"KEY_CAPITULOS\s*=\s*'([^']+)'", CERTIFICADO.read_text(encoding="utf-8"))
        clave_prog = re.search(r"KEY_CAPITULOS\s*=\s*'([^']+)'", PROGRESO.read_text(encoding="utf-8"))
        self.assertTrue(clave_logros and clave_cert and clave_prog)
        self.assertEqual(
            {clave_logros.group(1), clave_cert.group(1), clave_prog.group(1)},
            {"urukais_cap_completados"},
            "las tres piezas deben leer la misma clave",
        )


class SinRestosMuertos(unittest.TestCase):
    def test_no_queda_initTaskList(self):
        # Buscaba #form-tarea, que solo existe dentro de un bloque de código,
        # así que no hacía nada en ninguna página y se ejecutaba en todas.
        codigo = CUSTOM.read_text(encoding="utf-8")
        self.assertNotIn("function initTaskList", codigo)
        self.assertNotIn("initTaskList();", codigo)

    def test_no_quedan_botones_huerfanos_en_el_contenido(self):
        for md in (RAIZ / "docs").rglob("*.md"):
            self.assertNotIn(
                "chapter-complete-btn", md.read_text(encoding="utf-8", errors="ignore"),
                f"{md.relative_to(RAIZ)} contiene un botón que ya no tiene JS detrás",
            )


if __name__ == "__main__":
    unittest.main()
