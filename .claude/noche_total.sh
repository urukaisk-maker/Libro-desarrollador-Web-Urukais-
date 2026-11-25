#!/usr/bin/env bash
# Fase 1: capítulos aún no mejorados (actualizador)
# Fase 2: ejercicios más cortos (practica)

MAX_TAREAS="${1:-25}"
PAUSA="${2:-180}"
LOG="/tmp/urukais_noche_total_$(date +%Y%m%d_%H%M).log"

if [ -z "$GROQ_API_KEY" ]; then echo "❌ Falta GROQ_API_KEY."; exit 1; fi
if [ -n "$(git status --porcelain)" ]; then echo "❌ Tienes cambios sin guardar en git."; exit 1; fi

RAMA=$(git branch --show-current)
if [ "$RAMA" = "master" ] || [ "$RAMA" = "main" ]; then
  RAMA="bot/noche-total-$(date +%Y%m%d-%H%M)"
  git checkout -b "$RAMA"
fi

echo "🌙 Noche total en rama $RAMA | Meta: $MAX_TAREAS | Pausa: ${PAUSA}s | Log: $LOG" | tee -a "$LOG"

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
  M3="qwen/qwen3.8-27b"

  for MOD in "$M1" "$M2" "$M3"; do
    jcode --provider groq -m "$MOD" --tools read,edit run "$PROMPT" >> "$LOG" 2>&1 || true
    if ! git diff --quiet "$FILE"; then
      break
    fi
    echo "↻ $MOD sin cambios en $FILE; probando siguiente modelo en 15s..." | tee -a "$LOG"
    sleep 15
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

# --- FASE 1: Capítulos pendientes ---
CAPS=$(wc -w docs/capitulos/*.md | grep -v " total$" | sort -n | awk '{print $2}')
for CAP in $CAPS; do
  [ "$PROCESADOS" -ge "$MAX_TAREAS" ] && break
  if echo "$YA_BOT" | grep -qx "$CAP"; then
    continue
  fi
  P_CAP="Lee .claude/agents/actualizador.md y ${CAP}. En español de España (tuteo), enriquece ${CAP} añadiendo una sección práctica que le falte (ejemplo moderno, errores comunes o buenas prácticas) con bloques de código tipados. NO borres lo existente. Usa edit una sola vez y responde solo HECHO."
  ejecutar_tarea "$CAP" "actualizador" "$P_CAP"
  [ $? -eq 2 ] && echo "🛑 Cuota diaria agotada." | tee -a "$LOG" && break
done

# --- FASE 2: Ejercicios más cortos (si no se agotó la cuota) ---
if [ "$SKIPS" -lt 4 ] && [ "$PROCESADOS" -lt "$MAX_TAREAS" ]; then
  EJS=$(wc -w docs/ejercicios/*.md 2>/dev/null | grep -v " total$" | sort -n | awk '{print $2}')
  for EJ in $EJS; do
    [ "$PROCESADOS" -ge "$MAX_TAREAS" ] && break
    if echo "$YA_BOT" | grep -qx "$EJ"; then
      continue
    fi
    P_EJ="Lee .claude/agents/practica.md y ${EJ}. En español de España (tuteo), añade al final una sección breve '## Errores frecuentes y variante extra' con 2 errores típicos al resolver el ejercicio y un reto adicional sin dar la solución completa. NO borres nada. Usa edit una sola vez y responde solo HECHO."
    ejecutar_tarea "$EJ" "practica" "$P_EJ"
    [ $? -eq 2 ] && echo "🛑 Cuota diaria agotada." | tee -a "$LOG" && break
  done
fi

echo "" | tee -a "$LOG"
echo "🌅 Fin noche total: $HECHOS mejorados | $FALLOS revertidos" | tee -a "$LOG"
echo "👉 Revisa mañana: git log master..HEAD --stat" | tee -a "$LOG"
