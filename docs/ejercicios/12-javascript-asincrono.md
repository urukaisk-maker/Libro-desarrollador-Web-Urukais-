---
description: "Ejercicio resuelto 12: 12 — JavaScript asíncrono. Solución comentada paso a paso del Libro del Desarrollador Web."
---
# 12 — JavaScript asíncrono

!!! quote "Ejercicio resuelto"
    Practica promesas, async/await y manejo de errores.

---

## 🎯 Objetivo

Crea una función que:

1. Haga 2 peticiones en paralelo.
2. Combine los resultados.
3. Maneje errores de red.

---

## 💡 Solución

\`\`\`javascript
async function cargarDatos() {
  try {
    const [usuarios, posts] = await Promise.all([
      fetch('https://jsonplaceholder.typicode.com/users').then(r => r.json()),
      fetch('https://jsonplaceholder.typicode.com/posts').then(r => r.json())
    ]);

    return {
      usuarios: usuarios.length,
      posts: posts.length,
      ultimoPost: posts[posts.length - 1].title
    };
  } catch (err) {
    console.error('Error:', err.message);
    return null;
  }
}

cargarDatos().then(data => console.log(data));
\`\`\`

---

## 🧠 Conceptos clave

- \`Promise.all()\`: espera a que todas las promesas se resuelvan.
- \`async/await\`: sintaxis más legible.
- \`try/catch\`: manejo de errores.
- Desestructuración de arrays.

---

## 🚀 Retos extra

- [ ] Usa \`Promise.allSettled\` para que un error no cancele todo.
- [ ] Añade un timeout con \`Promise.race\`.
- [ ] Muestra un estado de carga mientras se cargan los datos.

---

[← Ejercicio 11](11-css-moderno.md){ .md-button }
## Errores frecuentes y variante extra

- **Error 1:** No usar `await` dentro de `Promise.all`, lo que devuelve un array de promesas en lugar de resultados.
- **Error 2:** No manejar el caso en que la respuesta `fetch` devuelve un estado de error (no 200), lo que provoca un `undefined` en el destructuring.

- **Reto adicional:** Implementa una versión que use `fetch` con un timeout configurable, abortando la solicitud si tarda demasiado.  

[Ir al ejercicio 13 →](13-modulos-bundlers.md){ .md-button .md-button--primary }
