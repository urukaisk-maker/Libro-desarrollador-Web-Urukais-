#!/usr/bin/env bash
# Barrido completo 100% gratis con Groq: Capítulos -> Ejercicios -> Retos -> Apéndices -> Proyectos

MAX_TAREAS="${1:-45}"
PAUSA="${2:-240}"
LOG="/tmp/urukais_super_$(date +%Y%m%d_%H%M).log"

if [ -z "$GROQ_API_KEY" ]; then echo "❌ Falta GROQ_API_KEY."; exit 1; fi
if [ -n "$(git status --porcelain)" ]; then echo "❌ Hay cambios sin guardar en git."; exit 1; fi

RAMA="bot/super-noche-$(date +%Y%m%d-%H%M)"
git checkout -b "$RAMA"
echo "🌙 Super-noche (Groq gratis) en $RAMA | Meta: $MAX_TAREAS | Pausa: ${PAUSA}s | Log: $LOG" | tee -a "$LOG"

HECHOS=0; FALLOS=0; PROCESADOS=0; SKIPS=0
YA_BOT=$(git log --grep="docs(bot):" --name-only --pretty=format: | sort -u)

ejecutar_tarea() {
  local FILE="$1" ROL="$2" PROMPT="$3"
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
    ! git diff --quiet "$FILE" && break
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

procesar_carpeta() {
  local CARPETA="$1" ROL="$2" INSTRUCCION="$3"
  [ "$SKIPS" -ge 4 ] || [ "$PROCESADOS" -ge "$MAX_TAREAS" ] && return
  for F in $(wc -w "$CARPETA"/*.md 2>/dev/null | grep -v " total$" | sort -n | awk '{print $2}'); do
    [ "$PROCESADOS" -ge "$MAX_TAREAS" ] && break
    [ -e "$F" ] || continue
    [ "$(basename "$F")" = "index.md" ] && continue
    echo "$YA_BOT" | grep -qx "$F" && continue
    TOTAL_L=$(wc -l < "$F")
    INICIO=$((TOTAL_L > 85 ? TOTAL_L - 85 : 1))
    P="Lee SOLO desde la línea ${INICIO} hasta el final de ${F}. ${INSTRUCCION} Usa edit una sola vez y responde solo HECHO."
    ejecutar_tarea "$F" "$ROL" "$P"
    if [ $? -eq 2 ]; then
      echo "🛑 Cuota diaria de Groq agotada. Parada limpia." | tee -a "$LOG"
      break
    fi
  done
}

procesar_carpeta "docs/capitulos"  "actualizador" "En español de España (tuteo), añade justo antes del resumen/quiz final una sección breve de errores comunes o un ejemplo práctico moderno con bloques de código tipados."
procesar_carpeta "docs/ejercicios" "practica"     "En español de España (tuteo), añade al final una sección breve '## Errores frecuentes y variante extra' con 2 errores típicos y un reto adicional sin dar la solución."
procesar_carpeta "docs/retos"      "practica"     "En español de España (tuteo), añade al final una sección breve '## Pistas y criterios de evaluación' sin revelar la solución."
procesar_carpeta "docs/apendices"  "actualizador" "En español de España (tuteo), amplía el final añadiendo 3-5 entradas o recursos útiles actuales y bien formateados, sin borrar nada."
procesar_carpeta "docs/proyectos"  "practica"     "En español de España (tuteo), añade al final una sección breve '## Ideas de ampliación y checklist QA' con 3 mejoras opcionales para el portfolio."

echo "" | tee -a "$LOG"
echo "🌅 Fin super-noche: $HECHOS mejorados | $FALLOS revertidos" | tee -a "$LOG"
echo "👉 Mañana: git push -u origin HEAD" | tee -a "$LOG"
