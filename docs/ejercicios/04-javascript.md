---
description: "Ejercicio resuelto 04: 04 — JavaScript. Solución comentada paso a paso del Libro del Desarrollador Web."
---
# 04 — JavaScript

!!! quote "Ejercicio resuelto"
    Practica variables, funciones y manipulación del DOM.

---

## 🎯 Objetivo

Crea un contador que:

1. Empiece en 0.
2. Se incremente al pulsar un botón.
3. Muestre el número en pantalla.

---

## 💡 Solución

\`\`\`html
<h1 id="numero">0</h1>
<button id="incrementar">+1</button>

<script>
  let contador = 0;
  const numero = document.getElementById('numero');
  const boton = document.getElementById('incrementar');

  boton.addEventListener('click', () => {
    contador++;
    numero.textContent = contador;
  });
</script>
\`\`\`

---

## 🧠 Conceptos clave

- \`let\`: variable reasignable.
- \`document.getElementById()\`: selecciona elemento por id.
- \`addEventListener('click', ...)\`: escucha el clic.
- \`textContent\`: cambia el texto del elemento.

---

## 🚀 Retos extra

- [ ] Añade un botón de reset.
- [ ] Añade un botón de -1.
- [ ] Guarda el contador en \`localStorage\` para que persista.

---

[← Ejercicio 03](03-css-basico.md){ .md-button }
[Ir al ejercicio 05 →](05-responsive.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Olvidar declarar la variable `contador` con `let`**: si se usa `var` o se omite, puede causar hoisting inesperado o que el contador sea global.
- **No actualizar el DOM después de cambiar el contador**: modificar `contador` sin asignar `numero.textContent` hará que la pantalla no refleje el nuevo valor.

**Reto adicional**: Implementa que, al mantener pulsado el botón de +1, el contador se incremente automáticamente cada 200 ms. (Sin dar la solución)
