# Libro del Desarrollador Web — Urukais

## Qué es
Libro educativo de desarrollo web en español. MkDocs Material + GitHub Pages.
38 capítulos, 7 niveles, v1.1.0.
La portada de `urukais.com` vive en `deploy/urukais.com/` y se sirve desde
`urukaisk-maker.github.io` (GitHub Pages). No hay FTP. Ver `deploy/README.md`.

## Comandos
    source .venv/bin/activate.fish
    mkdocs serve                  # local -> http://127.0.0.1:8000
    mkdocs build --strict         # DEBE pasar sin warnings antes de cualquier commit

## Reglas de oro
1. NUNCA git push directo a master. Siempre rama + PR.
2. mkdocs build --strict debe pasar antes de commitear.
3. Español de España, tuteo, tono cercano.
4. Todo bloque de código lleva lenguaje declarado (html, css, js, bash).
5. Si añades o mueves un .md, actualiza nav en mkdocs.yml.
6. Enlaces internos SIEMPRE relativos, nunca /docs/...
7. No rompas la numeración 01-38 ni los 7 niveles.

## Agentes y auditoría automática

Hay dos capas. No las confundas:

- **Deterministas** (`scripts/orquestador.py`): comprobaciones en Python, sin
  IA, sin claves. Se ejecutan en la CI y en local. Solo `qa` puede bloquear.
- **Asistidas** (`.claude/agents/` + `.claude/agente.sh`): roles de IA que
  redactan o proponen. Requieren `GROQ_API_KEY` y revisión humana SIEMPRE.

    python scripts/orquestador.py            # los 5 agentes deterministas
    python scripts/orquestador.py qa --completo   # + build estricto y tests

Un cambio generado por IA se revisa igual que uno escrito a mano. Ver
`docs/gobernanza.md`.
