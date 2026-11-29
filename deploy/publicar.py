#!/usr/bin/env python3
"""
Publica urukais.com en el alojamiento gratuito de OVH.

El alojamiento gratuito de OVH (100 MB, incluido con el dominio) no tiene CI ni
Git: se sube por FTP. Este script sube `deploy/urukais.com/` desde tu ordenador,
que es el único sitio desde el que se puede llegar a ese servidor.

Uso
---
    python3 deploy/publicar.py --host ftp.cluster0XX.hosting.ovh.net --usuario LOGIN

La contraseña se pide por consola (no se guarda en ningún sitio y no queda en el
historial del shell). El host y el usuario están en el correo de activación de
OVH, o en el panel: Web Cloud → Alojamientos → tu alojamiento → FTP-SSH.

Opciones
--------
    --seco        enseña qué haría, sin subir nada
    --destino     carpeta remota (por defecto: www)

Por qué no uso `lftp` ni `rsync`: no están garantizados en Windows, macOS ni
Linux. Solo se necesita Python 3 y su librería estándar.
"""

from __future__ import annotations

import argparse
import ftplib
import getpass
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent / "urukais.com"

# Ficheros que no queremos publicar nunca.
IGNORAR = {".DS_Store", "Thumbs.db", "desktop.ini"}

TIPOS = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".ico": "image/x-icon",
    ".xml": "application/xml",
    ".txt": "text/plain; charset=utf-8",
    ".json": "application/json",
}


def ficheros_locales():
    """Todos los ficheros a publicar, en orden estable."""
    if not RAIZ.is_dir():
        sys.exit(f"[error] No encuentro {RAIZ}")
    for ruta in sorted(RAIZ.rglob("*")):
        if ruta.is_file() and ruta.name not in IGNORAR:
            yield ruta


def sube(ftp: ftplib.FTP, local: Path, destino: str, seco: bool) -> None:
    remoto = destino.rstrip("/") + "/" + local.relative_to(RAIZ).as_posix()
    extension = local.suffix.lower()
    datos = local.read_bytes()

    print(f"  {'(seco) ' if seco else ''}{remoto}  [{len(datos) / 1024:.0f} KB]")
    if seco:
        return

    # `storbinary` con BytesIO evita abrir el fichero en modo binario y olvidarse
    # de cerrarlo; además permite reintentar sin volver a leer del disco.
    from io import BytesIO

    ftp.storbinary(f"STOR {remoto}", BytesIO(datos))


def main() -> int:
    parser = argparse.ArgumentParser(description="Sube urukais.com por FTP a OVH.")
    parser.add_argument("--host", required=True, help="p. ej. ftp.cluster012.hosting.ovh.net")
    parser.add_argument("--usuario", required=True, help="login FTP (suele terminar en -ovh)")
    parser.add_argument("--destino", default="www", help="carpeta remota (por defecto: www)")
    parser.add_argument("--seco", action="store_true", help="no sube nada, solo lo enseña")
    args = parser.parse_args()

    lista = list(ficheros_locales())
    if not lista:
        sys.exit(f"[error] No hay nada que publicar en {RAIZ}")

    total = sum(f.stat().st_size for f in lista)
    print(f"Voy a publicar {len(lista)} fichero(s), {total / 1024:.0f} KB en total.")
    print(f"Origen: {RAIZ}")
    print(f"Destino: {args.host}:{args.destino}/\n")

    if args.seco:
        for f in lista:
            sube(None, f, args.destino, seco=True)
        print("\nModo seco: no se ha subido nada.")
        return 0

    password = getpass.getpass(f"Contraseña FTP de {args.usuario}: ")

    try:
        with ftplib.FTP_TLS(args.host, timeout=30) as ftp:
            ftp.login(args.usuario, password)
            ftp.prot_p()          # cifra también el canal de datos
            ftp.cwd(args.destino)
            for f in lista:
                sube(ftp, f, args.destino, seco=False)
    except ftplib.all_errors as exc:
        print(f"\n[error] {exc}", file=sys.stderr)
        print(
            "Revisa el host y el usuario del correo de activación de OVH, y que la\n"
            "contraseña sea la del FTP (no la del panel). Si el servidor no admite\n"
            "FTPS, cambia la línea por `ftplib.FTP(...)` — sin la S — a sabiendas de\n"
            "que entonces la contraseña viaja sin cifrar.",
            file=sys.stderr,
        )
        return 1

    print("\nHecho. Abre https://urukais.com/ y compruébalo.")
    print("Si ves la página vieja, espera un minuto: el manifiesto del alojamiento")
    print("tarda en refrescarse. No es la caché del navegador.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
