"""Pruebas de la lógica de `scripts/estado-dominio.py`, con respuestas fijas.

El script es de red, así que probarlo contra internet sería lento y frágil (y en
CI no hay salida a `dns.google`). Se prueba lo que sí es lógica: qué se concluye
de cada combinación de respuestas — sobre todo la distinción entre «no existe»
y «no se pudo preguntar», que es donde se equivocó la primera versión: decía
«falta DMARC» cuando en realidad no había conexión.
"""

from __future__ import annotations

import importlib.util
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
FICHERO = RAIZ / "scripts" / "estado-dominio.py"


def carga_modulo():
    spec = importlib.util.spec_from_file_location("estado_dominio", FICHERO)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class EstadoDominioTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = carga_modulo()

    def prepara(self, respuestas: dict, rdap: dict | None = None, web: str = ""):
        """Fija las respuestas de red y devuelve (salida, fallos, avisos)."""
        self.mod.fallos.clear()
        self.mod.avisos.clear()

        def dns_falso(nombre, tipo):
            return respuestas.get((nombre, tipo), (3, []))

        def pide_falso(url):
            if rdap is not None and "rdap" in url:
                return rdap
            raise self.mod.SinRed("sin red en el test")

        salida = io.StringIO()
        with mock.patch.object(self.mod, "dns", dns_falso), mock.patch.object(
            self.mod, "pide", pide_falso
        ), redirect_stdout(salida):
            self.mod.correo()
        return salida.getvalue(), list(self.mod.fallos), list(self.mod.avisos)

    # ── correo ───────────────────────────────────────────────────────────────

    def test_dmarc_ausente_es_un_fallo_con_el_valor_a_pegar(self):
        # Con SPF sólo (sin DKIM ni DMARC) hay dos fallos: se comprueba el de
        # DMARC, no cuántos hay, que depende del resto de la zona.
        salida, fallos, _ = self.prepara({("urukais.com", "TXT"): (0, ["v=spf1 ~all"])})
        self.assertTrue(any("DMARC" in f for f in fallos), fallos)
        self.assertIn("v=DMARC1", salida, "el mensaje debe traer el valor para copiar")

    def test_si_no_se_puede_preguntar_no_se_afirma_que_falta(self):
        """El error de la primera versión: sin red, no se acusa a nadie."""
        salida, fallos, avisos = self.prepara({("urukais.com", "TXT"): (None, [])})
        self.assertEqual(fallos, [], "sin conexión no es un fallo del dominio")
        self.assertTrue(avisos)

    def test_servfail_no_se_confunde_con_nxdomain(self):
        """dns() devuelve None para lo que no sea NOERROR/NXDOMAIN."""
        self.assertEqual(self.mod.NOERROR, 0)
        self.assertEqual(self.mod.NXDOMAIN, 3)
        with mock.patch.object(
            self.mod, "pide", lambda url: {"Status": 2, "Answer": []}  # SERVFAIL
        ):
            estado, respuestas = self.mod.dns("_dmarc.urukais.com", "TXT")
        self.assertIsNone(estado, "un SERVFAIL no dice nada del dominio")
        self.assertEqual(respuestas, [])

    def test_dmarc_valido_no_es_fallo_y_avisa_de_p_none(self):
        salida, fallos, _ = self.prepara(
            {
                ("urukais.com", "TXT"): (0, ["v=spf1 include:mx.ovh.com ~all"]),
                ("_dmarc.urukais.com", "TXT"): (0, ["v=DMARC1; p=none; rua=mailto:x@y"]),
                ("ovhmo-selector-1._domainkey.urukais.com", "CNAME"): (0, ["x.dkim.mail.ovh.net."]),
            }
        )
        self.assertEqual(fallos, [])
        self.assertIn("p=quarantine", salida, "debe sugerir endurecer cuando no haya fallos")

    # ── dominio ──────────────────────────────────────────────────────────────

    def test_renovacion_pagada_pendiente_de_propagarse_no_grita(self):
        """El caso de hoy: factura pagada hasta 2027, registro aún en 2026."""
        rdap = {
            "events": [
                {"eventAction": "expiration", "eventDate": "2026-12-03T23:04:30Z"},
                {"eventAction": "registrar expiration", "eventDate": "2027-12-03T00:04:36+01:00"},
            ]
        }
        with mock.patch.object(self.mod, "pide", lambda url: rdap), mock.patch.object(
            self.mod, "dns", lambda n, t: (0, ["dns200.anycast.me", "ns200.anycast.me"])
        ), redirect_stdout(io.StringIO()):
            self.mod.fallos.clear()
            self.mod.avisos.clear()
            self.mod.dominio()
        salida_avisos = " ".join(self.mod.avisos)
        self.assertEqual(self.mod.fallos, [], "una renovación pagada no es un fallo")
        self.assertIn("2027", salida_avisos)

    def test_sin_renovacion_y_cerca_de_caducar_es_un_fallo(self):
        rdap = {"events": [{"eventAction": "expiration", "eventDate": "2026-12-03T23:04:30Z"}]}
        with mock.patch.object(self.mod, "pide", lambda url: rdap), mock.patch.object(
            self.mod, "dns", lambda n, t: (0, ["dns200.anycast.me"])
        ), redirect_stdout(io.StringIO()):
            self.mod.fallos.clear()
            self.mod.avisos.clear()
            self.mod.dominio()
        # Tres días vista: tiene que gritar.
        self.assertTrue(any("caduca" in f for f in self.mod.fallos))

    # ── webs ─────────────────────────────────────────────────────────────────

    PAGES = ["185.199.108.153", "185.199.109.153", "185.199.110.153", "185.199.111.153"]
    TODO_BIEN = {
        ("libro.urukais.com", "CNAME"): (0, ["urukaisk-maker.github.io."]),
        ("urukais.com", "A"): (0, PAGES),
        ("www.urukais.com", "CNAME"): (0, ["urukaisk-maker.github.io."]),
    }
    PORTADA = "<title>Manuel Casimiro Carrasco — Urukais</title>"

    def prepara_web(self, respuestas: dict, html: str = "", error: Exception | None = None):
        """Fija DNS y HTTPS; devuelve (salida, fallos, avisos) de web()."""
        self.mod.fallos.clear()
        self.mod.avisos.clear()

        class Respuesta:
            def __init__(self, texto: str) -> None:
                self.bytes = texto.encode("utf-8")

            def read(self, n: int = -1) -> bytes:
                return self.bytes[:n] if n and n > 0 else self.bytes

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

        def dns_falso(nombre, tipo):
            return respuestas.get((nombre, tipo), (0, []))

        def urlopen_falsa(peticion, timeout=None):
            if error is not None:
                raise error
            return Respuesta(html)

        salida = io.StringIO()
        # web() sólo usa dns() y urllib; pide() no llega a llamarse.
        with mock.patch.object(self.mod, "dns", dns_falso), mock.patch.object(
            self.mod.urllib.request, "urlopen", urlopen_falsa
        ), redirect_stdout(salida):
            self.mod.web()
        return salida.getvalue(), list(self.mod.fallos), list(self.mod.avisos)

    def test_portada_en_github_pages_y_www_cname_esta_todo_bien(self):
        _, fallos, avisos = self.prepara_web(self.TODO_BIEN, html=self.PORTADA)
        self.assertEqual(fallos, [], fallos)
        self.assertEqual(avisos, [], avisos)

    def test_raiz_en_el_hosting_de_ovh_es_fallo_y_dice_que_cambiar(self):
        """El caso de hoy: OVH no da el alojamiento gratuito y la raíz sigue en su IP."""
        respuestas = {
            **self.TODO_BIEN,
            ("urukais.com", "A"): (0, ["213.186.33.5"]),
            ("www.urukais.com", "CNAME"): (0, []),
            ("www.urukais.com", "A"): (0, ["213.186.33.5"]),
        }
        salida, fallos, _ = self.prepara_web(respuestas, html="<html>Site en construction</html>")
        self.assertTrue(any("no apunta a GitHub Pages" in f for f in fallos), fallos)
        self.assertTrue(any("CNAME" in f for f in fallos), "www también hay que cambiarlo")
        self.assertIn("213.186.33.5", salida, "debe nombrar la IP equivocada")
        self.assertIn("185.199.108.153", salida, "debe decir las IP que poner")

    def test_falta_una_ip_de_pages_es_aviso_no_fallo(self):
        respuestas = {**self.TODO_BIEN, ("urukais.com", "A"): (0, self.PAGES[:1])}
        _, fallos, avisos = self.prepara_web(respuestas, html=self.PORTADA)
        self.assertEqual(fallos, [], fallos)
        self.assertTrue(any("IP de GitHub Pages" in a for a in avisos), avisos)

    def test_www_apunta_a_otro_sitio_es_fallo(self):
        respuestas = {**self.TODO_BIEN, ("www.urukais.com", "CNAME"): (0, ["otro.example.com."])}
        _, fallos, _ = self.prepara_web(respuestas, html=self.PORTADA)
        self.assertTrue(any("www.urukais.com" in f for f in fallos), fallos)
        self.assertFalse(any("urukais.com no apunta" in f for f in fallos), "la raíz está bien")

    def test_https_caido_es_aviso_no_fallo(self):
        """Antes del certificado de Pages, HTTPS falla sin que nadie haya hecho nada mal."""
        _, fallos, avisos = self.prepara_web(
            self.TODO_BIEN, error=self.mod.urllib.error.URLError("CERTIFICATE_VERIFY_FAILED")
        )
        self.assertEqual(fallos, [], fallos)
        self.assertTrue(avisos and all("HTTPS" in a for a in avisos), avisos)

    # ── robustez ─────────────────────────────────────────────────────────────

    def test_el_script_entero_no_revienta_sin_red(self):
        with mock.patch.object(self.mod, "pide", mock.Mock(side_effect=self.mod.SinRed("sin red"))), \
             mock.patch.object(self.mod, "dns", lambda n, t: (None, [])), \
             redirect_stdout(io.StringIO()):
            self.mod.fallos.clear()
            self.mod.avisos.clear()
            self.mod.dominio()
            self.mod.correo()
            self.mod.web()
        self.assertEqual(self.mod.fallos, [], "sin red no hay nada que reprochar al dominio")


if __name__ == "__main__":
    unittest.main()
