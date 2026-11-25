#!/usr/bin/env bash
# Piloto automático nocturno: mejora los N capítulos más cortos con auto-QA

MAX_CAPS="${1:-5}"
PAUSA=75
LOG="/tmp/urukais_noche_$(date +%Y%m%d_%H%M).log"

if [ -z "$GROQ_API_KEY" ]; then
  echo "❌ Falta GROQ_API_KEY. Configúrala antes de lanzar."
  exit 1
fi

if [ -n "$(git status --porcelain)" ]; then
  echo "❌ Tienes cambios sin guardar en git. Haz commit o limpia antes."
  exit 1
fi

RAMA="bot/noche-$(date +%Y%m%d-%H%M)"
git checkout -b "$RAMA"
echo "🌙 Inicio nocturno en rama $RAMA | Log: $LOG" | tee -a "$LOG"

# Elige los MAX_CAPS capítulos con menos palabras (exige mejoras donde más falta hace)
CAPS=$(wc -w docs/capitulos/*.md | grep -v " total$" | sort -n | head -n "$MAX_CAPS" | awk '{print $2}')

HECHOS=0
FALLOS=0

for CAP in $CAPS; do
  echo "" | tee -a "$LOG"
  echo "▶ [$(date +%H:%M:%S)] Procesando $CAP..." | tee -a "$LOG"

  # || true evita que un 429 posterior al edit aborte toda la noche
  jcode --provider groq -m openai/gpt-oss-120b --tools read,edit run \
    "Lee .claude/agents/actualizador.md y ${CAP}. En español de España (tuteo), mejora ${CAP} añadiendo un ejemplo práctico moderno o una sección breve de errores comunes con bloques de código tipados. NO borres lo existente. Usa edit una sola vez y responde solo HECHO." \
    >> "$LOG" 2>&1 || true

  if git diff --quiet "$CAP"; then
    echo "⚠ Sin cambios en $CAP (posible límite de cuota). Reintentando en ${PAUSA}s..." | tee -a "$LOG"
    sleep "$PAUSA"
    continue
  fi

  echo "🔍 Validando mkdocs build --strict..." | tee -a "$LOG"
  if NO_MKDOCS_2_WARNING=1 .venv/bin/mkdocs build --strict >> "$LOG" 2>&1; then
    git add "$CAP"
    git commit -m "docs(bot): enriquece $(basename "$CAP" .md)" >> "$LOG" 2>&1
    HECHOS=$((HECHOS + 1))
    echo "✅ Guardado commit para $CAP" | tee -a "$LOG"
  else
    git checkout -- "$CAP"
    FALLOS=$((FALLOS + 1))
    echo "❌ Build roto en $CAP — cambios revertidos automáticamente" | tee -a "$LOG"
  fi

  echo "⏳ Esperando ${PAUSA}s para limpiar cuota de Groq..." | tee -a "$LOG"
  sleep "$PAUSA"
done

echo "" | tee -a "$LOG"
echo "🌅 Fin del turno nocturno: $HECHOS capítulos mejorados | $FALLOS revertidos" | tee -a "$LOG"
echo "👉 Para revisar mañana: git log master..HEAD --stat" | tee -a "$LOG"
