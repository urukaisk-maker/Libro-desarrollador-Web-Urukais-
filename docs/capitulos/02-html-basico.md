---
description: "Capítulo 02 del Libro del Desarrollador Web: 02 — HTML básico. Aprende paso a paso con ejemplos, ejercicios y quizzes."
---
# 02 — HTML básico

!!! abstract "Qué vas a aprender"
    - La estructura de un documento HTML.
    - Etiquetas, atributos y anidamiento.
    - Las etiquetas esenciales: títulos, párrafos, listas, enlaces, imágenes.
    - Qué es HTML semántico y por qué importa.
    - Cómo validar tu HTML.

---

## 🌐 ¿Qué es HTML?

**HTML** (*HyperText Markup Language*) es el lenguaje de marcado que define la **estructura** de una página web. No es un lenguaje de programación: no tiene variables, bucles ni condiciones. Es un **lenguaje de marcado**, es decir, un sistema de etiquetas que le dicen al navegador qué es cada cosa.

!!! quote "La analogía del esqueleto"
    Si una página web fuera un cuerpo humano, HTML sería el **esqueleto** (estructura), CSS la **piel y la ropa** (apariencia) y JavaScript los **músculos** (movimiento e interacción).

~~~html
<h1>Esto es un título</h1>
<p>Esto es un párrafo con <strong>texto en negrita</strong>.</p>
~~~

---

## 🏛 Estructura de un documento HTML

Todo documento HTML sigue el mismo esqueleto:

~~~html
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mi primera página</title>
</head>
<body>
    <h1>¡Hola, mundo!</h1>
    <p>Mi primera página web.</p>
</body>
</html>
~~~

### ¿Qué hace cada línea?

| Línea | Para qué sirve |
| :--- | :--- |
| `<!DOCTYPE html>` | Le dice al navegador que el documento es HTML5. |
| `<html lang="es">` | Raíz del documento. `lang="es"` indica el idioma (importante para lectores de pantalla y SEO). |
| `<head>` | Metadatos: no se ven en la página, pero configuran el documento. |
| `<meta charset="UTF-8">` | Codificación de caracteres. Sin esto, acentos y eñes se ven raros. |
| `<meta name="viewport" ...>` | Hace que la página se adapte a móviles. |
| `<title>` | Texto que aparece en la pestaña del navegador. |
| `<body>` | **Todo lo visible** de la página va aquí dentro. |

~~~mermaid
graph TD
    A[html] --> B[head]
    A --> C[body]
    B --> B1[meta charset]
    B --> B2[title]
    B --> B3[meta viewport]
    C --> C1[h1]
    C --> C2[p]
    C --> C3[img]
~~~

---

## 🏷 Etiquetas, atributos y anidamiento

### Etiquetas

Una **etiqueta** va entre `<` y `>`. Casi siempre vienen **en pareja**:

~~~html
<p>Contenido</p>
~~~

- `<p>` → etiqueta de apertura.
- `</p>` → etiqueta de cierre (con `/`).
- `Contenido` → lo que hay entre ambas.

Algunas son **autocerradas** (no llevan cierre):

~~~html
<img src="foto.jpg" alt="Una foto">
<br>
<hr>
<input type="text">
~~~

### Atributos

Los **atributos** añaden información extra a una etiqueta. Van dentro de la etiqueta de apertura:

~~~html
<a href="https://developer.mozilla.org">MDN Web Docs</a>
~~~

- `href` es el atributo.
- `"https://developer.mozilla.org"` es el valor.

### Anidamiento

Las etiquetas se pueden anidar (una dentro de otra). **Deben cerrarse en orden inverso** al que se abrieron:

~~~html
<p>Esto es <strong>muy importante</strong>.</p>   <!-- ✅ correcto -->
<p>Esto es <strong>muy importante.</p></strong>   <!-- ❌ incorrecto -->
~~~

!!! warning "Errores de anidamiento"
    Un error típico al empezar es cerrar etiquetas en orden equivocado. Si abres `<strong>` dentro de un `<p>`, debes cerrar `</strong>` **antes** de `</p>`.

---

## 📝 Etiquetas esenciales

### Títulos: `<h1>` a `<h6>`

Hay 6 niveles de títulos. `<h1>` es el más importante y `<h6>` el menos. Cada página debería tener **un solo `<h1>`**.

~~~html
<h1>Título principal</h1>
<h2>Sección</h2>
<h3>Subsección</h3>
~~~

!!! tip "Jerarquía, no tamaño"
    No elijas `<h3>` "porque se ve más pequeño". Usa el nivel que corresponda **semánticamente** a la estructura del contenido. El tamaño lo controla CSS.

### Párrafos: `<p>`

~~~html
<p>Este es un párrafo normal.</p>
<p>Este es otro párrafo separado.</p>
~~~

### Listas

**Desordenada** (viñetas):

~~~html
<ul>
    <li>HTML</li>
    <li>CSS</li>
    <li>JavaScript</li>
</ul>
~~~

**Ordenada** (números):

~~~html
<ol>
    <li>Instalar el editor</li>
    <li>Crear el archivo</li>
    <li>Escribir el código</li>
</ol>
~~~

### Enlaces: `<a>`

~~~html
<a href="https://developer.mozilla.org">Visitar MDN</a>
<a href="contacto.html">Página de contacto</a>
<a href="#seccion">Ir a una sección</a>
~~~

!!! warning "Enlaces externos"
    En enlaces que se abren en otra pestaña (`target="_blank"`), añade siempre `rel="noopener noreferrer"` por seguridad.

### Imágenes: `<img>`

~~~html
<img src="foto.jpg" alt="Una playa al atardecer" width="400">
~~~

- `src` → ruta de la imagen.
- `alt` → texto alternativo (obligatorio por accesibilidad).

!!! warning "El `alt` no es opcional"
    El atributo `alt` describe la imagen para quien no puede verla (lectores de pantalla, imágenes rotas, SEO). Si la imagen es decorativa, usa `alt=""` (vacío).

### Énfasis: `<strong>` y `<em>`

~~~html
<p>Esto es <strong>importante</strong> y esto es <em>enfático</em>.</p>
~~~

- `<strong>` → importancia (normalmente en **negrita**).
- `<em>` → énfasis (normalmente en *cursiva*).

---

## 🧩 HTML semántico

Las etiquetas **semánticas** describen el significado del contenido, no solo su aspecto. Son clave para accesibilidad y SEO:

~~~html
<header>
    <h1>Mi blog</h1>
    <nav>
        <a href="/">Inicio</a>
        <a href="/sobre">Sobre mí</a>
    </nav>
</header>

<main>
    <article>
        <h2>Mi primer post</h2>
        <p>Contenido del post…</p>
    </article>
</main>

<footer>
    <p>© 2026 Mi blog</p>
</footer>
~~~

| Etiqueta | Significado |
| :--- | :--- |
| `<header>` | Cabecera (logo, título, navegación). |
| `<nav>` | Bloque de navegación (menú). |
| `<main>` | Contenido principal (uno por página). |
| `<article>` | Contenido independiente (post, noticia). |
| `<section>` | Sección temática con su propio título. |
| `<aside>` | Contenido tangencial (barra lateral). |
| `<footer>` | Pie de página. |

!!! tip "Regla práctica"
    Si dudas entre `<div>` y una etiqueta semántica, elige la semántica. `<div>` solo cuando no haya nada mejor.

---

## ⚡ Buenas prácticas y errores comunes

En esta sección repasamos algunos errores típicos al escribir HTML y buenas prácticas que te ayudarán a crear código más limpio, accesible y fácil de mantener.

### Errores comunes

- **Olvidar el atributo `alt` en imágenes**: sin él, los lectores de pantalla no pueden describir la imagen y el SEO sufre.
- **Anidar etiquetas de forma incorrecta**: siempre cierra en orden inverso al de apertura.
- **Usar etiquetas de presentación (`<b>`, `<i>`) en lugar de semánticas (`<strong>`, `<em>`)**: pierdes significado para accesibilidad y SEO.
- **No declarar `<!DOCTYPE html>`**: el navegador entra en modo quirks y el renderizado puede ser inesperado.
- **Olvidar el `lang` en `<html>`**: afecta a lectores de pantalla y a la indexación.

### Buenas prácticas

- **Utiliza siempre etiquetas semánticas** (`<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<footer>`). Mejoran la accesibilidad y el SEO.
- **Mantén una única etiqueta `<h1>` por página**, y usa los demás encabezados para estructurar jerárquicamente el contenido.
- **Valida tu HTML** con el [Validador del W3C](https://validator.w3.org/) para detectar errores.
- **Añade atributos `rel="noopener noreferrer"` a enlaces externos que se abren en una nueva pestaña** (`target="_blank"`).
- **Escribe código legible**: usa la indentación consistente (2‑4 espacios) y comentarios cuando sea necesario.

```html
<!-- Ejemplo de buen uso de etiquetas semánticas y atributos -->
<header>
  <h1>Mi blog</h1>
  <nav>
    <a href="/" title="Inicio">Inicio</a>
    <a href="/sobre" title="Sobre mí">Sobre mí</a>
    <a href="https://external.com" target="_blank" rel="noopener noreferrer">Enlace externo</a>
  </nav>
</header>
```

## 🧪 Ejercicio práctico

!!! example "Tu primera página completa"
    Crea un archivo `index.html` con:

    - Un `<h1>` con tu nombre.
    - Un `<p>` con una frase sobre ti.
    - Una lista `<ul>` con tus 3 lenguajes favoritos.
    - Un enlace a MDN.
    - Una imagen (puede ser una URL).

    Cuando termines, ábrelo en el navegador (doble clic) y comprueba que se ve bien.

??? success "Solución"
    ~~~html
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>Mi primera página</title>
    </head>
    <body>
        <h1>Urukais</h1>
        <p>Soy desarrollador web y me encanta enseñar.</p>
        <h2>Mis lenguajes favoritos</h2>
        <ul>
            <li>HTML</li>
            <li>CSS</li>
            <li>JavaScript</li>
        </ul>
        <p>
            <a href="https://developer.mozilla.org/es/">Visitar MDN</a>
        </p>
        <img src="https://picsum.photos/400/200" alt="Imagen aleatoria" width="400">
    </body>
    </html>
    ~~~

---

## 🧠 Pon a prueba tus conocimientos

<div class="quiz" data-quiz="capitulo-2">
<div class="quiz-question">
<p><strong>1.</strong> ¿Qué etiqueta define el título principal de una página?</p>
<button class="quiz-option" data-opt="a">A) p</button>
<button class="quiz-option" data-opt="b" data-correct="true">B) h1</button>
<button class="quiz-option" data-opt="c">C) title</button>
</div>
<div class="quiz-question">
<p><strong>2.</strong> ¿Para qué sirve el atributo alt en una imagen?</p>
<button class="quiz-option" data-opt="a">A) Cambiar el tamaño</button>
<button class="quiz-option" data-opt="b" data-correct="true">B) Describir la imagen</button>
<button class="quiz-option" data-opt="c">C) Añadir un borde</button>
</div>
<div class="quiz-question">
<p><strong>3.</strong> ¿Cuál es la estructura correcta de un documento HTML?</p>
<button class="quiz-option" data-opt="a" data-correct="true">A) DOCTYPE, html, head, body</button>
<button class="quiz-option" data-opt="b">B) head, html, body, DOCTYPE</button>
<button class="quiz-option" data-opt="c">C) html, DOCTYPE, body, head</button>
</div>
</div>

---

## 🧠 Quiz de repaso

!!! question "Comprueba lo aprendido"

??? success "1. ¿Qué etiqueta indica que el documento es HTML5?"
    `<!DOCTYPE html>` al principio del archivo.

??? success "2. ¿Cuál es la diferencia entre `<strong>` y `<b>`?"
    `<strong>` indica **importancia semántica** (para lectores de pantalla y SEO); `<b>` solo aplica **negrita visual**. Siempre que puedas, usa `<strong>`.

??? success "3. ¿Para qué sirve el atributo `alt` de las imágenes?"
    Describe la imagen para quien no puede verla (accesibilidad), para cuando la imagen no carga, y para SEO.

??? success "4. ¿Cuántos `<h1>` debería tener una página?"
    Idealmente uno. Refleja el título principal del documento.

---

## 🎬 Vídeo relacionado

[▶ Aprende HTML y CSS desde cero — freeCodeCamp Español](https://www.youtube.com/watch?v=XqFR2lqBYPs){ .video-capitulo }

Al abrirlo, el reproductor conecta con YouTube. Si el vídeo no permite su inserción, puedes abrirlo directamente allí. Es un recurso de otro creador, complementario al capítulo.

## 📚 Recursos

- [MDN — HTML: Lenguaje de marcado de hipertexto](https://developer.mozilla.org/es/docs/Web/HTML)
- [MDN — Elementos HTML (referencia)](https://developer.mozilla.org/es/docs/Web/HTML/Element)
- [HTML Living Standard (WHATWG)](https://html.spec.whatwg.org/)
- [Validador HTML del W3C](https://validator.w3.org/)

---

➡️ Siguiente capítulo: [03 — CSS básico](03-css-basico.md)

---

## 🧾 Resumen

Lo que te llevas de este capítulo:

- La estructura mínima de un documento HTML y el anidamiento correcto de etiquetas.
- Las etiquetas esenciales: títulos, párrafos, listas, enlaces e imágenes.
- Por qué el HTML semántico importa y cómo validar el que escribes.

!!! quote "Si solo te llevas una idea"
    Si usas la etiqueta que describe el contenido y no la que lo parece, la accesibilidad casi te sale gratis.

---

## 📢 Comparte este capítulo

<div class="share-buttons">
<a class="share-btn share-btn--twitter" href="https://twitter.com/intent/tweet?text=Cap%C3%ADtulo%202%3A%20HTML%20b%C3%A1sico&url=https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F02-html-basico%2F" target="_blank" rel="noopener">Twitter</a>
<a class="share-btn share-btn--linkedin" href="https://www.linkedin.com/sharing/share-offsite/?url=https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F02-html-basico%2F" target="_blank" rel="noopener">LinkedIn</a>
<button class="share-btn share-btn--copy" data-copy-url="https://libro.urukais.com/capitulos/02-html-basico/" aria-label="Copiar enlace">Copiar enlace</button>
</div>

---

## ➡️ Siguiente paso

[Ir al Capítulo 03 — CSS básico](03-css-basico.md){ .md-button .md-button--primary }
[Volver al índice](../index.md){ .md-button }
