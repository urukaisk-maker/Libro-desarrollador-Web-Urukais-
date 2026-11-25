#!/usr/bin/env bash
set -e

AGENTE="$1"
TAREA="$2"
MODELO="${3:-openai/gpt-oss-120b}"

if [ -z "$AGENTE" ] || [ -z "$TAREA" ]; then
  echo "Uso: ./.claude/agente.sh <analista|actualizador|practica|ui|qa> \"tarea\" [modelo]"
  exit 1
fi

FICHERO=".claude/agents/${AGENTE}.md"
if [ ! -f "$FICHERO" ]; then
  echo "No existe el agente: $FICHERO"
  exit 1
fi

case "$AGENTE" in
  analista)
    TOOLS="read"
    ;;
  qa)
    TOOLS="read"
    echo "▶ Ejecutando mkdocs build --strict..."
    .venv/bin/mkdocs build --strict > /tmp/mkdocs_full.log 2>&1 || true
    grep -E "WARNING|ERROR|unrecognized" /tmp/mkdocs_full.log | head -n 30 > /tmp/mkdocs_qa.log || true
    TAREA="${TAREA} (El resumen del build está en /tmp/mkdocs_qa.log)."
    ;;
  actualizador|practica|ui)
    TOOLS="read,write,edit"
    ;;
esac

jcode --provider groq -m "$MODELO" --tools "$TOOLS" run \
  "Lee ${FICHERO}. Actúa estrictamente como el agente ${AGENTE} (tuteo en español de España, bloques de código con lenguaje). Tarea: ${TAREA}"
