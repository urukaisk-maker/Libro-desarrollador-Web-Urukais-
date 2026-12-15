#!/usr/bin/env bash
# Arranca el libro y la portada en el ordenador del lector, sin instalar nada
# globalmente. Detener con Ctrl+C cierra ambos servidores.
set -euo pipefail
cd "$(dirname "$0")"

LIBRO=${URUKAIS_PUERTO_LIBRO:-8000}
PORTADA=${URUKAIS_PUERTO_PORTADA:-8001}

if ! command -v python3 >/dev/null 2>&1; then
  echo 'Necesitas Python 3 para ejecutar el proyecto.' >&2
  exit 1
fi

# No sobrescribir ni detener otros servicios locales que use el lector.
python3 - "$LIBRO" "$PORTADA" <<'PY'
import socket
import sys

puertos = sys.argv[1:]
try:
    numeros = [int(valor) for valor in puertos]
    if len(set(numeros)) != 2 or any(not 1 <= numero <= 65535 for numero in numeros):
        raise ValueError
except ValueError:
    sys.exit("Los dos puertos deben ser distintos y estar entre 1 y 65535.")
for puerto in numeros:
    with socket.socket() as servidor:
        try:
            servidor.bind(("127.0.0.1", puerto))
        except OSError:
            sys.exit(f"El puerto {puerto} está ocupado. Cierra el programa que lo usa o elige otro con URUKAIS_PUERTO_LIBRO y URUKAIS_PUERTO_PORTADA.")
PY

if [ ! -x .venv/bin/python ]; then
  echo 'Preparando entorno virtual de Python...'
  python3 -m venv .venv
fi

echo 'Instalando las dependencias del libro en .venv (puede tardar unos minutos)...'
.venv/bin/python -m pip install -r requirements.txt

python3 -m http.server "$PORTADA" --bind 127.0.0.1 --directory deploy/urukais.com &
pid_portada=$!
trap 'kill "$pid_portada" 2>/dev/null || true' EXIT

printf '\nLibro:   http://localhost:%s/\nPortada: http://localhost:%s/\n' "$LIBRO" "$PORTADA"
echo 'Espera a que MkDocs indique que el servidor está listo. Deja esta terminal abierta; Ctrl+C para detenerlo.'
.venv/bin/python -m mkdocs serve --dev-addr "127.0.0.1:$LIBRO"
