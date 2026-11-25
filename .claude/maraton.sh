#!/usr/bin/env bash
# Maratón nocturno: recorre capítulos sin repetir, alternando 120b y 20b

MAX_CAPS="${1:-20}"
PAUSA="${2:-150}"
LOG="/tmp/urukais_maraton_$(date +%Y%m%d_%H%M).log"

if [ -z "$GROQ_API_KEY" ]; then
  echo "❌ Falta GROQ_API_KEY."
  exit 1
fi

if [ -n "$(git status --porcelain)" ]; then
  echo "❌ Tienes cambios sin guardar en git."
  exit 1
fi

RAMA=$(git branch --show-current)
if [ "$RAMA" = "master" ] || [ "$RAMA" = "main" ]; then
  RAMA="bot/maraton-$(date +%Y%m%d-%H%M)"
  git checkout -b "$RAMA"
fi

echo "🌙 Maratón en rama $RAMA | Meta: $MAX_CAPS caps | Pausa: ${PAUSA}s | Log: $LOG" | tee -a "$LOG"

HECHOS=0
FALLOS=0
PROCESADOS=0
SKIPS=0

CAPS=$(wc -w docs/capitulos/*.md | grep -v " total$" | sort -n | awk '{print $2}')

for CAP in $CAPS; do
  [ "$PROCESADOS" -ge "$MAX_CAPS" ] && break

  # Salta los capítulos ya mejorados en esta rama respecto a master
  if git log master..HEAD --name-only --pretty=format: | grep -qx "$CAP"; then
    echo "⏭ Saltando $CAP (ya mejorado en esta rama)" | tee -a "$LOG"
    continue
  fi

  PROCESADOS=$((PROCESADOS + 1))
  echo "" | tee -a "$LOG"
  echo "▶ [$PROCESADOS/$MAX_CAPS - $(date +%H:%M:%S)] Procesando $CAP..." | tee -a "$LOG"

  if [ $((PROCESADOS % 2)) -eq 1 ]; then
    M1="openai/gpt-oss-120b"
    M2="openai/gpt-oss-20b"
  else
    M1="openai/gpt-oss-20b"
    M2="openai/gpt-oss-120b"
  fi

  PROMPT="Lee .claude/agents/actualizador.md y ${CAP}. En español de España (tuteo), enriquece ${CAP} añadiendo una sección útil que falte (ejemplo práctico moderno, errores comunes o buenas prácticas) con bloques de código con lenguaje declarado. NO borres lo existente. Usa edit una sola vez y responde solo HECHO."

  jcode --provider groq -m "$M1" --tools read,edit run "$PROMPT" >> "$LOG" 2>&1 || true

  if git diff --quiet "$CAP"; then
    echo "↻ $M1 sin cambios; probando respaldo $M2 en 15s..." | tee -a "$LOG"
    sleep 15
    jcode --provider groq -m "$M2" --tools read,edit run "$PROMPT" >> "$LOG" 2>&1 || true
  fi

  if git diff --quiet "$CAP"; then
    SKIPS=$((SKIPS + 1))
    echo "⚠ Sin cambios en $CAP (racha de fallos: $SKIPS/4)" | tee -a "$LOG"
    if [ "$SKIPS" -ge 4 ]; then
      echo "🛑 Cuota diaria probablemente agotada. Parada limpia." | tee -a "$LOG"
      break
    fi
    sleep "$PAUSA"
    continue
  fi

  SKIPS=0
  echo "🔍 Validando mkdocs build --strict..." | tee -a "$LOG"
  if NO_MKDOCS_2_WARNING=1 .venv/bin/mkdocs build --strict >> "$LOG" 2>&1; then
    git add "$CAP"
    git commit -m "docs(bot): mejora $(basename "$CAP" .md)" >> "$LOG" 2>&1
    HECHOS=$((HECHOS + 1))
    echo "✅ Guardado commit para $CAP" | tee -a "$LOG"
  else
    git checkout -- "$CAP"
    FALLOS=$((FALLOS + 1))
    echo "❌ Build roto en $CAP — revertido automáticamente" | tee -a "$LOG"
  fi

  echo "⏳ Durmiendo ${PAUSA}s..." | tee -a "$LOG"
  sleep "$PAUSA"
done

echo "" | tee -a "$LOG"
echo "🌅 Fin del maratón: $HECHOS mejorados | $FALLOS revertidos" | tee -a "$LOG"
echo "👉 Revisa mañana: git log master..HEAD --stat" | tee -a "$LOG"
