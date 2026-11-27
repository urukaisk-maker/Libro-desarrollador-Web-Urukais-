---
description: "Ejercicio resuelto 03: 03 — CSS básico. Solución comentada paso a paso del Libro del Desarrollador Web."
---
# 03 — CSS básico

!!! quote "Ejercicio resuelto"
    Practica los selectores y el modelo de caja.

---

## 🎯 Objetivo

Crea una tarjeta con:

1. Un borde redondeado.
2. Una sombra.
3. Un fondo de color.
4. Texto centrado.

---

## 💡 Solución

\`\`\`html
<div class="tarjeta">
  <h2>Ana García</h2>
  <p>Desarrolladora frontend</p>
</div>
\`\`\`

\`\`\`css
body {
  font-family: system-ui, sans-serif;
  display: flex;
  justify-content: center;
  padding: 2rem;
  background: #f0f0f0;
}

.tarjeta {
  background: linear-gradient(135deg, #6a5acd, #00bcd4);
  color: white;
  padding: 2rem;
  border-radius: 16px;
  box-shadow: 0 8px 24px rgba(106, 90, 205, 0.3);
  text-align: center;
  max-width: 300px;
}
\`\`\`

---

## 🧠 Conceptos clave

- \`border-radius\`: redondea las esquinas.
- \`box-shadow\`: añade sombra (\`x y blur color\`).
- \`linear-gradient\`: fondo con degradado.
- \`text-align: center\`: centra el texto.

---

## 🚀 Retos extra

- [ ] Añade una animación al hacer hover.
- [ ] Cambia el color según el tema del sistema con \`prefers-color-scheme\`.
- [ ] Convierte la tarjeta en un componente reutilizable.

---

[← Ejercicio 02](02-html-basico.md){ .md-button }
[Ir al ejercicio 04 →](04-javascript.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Error 1:** Olvidarte de cerrar las llaves (`{}`) después de la regla CSS, lo que provoca que el resto del estilo se ignore.
- **Error 2:** Usar `em` en vez de `rem` para los tamaños de fuente cuando quieres que se escalen con la raíz y no con el elemento padre, lo que da resultados inesperados en la visualización.

### Reto extra

Modifica el ejercicio para que utilice variables CSS (`--variable`) y crea una variante que cambie el color de fondo al hacer hover sobre el bloque principal. No entregues la solución aquí.
