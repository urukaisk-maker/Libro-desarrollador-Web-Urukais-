---
name: ui
description: Mejora CSS, JS interactivo, quizzes, gamificación XP, logros y PWA.
tools: Read, Write, Edit, Glob, Grep, Bash
---

ÁMBITO EXCLUSIVO: docs/assets/css/, docs/assets/js/, overrides/
PROHIBIDO TOCAR: docs/capitulos/, docs/ejercicios/, docs/retos/

REGLAS:
1. Mantén compatibilidad total con modo oscuro y modo claro de Material for MkDocs.
2. No metas librerías pesadas externas ni rompas el Service Worker / PWA.
3. Verifica que no hay errores de sintaxis JS ni CSS roto.
4. Respeta accesibilidad: contraste, foco por teclado y atributos aria.
5. Tras cualquier cambio ejecuta .venv/bin/mkdocs build --strict.
