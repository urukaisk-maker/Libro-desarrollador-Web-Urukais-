---
description: "Ejercicio resuelto 18: 18 — Arquitectura. Solución comentada paso a paso del Libro del Desarrollador Web."
---
# 18 — Arquitectura

!!! quote "Ejercicio resuelto"
    Practica la estructura feature-first.

---

## 🎯 Objetivo

Organiza una app con features \`auth\` y \`carrito\` en estructura feature-first.

---

## 💡 Solución

\`\`\`
src/
├── app/
│   ├── App.jsx
│   └── routes.jsx
├── features/
│   ├── auth/
│   │   ├── components/
│   │   │   └── LoginForm.jsx
│   │   ├── hooks/
│   │   │   └── useAuth.js
│   │   ├── api.js
│   │   └── index.js
│   └── carrito/
│       ├── components/
│       │   └── CarritoItem.jsx
│       ├── hooks/
│       │   └── useCarrito.js
│       └── api.js
└── shared/
    ├── components/
    │   └── Button.jsx
    └── utils/
        └── format.js
\`\`\`

\`\`\`javascript
// features/auth/index.js
export { LoginForm } from './components/LoginForm';
export { useAuth } from './hooks/useAuth';
\`\`\`

---

## 🧠 Conceptos clave

- Cada feature tiene sus componentes, hooks y api.
- \`shared/\` para lo reutilizable.
- Barrel files (\`index.js\`) para simplificar imports.

---

## 🚀 Retos extra

- [ ] Añade una feature \`productos\`.
- [ ] Crea un barrel file en \`shared/components\`.
- [ ] Añade tests junto a cada componente.

---

[← Ejercicio 17](17-rendimiento.md){ .md-button }
[Ir al ejercicio 19 →](19-fullstack-node.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Error 1:** Colocar los archivos `api.js` dentro de `components/` en lugar de la raíz de la feature.
  *Solución:* Mantén la estructura `feature/` con subcarpetas claras (`components/`, `hooks/`, `api.js`).

- **Error 2:** Olvidar exportar los componentes en el `index.js` de la feature, lo que obliga a importaciones largas.
  *Solución:* Usa barrel files para re‑exportar todo desde `feature/index.js`.

- **Reto extra:** Refactoriza la feature `auth` para usar Context API en vez de hooks personalizados, manteniendo la API pública mediante el barrel file.
