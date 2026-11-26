#!/usr/bin/env bash
# Versión ligera: lee solo el final de cada archivo para no superar 8000 TPM en capítulos largos

MAX_TAREAS="${1:-30}"
PAUSA="${2:-240}"
LOG="/tmp/urukais_noche_total_$(date +%Y%m%d_%H%M).log"

if [ -z "$GROQ_API_KEY" ]; then echo "❌ Falta GROQ_API_KEY."; exit 1; fi
if [ -n "$(git status --porcelain)" ]; then echo "❌ Tienes cambios sin guardar en git."; exit 1; fi

RAMA=$(git branch --show-current)
if [ "$RAMA" = "master" ] || [ "$RAMA" = "main" ]; then
  RAMA="bot/noche-total-$(date +%Y%m%d-%H%M)"
  git checkout -b "$RAMA"
fi

echo "🌙 Noche total v2 en rama $RAMA | Meta: $MAX_TAREAS | Pausa: ${PAUSA}s | Log: $LOG" | tee -a "$LOG"

HECHOS=0; FALLOS=0; PROCESADOS=0; SKIPS=0
YA_BOT=$(git log --grep="docs(bot):" --name-only --pretty=format: | sort -u)

ejecutar_tarea() {
  local FILE="$1"
  local ROL="$2"
  local PROMPT="$3"

  PROCESADOS=$((PROCESADOS + 1))
  echo "" | tee -a "$LOG"
  echo "▶ [$PROCESADOS/$MAX_TAREAS - $(date +%H:%M:%S)] ($ROL) $FILE..." | tee -a "$LOG"

  if [ $((PROCESADOS % 2)) -eq 1 ]; then
    M1="openai/gpt-oss-120b"; M2="openai/gpt-oss-20b"
  else
    M1="openai/gpt-oss-20b"; M2="openai/gpt-oss-120b"
  fi

  for MOD in "$M1" "$M2"; do
    jcode --provider groq -m "$MOD" --tools read,edit run "$PROMPT" >> "$LOG" 2>&1 || true
    if ! git diff --quiet "$FILE"; then
      break
    fi
    echo "↻ $MOD sin cambios en $FILE; probando respaldo en 60s..." | tee -a "$LOG"
    sleep 60
  done

  if git diff --quiet "$FILE"; then
    SKIPS=$((SKIPS + 1))
    echo "⚠ Sin cambios en $FILE (racha: $SKIPS/4)" | tee -a "$LOG"
    [ "$SKIPS" -ge 4 ] && return 2
    sleep "$PAUSA"
    return 0
  fi

  SKIPS=0
  echo "🔍 Validando mkdocs build --strict..." | tee -a "$LOG"
  if NO_MKDOCS_2_WARNING=1 .venv/bin/mkdocs build --strict >> "$LOG" 2>&1; then
    git add "$FILE" && git commit -m "docs(bot): [$ROL] mejora $(basename "$FILE" .md)" >> "$LOG" 2>&1
    HECHOS=$((HECHOS + 1))
    echo "✅ Commit guardado para $FILE" | tee -a "$LOG"
  else
    git checkout -- "$FILE"
    FALLOS=$((FALLOS + 1))
    echo "❌ Build roto en $FILE — revertido" | tee -a "$LOG"
  fi

  echo "⏳ Durmiendo ${PAUSA}s..." | tee -a "$LOG"
  sleep "$PAUSA"
  return 0
}

# --- FASE 1: Capítulos pendientes (incluidos los largos gracias a offset de lectura) ---
CAPS=$(wc -w docs/capitulos/*.md | grep -v " total$" | sort -n | awk '{print $2}')
for CAP in $CAPS; do
  [ "$PROCESADOS" -ge "$MAX_TAREAS" ] && break
  if echo "$YA_BOT" | grep -qx "$CAP"; then
    continue
  fi
  TOTAL_L=$(wc -l < "$CAP")
  INICIO=$((TOTAL_L > 90 ? TOTAL_L - 90 : 1))
  P_CAP="Lee SOLO desde la línea ${INICIO} hasta el final de ${CAP} (NO leas .claude/agents ni el archivo entero para ahorrar tokens). En español de España (tuteo), añade con edit justo antes del resumen/quiz final (o al final) una sección breve y útil de errores comunes o un ejemplo práctico moderno con bloques de código tipados. Responde solo HECHO."
  ejecutar_tarea "$CAP" "actualizador" "$P_CAP"
  [ $? -eq 2 ] && echo "🛑 Cuota diaria agotada." | tee -a "$LOG" && break
done

# --- FASE 2: Ejercicios más cortos ---
if [ "$SKIPS" -lt 4 ] && [ "$PROCESADOS" -lt "$MAX_TAREAS" ]; then
  EJS=$(wc -w docs/ejercicios/*.md 2>/dev/null | grep -v " total$" | sort -n | awk '{print $2}')
  for EJ in $EJS; do
    [ "$PROCESADOS" -ge "$MAX_TAREAS" ] && break
    if echo "$YA_BOT" | grep -qx "$EJ"; then
      continue
    fi
    TOTAL_L=$(wc -l < "$EJ")
    INICIO=$((TOTAL_L > 80 ? TOTAL_L - 80 : 1))
    P_EJ="Lee SOLO desde la línea ${INICIO} hasta el final de ${EJ}. En español de España (tuteo), añade al final con edit una sección breve '## Errores frecuentes y variante extra' con 2 errores típicos y un reto adicional sin dar la solución. Responde solo HECHO."
    ejecutar_tarea "$EJ" "practica" "$P_EJ"
    [ $? -eq 2 ] && echo "🛑 Cuota diaria agotada." | tee -a "$LOG" && break
  done
fi

echo "" | tee -a "$LOG"
echo "🌅 Fin noche total v2: $HECHOS mejorados | $FALLOS revertidos" | tee -a "$LOG"
echo "👉 Revisa mañana: git log master..HEAD --stat" | tee -a "$LOG"
