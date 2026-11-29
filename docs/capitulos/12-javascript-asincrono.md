---
description: "Capítulo 12 del Libro del Desarrollador Web: 12 — JavaScript asíncrono. Aprende paso a paso con ejemplos, ejercicios y quizzes."
---
# 12 — JavaScript asíncrono

!!! abstract "Qué vas a aprender"
    - Por qué existe la asincronía en JavaScript.
    - Callbacks, promesas y async/await.
    - El event loop en profundidad.
    - Manejo de errores asíncronos.
    - Patrones: Promise.all, Promise.race, Promise.allSettled.

---

## ⏳ ¿Por qué asincronía?

JavaScript es **de un solo hilo**: solo puede ejecutar una cosa a la vez. Si una operación tarda (una petición HTTP, leer un archivo, un temporizador), bloquearía todo. La asincronía permite **no bloquear** mientras se espera.

```javascript
// Síncrono: bloquea
console.log('1');
console.log('2');
console.log('3');
// Salida: 1, 2, 3

// Asíncrono: no bloquea
console.log('1');
setTimeout(() => console.log('2'), 0);
console.log('3');
// Salida: 1, 3, 2
```

!!! quote "JavaScript no espera a nadie"
    Cuando una operación asíncrona empieza, JavaScript sigue ejecutando el resto del código. La operación termina más tarde y su resultado se maneja con callbacks, promesas o async/await.

---

## 🕰️ Callbacks (la forma antigua)

```javascript
function cargarDatos(callback) {
  setTimeout(() => {
    callback({ nombre: 'Ana' });
  }, 1000);
}

cargarDatos(function (datos) {
  console.log(datos); // { nombre: 'Ana' }
});
```

### El problema: callback hell

```javascript
cargarUsuario(id, function (usuario) {
  cargarPosts(usuario.id, function (posts) {
    cargarComentarios(posts[0].id, function (comentarios) {
      console.log(comentarios);
    });
  });
});
```

Esto es difícil de leer y de manejar errores. Por eso nacieron las promesas.

---

## 🤝 Promesas

Una **promesa** representa un valor que estará disponible en el futuro. Tiene tres estados:

- **Pending**: pendiente.
- **Fulfilled**: resuelta con un valor.
- **Rejected**: rechazada con un error.

```javascript
const promesa = new Promise((resolve, reject) => {
  const exito = true;
  if (exito) resolve('¡Funcionó!');
  else reject(new Error('Algo salió mal'));
});

promesa
  .then(valor => console.log(valor))
  .catch(err => console.error(err));
```

### Encadenar promesas

```javascript
fetch('/api/usuario')
  .then(res => res.json())
  .then(usuario => fetch('/api/posts/' + usuario.id))
  .then(res => res.json())
  .then(posts => console.log(posts))
  .catch(err => console.error(err));
```

Mucho más legible que los callbacks anidados.

---

## ⚡ async/await

La forma moderna, **azúcar sintáctico sobre promesas**:

```javascript
async function cargarDatos() {
  try {
    const res = await fetch('/api/usuario');
    const usuario = await res.json();
    const res2 = await fetch('/api/posts/' + usuario.id);
    const posts = await res2.json();
    console.log(posts);
  } catch (err) {
    console.error(err);
  }
}
```

- `async` marca la función como asíncrona (siempre devuelve una promesa).
- `await` pausa la ejecución hasta que la promesa se resuelva.

!!! tip "async/await no bloquea"
    Aunque parezca que `await` bloquea, no lo hace: solo pausa **esa función**. El resto del programa sigue ejecutándose.

---

## 🧠 El event loop en profundidad

```javascript
console.log('1');

setTimeout(() => console.log('2'), 0);

Promise.resolve().then(() => console.log('3'));

console.log('4');

// Salida: 1, 4, 3, 2
```

### ¿Por qué este orden?

1. **1** y **4** son síncronos → se ejecutan primero.
2. **3** es una microtarea (promesa) → se ejecuta antes que las macrotareas.
3. **2** es una macrotarea (`setTimeout`) → se ejecuta al final.

| Tipo | Ejemplos | Prioridad |
| :--- | :--- | :--- |
| **Call stack** | Código síncrono | 1 |
| **Microtareas** | Promesas, `queueMicrotask` | 2 |
| **Macrotareas** | `setTimeout`, `setInterval`, eventos | 3 |

!!! quote "El event loop en una frase"
    El event loop vacía la pila, luego todas las microtareas, luego una macrotarea. Y vuelve a empezar.

---

## 🎯 Patrones de promesas

### Promise.all

Espera a que **todas** se resuelvan. Si una falla, todo falla.

```javascript
const [usuarios, posts] = await Promise.all([
  fetch('/api/usuarios').then(r => r.json()),
  fetch('/api/posts').then(r => r.json()),
]);
```

### Promise.allSettled

Espera a todas, **aunque algunas fallen**. Devuelve un array con `status` y `value`/`reason`.

```javascript
const resultados = await Promise.allSettled([p1, p2, p3]);
resultados.forEach(r => {
  if (r.status === 'fulfilled') console.log('OK:', r.value);
  else console.error('Error:', r.reason);
});
```

### Promise.race

Devuelve la **primera** que se resuelva o rechace.

```javascript
const resultado = await Promise.race([
  fetch('/api/a'),
  new Promise((_, reject) => setTimeout(() => reject(new Error('Timeout')), 5000)),
]);
```

### Promise.any

Devuelve la **primera que se resuelva con éxito**. Si todas fallan, rechaza.

```javascript
const primero = await Promise.any([p1, p2, p3]);
```

---

## 🚨 Manejo de errores

```javascript
async function cargar() {
  try {
    const res = await fetch('/api/datos');
    if (!res.ok) throw new Error('HTTP ' + res.status);
    return await res.json();
  } catch (err) {
    console.error('Error:', err.message);
    return null;
  } finally {
    console.log('Terminado');
  }
}
```

!!! warning "No olvides el catch"
    Si no capturas los errores de una promesa, se convierten en **unhandled rejections** y pueden romper la app. Siempre añade `.catch()` o `try/catch`.

---

## 🛠️ Buenas prácticas y errores comunes

Al trabajar con código asíncrono es fácil cometer errores que provocan bugs difíciles de depurar. A continuación, algunos consejos y trampas habituales.

### 1. No olvides **await**

```javascript
// ❌ Sin await: la promesa no se espera y se devuelve antes de tiempo
async function obtenerUsuario() {
  const respuesta = fetch('/api/usuario'); // devuelve una Promise
  const datos = await respuesta.json(); // <-- error: respuesta no es un objeto Response
  return datos;
}
```

```javascript
// ✅ Correcto: espera a que fetch se resuelva
async function obtenerUsuario() {
  const respuesta = await fetch('/api/usuario');
  const datos = await respuesta.json();
  return datos;
}
```

### 2. Usa **try/catch** en todas las operaciones asíncronas

```javascript
async function cargarDatos() {
  try {
    const res = await fetch('/api/datos');
    if (!res.ok) throw new Error('HTTP ' + res.status);
    return await res.json();
  } catch (err) {
    console.error('Error al cargar datos:', err);
    // Manejo de fallback o rethrow
    throw err;
  }
}
```

### 3. Manejo de errores en **Promise.all**

```javascript
// Si una promesa falla, Promise.all rechaza todo el conjunto
const promises = [fetch('/a'), fetch('/b'), fetch('/c')];
Promise.all(promises)
  .then(res => Promise.all(res.map(r => r.json())))
  .catch(err => console.error('Alguna petición falló:', err));
```

Si quieres que el resto continúe aunque alguna falle, usa **Promise.allSettled**:

```javascript
const results = await Promise.allSettled(promises);
results.forEach(r => {
  if (r.status === 'fulfilled') console.log('OK:', r.value);
  else console.warn('Fallo:', r.reason);
});
```

### 4. Evita **async void** en funciones que no devuelvan promesa

```javascript
// ❌ async sin return -> devuelve undefined y no se puede encadenar
button.addEventListener('click', async () => {
  await hacerAlgo();
});
```

```javascript
// ✅ Devuelve una promesa que puede ser manejada
button.addEventListener('click', async () => {
  return await hacerAlgo();
});
```

### 5. Usa **AbortController** para cancelar peticiones

```javascript
const controller = new AbortController();
const signal = controller.signal;

async function buscar() {
  try {
    const res = await fetch('/api/busqueda?q=foo', { signal });
    return await res.json();
  } catch (err) {
    if (err.name === 'AbortError') console.log('Búsqueda cancelada');
    else console.error(err);
  }
}

// Cancelar después de 2 s
setTimeout(() => controller.abort(), 2000);
```

---

## 🧠 Pon a prueba tus conocimientos

<div class="quiz" data-quiz="capitulo-12">
<div class="quiz-question">
<p><strong>1.</strong> ¿Qué palabra clave marca una función como asíncrona?</p>
<button class="quiz-option" data-opt="a">A) await</button>
<button class="quiz-option" data-opt="b" data-correct="true">B) async</button>
<button class="quiz-option" data-opt="c">C) promise</button>
</div>
<div class="quiz-question">
<p><strong>2.</strong> ¿Qué método espera a que todas las promesas terminen, aunque algunas fallen?</p>
<button class="quiz-option" data-opt="a">A) Promise.all</button>
<button class="quiz-option" data-opt="b">B) Promise.race</button>
<button class="quiz-option" data-opt="c" data-correct="true">C) Promise.allSettled</button>
</div>
<div class="quiz-question">
<p><strong>3.</strong> ¿Qué se ejecuta primero: una promesa o un setTimeout?</p>
<button class="quiz-option" data-opt="a" data-correct="true">A) La promesa (microtarea)</button>
<button class="quiz-option" data-opt="b">B) El setTimeout (macrotarea)</button>
<button class="quiz-option" data-opt="c">C) Depende del navegador</button>
</div>
</div>

---

## 🧾 Resumen

Lo que te llevas de este capítulo:

- Por qué existe la asincronía y qué es el event loop de verdad.
- Callbacks, promesas y `async`/`await` sin callbacks anidados.
- `Promise.all`, `race` y `allSettled`: cuándo usar cada uno.

!!! quote "Si solo te llevas una idea"
    `Promise.all` falla entera si una falla. Si necesitas las demás, es `allSettled`.

---

## 🗺️ El mapa

🔁 El event loop, en orden

```mermaid
flowchart TD
    A[Pila de llamadas] --> B{¿Pila vacía?}
    B -- no --> A
    B -- sí --> C[Microtareas<br/>promesas, queueMicrotask]
    C --> D{¿Quedan microtareas?}
    D -- sí --> C
    D -- no --> E[Macrotareas<br/>setTimeout, eventos, fetch]
    E --> A
```

---

## 📢 Comparte este capítulo

<div class="share-buttons">
<a class="share-btn share-btn--twitter" href="https://twitter.com/intent/tweet?text=Cap%C3%ADtulo%2012%3A%20JavaScript%20as%C3%ADncrono&url=https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F12-javascript-asincrono%2F" target="_blank" rel="noopener">Twitter</a>
<a class="share-btn share-btn--linkedin" href="https://www.linkedin.com/sharing/share-offsite/?url=https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F12-javascript-asincrono%2F" target="_blank" rel="noopener">LinkedIn</a>
<a class="share-btn share-btn--whatsapp" href="https://wa.me/?text=Cap%C3%ADtulo%2012%3A%20JavaScript%20as%C3%ADncrono%20https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F12-javascript-asincrono%2F" target="_blank" rel="noopener">WhatsApp</a>
<button class="share-btn share-btn--copy" data-copy-url="https://libro.urukais.com/capitulos/12-javascript-asincrono/" aria-label="Copiar enlace">Copiar enlace</button>
</div>

---

## ➡️ Siguiente paso

[Ir al Capítulo 13 — Módulos y bundlers](13-modulos-bundlers.md){ .md-button .md-button--primary }
[Volver al índice](../index.md){ .md-button }
