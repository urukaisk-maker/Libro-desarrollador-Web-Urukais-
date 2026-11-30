#!/usr/bin/env python3
"""Estado del dominio, del correo y del libro, sacado de fuentes públicas.

Por qué existe
--------------
Verificar el dominio a mano es consultar cuatro sitios distintos y comparar
fechas de memoria. Nos acaba de pasar: la factura del 29 de noviembre dice que
el dominio está renovado y el registro dice que caduca el 3 de diciembre. Las
dos cosas eran ciertas (el registro lleva su propio plazo de propagación), pero
sin mirar los dos sitios a la vez parece que alguien miente.

Qué comprueba
-------------
  1. Caducidad del dominio, en los dos sitios donde consta.
  2. Correo: SPF, DKIM y DMARC. La gracia no es tener las tres, es saber cuál
     falta.
  3. El libro: que libro.urukais.com apunte a GitHub Pages.
  4. urukais.com: si ya sirve la portada o sigue la página de OVH.

Sin dependencias: DNS por la API JSON de dns.google y RDAP en JSON. Nada que
instalar, y se puede lanzar desde cualquier máquina.

Uso
---
    python3 scripts/estado-dominio.py
    python3 scripts/estado-dominio.py --estricto   # rc=1 si algo está mal
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

SIN_DEPENDENCIAS = "python3 scripts/estado-dominio.py"

VERDE, ROJO, AMBAR, AZUL, GRIS, FIN = (
    "\033[32m",
    "\033[31m",
    "\033[33m",
    "\033[36m",
    "\033[90m",
    "\033[0m",
)

fallos: list[str] = []
avisos: list[str] = []


def titulo(texto: str) -> None:
    print(f"\n{AZUL}{texto}{FIN}")


def bien(texto: str) -> None:
    print(f"  {VERDE}✓{FIN} {texto}")


def mal(texto: str, detalle: str = "") -> None:
    fallos.append(texto)
    print(f"  {ROJO}✗{FIN} {texto}" + (f"\n      {GRIS}{detalle}{FIN}" if detalle else ""))


def ojo(texto: str, detalle: str = "") -> None:
    avisos.append(texto)
    print(f"  {AMBAR}!{FIN} {texto}" + (f"\n      {GRIS}{detalle}{FIN}" if detalle else ""))


class SinRed(Exception):
    """No se ha podido consultar. Se distingue de «el registro no existe»."""


def pide(url: str) -> dict:
    peticion = urllib.request.Request(url, headers={"User-Agent": "estado-dominio/1.0"})
    try:
        with urllib.request.urlopen(peticion, timeout=20) as respuesta:
            return json.loads(respuesta.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise SinRed(str(error)) from error
    except json.JSONDecodeError as error:
        raise SinRed(f"respuesta que no es JSON: {error}") from error


#: Códigos DNS que dicen algo del dominio. El resto (SERVFAIL, REFUSED, el -1
#: de una respuesta rara) sólo dicen que no se pudo preguntar.
NOERROR, NXDOMAIN = 0, 3


def dns(nombre: str, tipo: str) -> tuple[int | None, list[str]]:
    """Devuelve (código de estado DNS, respuestas). None = no se pudo preguntar.

    La diferencia importa y me costó una acusación falsa: un NXDOMAIN en
    `_dmarc` es un fallo del correo; un SERVFAIL no es fallo de nadie. Si se
    confunden, el script dice «falta DMARC» cuando lo que falta es conexión.
    """
    for intento in range(2):  # dns.google devuelve 429 si se le pregunta mucho
        try:
            datos = pide(f"https://dns.google/resolve?name={nombre}&type={tipo}")
        except SinRed:
            if intento == 0:
                time.sleep(0.6)
                continue
            return None, []
        estado = datos.get("Status", -1)
        if estado not in (NOERROR, NXDOMAIN):
            return None, []
        return estado, [a.get("data", "") for a in datos.get("Answer", [])]
    return None, []


def dias_hasta(cuando: datetime) -> int:
    return (cuando - datetime.now(timezone.utc)).days


def fecha(iso: str) -> datetime:
    return datetime.fromisoformat(iso.replace("Z", "+00:00"))


def dominio() -> None:
    titulo("1. El dominio")

    # El registro es la verdad de arriba del todo, pero sólo se entera cuando el
    # registrador le comunica la renovación. Los dos datos pueden discrepar unos
    # días sin que nadie haya hecho nada mal.
    try:
        rdap = pide("https://rdap.ovh.com/domain/URUKAIS.COM")
        eventos = {e["eventAction"]: e["eventDate"] for e in rdap.get("events", [])}
    except (SinRed, KeyError) as error:
        ojo("No se ha podido consultar el registro (RDAP de OVH)", str(error))
        eventos = {}

    caduca_registro = fecha(eventos["expiration"]) if eventos.get("expiration") else None
    renovado_hasta = fecha(eventos["registrar expiration"]) if eventos.get("registrar expiration") else None

    if caduca_registro:
        quedan = dias_hasta(caduca_registro)
        if renovado_hasta and renovado_hasta > caduca_registro:
            # Es el caso normal tras renovar: OVH ya lo tiene pagado hasta 2027 y
            # el registro aún muestra 2026 mientras se propaga.
            ojo(
                f"Registro {caduca_registro:%d %b %Y} · OVH lo tiene hasta {renovado_hasta:%d %b %Y}",
                "renovación pagada, pendiente de reflejarse arriba. Revisar en unos días.",
            )
        elif quedan < 30:
            mal(f"El dominio caduca en {quedan} días ({caduca_registro:%d %b %Y})",
                "renovar ya: perder el dominio es perder libro., el correo y la marca")
        else:
            bien(f"El dominio caduca el {caduca_registro:%d %b %Y} ({quedan} días)")

    estado_ns, ns = dns("urukais.com", "NS")
    if estado_ns is None:
        ojo("Sin conexión para consultar los nameservers")
    elif len(ns) >= 2:
        bien(f"Nameservers: {', '.join(sorted(ns))}")
    else:
        mal("El dominio no tiene nameservers: nada de lo demás puede funcionar aquí")

    try:
        verisign = pide("https://rdap.verisign.com/com/v1/domain/urukais.com")
        estados = verisign.get("status", [])
        if "client transfer prohibited" in estados:
            bien("Transferencia bloqueada (no se lo llevan sin pedirlo)")
    except SinRed as error:
        ojo("No se ha podido consultar el registro raíz (Verisign)", str(error))


def correo() -> None:
    titulo("2. El correo")

    estado_txt, txt = dns("urukais.com", "TXT")
    spf = [t for t in txt if "v=spf1" in t]
    if estado_txt is None:
        ojo("Sin conexión para consultar el correo")
        return
    if spf:
        bien(f"SPF: {spf[0][:60]}")
    else:
        mal("Sin SPF: cualquiera puede falsificar el remitente con tu dominio")

    dkims, sin_preguntar = [], False
    for selector in ("ovhmo-selector-1", "ovhmo-selector-2", "default", "mail"):
        nombre = f"{selector}._domainkey.urukais.com"
        estado_c, cname = dns(nombre, "CNAME")
        estado_t, t = dns(nombre, "TXT")
        if estado_c is None or estado_t is None:
            sin_preguntar = True
        if cname or any("DKIM" in x for x in t):
            dkims.append(selector)
    if dkims:
        bien(f"DKIM activo ({', '.join(dkims)})")
    elif sin_preguntar:
        # No se acusa a nadie sin haber podido preguntar: es la misma regla
        # que con DMARC, y cuesta la misma línea.
        ojo("No se ha podido preguntar por DKIM: no se afirma nada")
    else:
        mal(
            "Sin DKIM: el correo sale sin firmar y acabará en spam",
            "en OVH: Correo → urukais.com → Correos → DKIM. OVH genera el "
            "registro ya calculado; hay que copiarlo tal cual en la zona DNS.",
        )

    estado, txt = dns("_dmarc.urukais.com", "TXT")
    dmarc = [t for t in txt if "v=DMARC1" in t]
    if estado is None:
        ojo("No se ha podido preguntar por DMARC: no se afirma nada")
    elif dmarc:
        bien(f"DMARC: {dmarc[0][:70]}")
        if "p=none" in dmarc[0]:
            print(f"      {GRIS}p=none: sólo observa. Cuando no haya fallos, subir a p=quarantine.{FIN}")
    elif estado == 3:
        mal(
            "Falta DMARC (el registro _dmarc no existe)",
            "en OVH: Zona DNS → añadir TXT, subdominio _dmarc, valor "
            '"v=DMARC1; p=none; rua=mailto:urukais@gmail.com; adkim=r; aspf=r"',
        )
    else:
        mal("El registro _dmarc existe pero no tiene un DMARC válido")


def web() -> None:
    titulo("3. Las webs")

    estado, cname = dns("libro.urukais.com", "CNAME")
    if estado is None:
        ojo("Sin conexión para consultar las webs")
        return
    if any("github.io" in c for c in cname):
        bien(f"libro.urukais.com → {cname[0]}")
    else:
        mal("libro.urukais.com no apunta a GitHub Pages", str(cname))

    estado_a, a = dns("urukais.com", "A")
    _, www = dns("www.urukais.com", "A")
    if estado_a is None:
        ojo("No se ha podido preguntar por la IP de urukais.com")
    elif a and www and a == www:
        bien(f"urukais.com y www → {', '.join(a)}")
    elif not a:
        mal("urukais.com no tiene dirección IP")
    else:
        ojo(f"urukais.com y www no coinciden: {a} / {www}")

    # Qué sirve hoy urukais.com. Lo de OVH se reconoce por su página de cortesía.
    for host in ("urukais.com", "www.urukais.com"):
        try:
            peticion = urllib.request.Request(f"https://{host}/", headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(peticion, timeout=15) as respuesta:
                html = respuesta.read(4000).decode("utf-8", "replace")
            if "Site en construction" in html or "__ovh" in html:
                ojo(f"{host} sirve la página de cortesía de OVH",
                    "el alojamiento está activo y vacío: falta subir la portada por FTP")
            elif "Manuel Casimiro" in html or "Urukais" in html:
                bien(f"{host} ya sirve la portada")
            else:
                ojo(f"{host} sirve algo, pero no parece la portada")
        except (urllib.error.URLError, OSError) as error:
            ojo(f"{host} no responde desde aquí", str(error))


def main() -> int:
    parser = argparse.ArgumentParser(description="Estado del dominio, el correo y las webs.")
    parser.add_argument(
        "--estricto",
        action="store_true",
        help="devuelve 1 si hay algo roto (los avisos no cuentan)",
    )
    args = parser.parse_args()

    print(f"{GRIS}{SIN_DEPENDENCIAS} · {datetime.now():%d/%m/%Y %H:%M}{FIN}")
    dominio()
    correo()
    web()

    titulo("Resumen")
    if fallos:
        print(f"  {ROJO}{len(fallos)} cosa(s) que arreglar{FIN}:")
        for f in fallos:
            print(f"    · {f}")
    if avisos:
        print(f"  {AMBAR}{len(avisos)} aviso(s){FIN}:")
        for a in avisos:
            print(f"    · {a}")
    if not fallos and not avisos:
        print(f"  {VERDE}Todo en orden.{FIN}")

    return 1 if (fallos and args.estricto) else 0


if __name__ == "__main__":
    sys.exit(main())
