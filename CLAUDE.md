# Libro del Desarrollador Web — Urukais

## Qué es
Libro educativo de desarrollo web en español. MkDocs Material + GitHub Pages.
38 capítulos, 7 niveles, v1.1.0.

## Comandos

```bash
    source .venv/bin/activate.fish
    mkdocs serve                             # local -> http://127.0.0.1:8000
    mkdocs build --strict                    # DEBE pasar sin warnings antes de cualquier commit
    python scripts/security-audit.py --strict  # 0 errores y 0 avisos
    python -m unittest discover -s tests       # tests del sitio compilado (requiere build)

    # Worker del proxy (IA + iTunes + audio) — carpeta aparte
    cd workers/urukais-ai-proxy && npm test    # 20 tests con node:test
```

## Reglas de oro
1. NUNCA git push directo a master. Siempre rama + PR.
2. mkdocs build --strict debe pasar antes de commitear.
3. Español de España, tuteo, tono cercano.
4. Todo bloque de código lleva lenguaje declarado (html, css, js, bash).
5. Si añades o mueves un .md, actualiza nav en mkdocs.yml.
6. Enlaces internos SIEMPRE relativos, nunca /docs/...
7. No rompas la numeración 01-38 ni los 7 niveles.
8. Nada de `innerHTML` con datos externos: usa `textContent` o `createElement`.
9. Todo enlace externo lleva `rel="noopener noreferrer"` y todo recurso de
   terceros lleva SRI o está justificado en `hooks/csp_headers.py`.
10. Comprueba que los bloques de código están cerrados: un fence sin cerrar
    convierte el resto de la página en código (lo detectan los tests).
11. El Worker nunca debe convertirse en proxy abierto: toda URL externa pasa por
    lista blanca y todo texto del usuario por límite de tamaño.
