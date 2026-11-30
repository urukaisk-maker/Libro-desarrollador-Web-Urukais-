#!/usr/bin/env python3
"""Añade el registro DMARC a la zona DNS de OVH y recarga la zona.

Por qué existe
--------------
DMARC es un registro TXT. Escribirlo en el panel son dos minutos, pero hay dos
trampas que un curl a mano no te cuenta:

  1. Crear el registro **no basta**: la zona hay que recargarla
     (`POST /domain/zone/{zona}/refresh`) o el registro se queda escrito y sin
     publicar. Un `curl` suelto te deja ahí, creyendo que está hecho.
  2. Si el registro ya existe, crearlo otra vez da error y no dice si el que
     había era el bueno. Este script mira antes y es idempotente.

Cómo se autentica
-----------------
Con las tres claves de la API clásica de OVH, leídas del entorno. Nunca se
escriben en el disco ni se piden por argumentos: los argumentos quedan en el
historial del shell y en `ps`.

    export OVH_APPLICATION_KEY=...
    export OVH_APPLICATION_SECRET=...
    export OVH_CONSUMER_KEY=...

Crea las claves restringidas a la zona DNS (y no a toda la cuenta) en:
https://api.ovh.com/createToken/?GET=/domain/zone/*&POST=/domain/zone/*&PUT=/domain/zone/*&DELETE=/domain/zone/*

Uso
---
    python3 deploy/dmarc.py --seco    # sólo enseña qué haría
    python3 deploy/dmarc.py           # lo hace
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request

ZONA = "urukais.com"
SUBDOMINIO = "_dmarc"
VALOR = "v=DMARC1; p=none; rua=mailto:urukais@gmail.com; adkim=r; aspf=r"
CLAVES = ("OVH_APPLICATION_KEY", "OVH_APPLICATION_SECRET", "OVH_CONSUMER_KEY")


def cliente():
    """Crea el cliente de OVH con las claves del entorno."""
    faltan = [c for c in CLAVES if not os.environ.get(c)]
    if faltan:
        print(
            "Faltan variables de entorno: " + ", ".join(faltan) + "\n"
            "Míralas arriba, en la cabecera de este script.",
            file=sys.stderr,
        )
        raise SystemExit(2)
    try:
        import ovh  # noqa: PLC0415  (import perezoso: --seco no lo necesita)
    except ImportError:
        print("Falta el paquete: python3 -m pip install ovh", file=sys.stderr)
        raise SystemExit(2) from None
    return ovh.Client(
        endpoint=os.environ.get("OVH_ENDPOINT", "ovh-eu"),
        application_key=os.environ["OVH_APPLICATION_KEY"],
        application_secret=os.environ["OVH_APPLICATION_SECRET"],
        consumer_key=os.environ["OVH_CONSUMER_KEY"],
    )


def registros_existentes(api) -> list[dict]:
    """Los TXT que ya hay en `_dmarc`."""
    ids = api.get(f"/domain/zone/{ZONA}/record", fieldType="TXT", subDomain=SUBDOMINIO)
    return [api.get(f"/domain/zone/{ZONA}/record/{i}") for i in ids]


def dmarc_publicado() -> str | None:
    """Lo que dice el DNS público ahora mismo (None si no existe).

    Se pregunta a dns.google porque es lo que verá el mundo, no lo que OVH
    cree tener en su base de datos.
    """
    url = f"https://dns.google/resolve?name={SUBDOMINIO}.{ZONA}&type=TXT"
    try:
        with urllib.request.urlopen(
            urllib.request.Request(url, headers={"User-Agent": "dmarc/1.0"}), timeout=20
        ) as r:
            datos = json.loads(r.read().decode("utf-8"))
    except (OSError, ValueError) as error:
        return f"(no se pudo comprobar: {error})"
    if datos.get("Status") == 3:
        return None
    for respuesta in datos.get("Answer", []):
        texto = respuesta.get("data", "").strip('"')
        if "v=DMARC1" in texto:
            return texto
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Crea el DMARC de urukais.com en OVH.")
    parser.add_argument("--seco", action="store_true", help="no cambia nada")
    args = parser.parse_args()

    print(f"Zona:      {ZONA}")
    print(f"Registro:  {SUBDOMINIO}  TXT")
    print(f"Valor:     {VALOR}\n")

    antes = dmarc_publicado()
    print(f"DMARC publicado ahora: {antes or 'no existe'}")
    if antes and "v=DMARC1" in antes:
        print("\nYa está puesto: no hay nada que hacer.")
        return 0

    if args.seco:
        print("\n(seco) Añadiría el TXT y recargaría la zona. No se ha cambiado nada.")
        return 0

    api = cliente()

    try:
        existentes = registros_existentes(api)
    except Exception as error:  # noqa: BLE001  (ovh lanza de todo)
        # Lo más probable, con diferencia: sin red, o las claves mal.
        print(
            f"\nNo se pudo hablar con la API de OVH:\n  {error}\n\n"
            "Comprueba la conexión y que las tres claves son de "
            "https://api.ovh.com/createToken/ (endpoint ovh-eu).",
            file=sys.stderr,
        )
        return 2

    if existentes:
        print(f"Ya hay {len(existentes)} TXT en {SUBDOMINIO}, no se tocan:")
        for r in existentes:
            print(f"  · {r.get('target', '')}")
    else:
        nuevo = api.post(
            f"/domain/zone/{ZONA}/record",
            fieldType="TXT",
            subDomain=SUBDOMINIO,
            target=VALOR,
            ttl=3600,
        )
        print(f"Creado el registro TXT {nuevo}.")

    # Sin esto el registro existe en la base de datos y no en el DNS.
    tarea = api.post(f"/domain/zone/{ZONA}/refresh")
    print(f"Zona recargada (tarea {tarea}).")

    print("\nComprobando por DNS público (puede tardar unos minutos)…")
    for intento in range(10):
        publicado = dmarc_publicado()
        if publicado and "v=DMARC1" in publicado:
            print(f"  ✓ {publicado}")
            return 0
        print(f"  · intento {intento + 1}/10, aún no aparece")
        import time

        time.sleep(15)

    print(
        "  Todavía no aparece. No es un fallo: la propagación puede tardar.\n"
        "  Vuelve a mirar con: python3 scripts/estado-dominio.py",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
