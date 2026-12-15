---
description: "Reto 4: Galería responsive. Practica tus habilidades de desarrollo web con este desafío del Libro del Desarrollador Web."
---
# 🎯 Reto #4: Galería responsive

!!! quote "Reto de nivel intermedio"
    Crea una galería de imágenes responsive con CSS Grid, lightbox y lazy loading. Ideal para practicar Grid y eventos.

---

## 🎯 Objetivo

Crea una galería que:

1. Use **CSS Grid** para el layout.
2. Se adapte a **cualquier pantalla**.
3. Muestre las imágenes en un **lightbox** al hacer clic.
4. Use **lazy loading** nativo.

## 🧠 Conceptos

- CSS Grid
- Media queries
- Eventos
- `loading="lazy"`

## 🖥️ Editor

Las imágenes son ilustraciones futuristas locales, no capturas de proyectos reales.

<div class="playground-ejercicio" data-ejercicio="reto-4">
<div class="playground__editor">
<div class="playground__tabs">
<button class="playground__tab is-active" data-lang="html">HTML</button>
<button class="playground__tab" data-lang="css">CSS</button>
<button class="playground__tab" data-lang="js">JS</button>
</div>
<textarea class="playground__textarea" data-lang="html" spellcheck="false"><div class="galeria">
  <img src="../../img/gaming.webp" alt="Ilustración de mando de videojuegos luminoso" loading="lazy">
  <img src="../../img/guardianes.webp" alt="Ilustración de escudo protector y nodos conectados" loading="lazy">
  <img src="../../img/musica.webp" alt="Ilustración de auriculares y ondas musicales" loading="lazy">
  <img src="../../img/navidad.webp" alt="Ilustración de árbol invernal geométrico" loading="lazy">
  <img src="../../img/soloist.webp" alt="Ilustración de música y escenario futurista" loading="lazy">
  <img src="../../img/tecnometal.webp" alt="Ilustración de guitarra y ondas de luz" loading="lazy">
</div></textarea>
<textarea class="playground__textarea is-hidden" data-lang="css" spellcheck="false">body { font-family: system-ui; padding: 1rem; margin: 0; }
.galeria {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 200px), 1fr));
  gap: 1rem;
}
.galeria img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  aspect-ratio: 4/3;
  border-radius: 8px;
  cursor: pointer;
  transition: transform .2s;
}
.galeria img:hover { transform: scale(1.03); }</textarea>
<textarea class="playground__textarea is-hidden" data-lang="js" spellcheck="false">// Tu código aquí
</textarea>
<div class="playground__actions">
<button class="md-button md-button--primary" data-run>▶ Ejecutar</button>
</div>
</div>
<div class="playground__output">
<iframe data-output sandbox="allow-scripts allow-modals"></iframe>
</div>
</div>

## 💡 Pistas progresivas

??? tip "Pista 1 — Una cuadrícula que se adapta"
    Revisa la regla `grid-template-columns` del CSS inicial: `auto-fit` y `minmax()` ayudan a ajustar el número de columnas. Las imágenes ya incluyen `loading="lazy"`; prueba la vista a distintos anchos.

??? tip "Pista 2 — Abre la imagen dentro de la página"
    Un elemento `<dialog>` con una imagen y un botón de cierre puede funcionar como lightbox sin abrir otra pestaña. Al seleccionar una miniatura, copia su URL y su texto alternativo a la imagen del diálogo y llama a `showModal()`.

??? tip "Pista 3 — También con teclado"
    Haz que cada miniatura sea alcanzable con Tab y se active con Enter o Espacio; al cerrar con el botón o Escape, devuelve el foco a la miniatura que abrió el diálogo.

??? success "Solución de ejemplo"
    El CSS inicial ya crea la cuadrícula. Este JavaScript añade el lightbox dentro de la vista previa:

    ```javascript
    const dialogo = document.createElement('dialog');
    dialogo.setAttribute('aria-label', 'Imagen ampliada');
    const cerrar = document.createElement('button');
    cerrar.type = 'button';
    cerrar.textContent = 'Cerrar';
    const ampliada = document.createElement('img');
    ampliada.style.cssText = 'display:block;max-width:100%;max-height:70vh;object-fit:contain';
    dialogo.append(cerrar, ampliada);
    document.body.appendChild(dialogo);
    let origen;

    document.querySelectorAll('.galeria img').forEach((imagen) => {
      imagen.tabIndex = 0;
      imagen.setAttribute('role', 'button');
      imagen.setAttribute('aria-label', 'Ampliar ' + imagen.alt);
      function abrir() {
        origen = imagen;
        ampliada.src = imagen.src;
        ampliada.alt = imagen.alt;
        dialogo.showModal();
        cerrar.focus();
      }
      imagen.addEventListener('click', abrir);
      imagen.addEventListener('keydown', (evento) => {
        if (evento.key === 'Enter' || evento.key === ' ') {
          evento.preventDefault();
          abrir();
        }
      });
    });
    cerrar.addEventListener('click', () => dialogo.close());
    dialogo.addEventListener('close', () => {
      if (origen) origen.focus();
    });
    ```

## ✅ Checklist de comprobación

- [ ] La cuadrícula se adapta a pantallas estrechas y las imágenes usan `loading="lazy"`.
- [ ] Cada miniatura abre la imagen en un diálogo y el botón o Escape lo cierran.
- [ ] Se puede abrir con teclado y el foco vuelve a la miniatura al cerrar.

## 🚀 Retos extra

- [ ] **Filtros** por categoría.
- [ ] **Skeleton loader** mientras cargan.
- [ ] **Modo masonry** con CSS columns.

---

[← Volver a retos](../retos.md){ .md-button }
[🎯 Ir al Reto #5](reto-5.md){ .md-button .md-button--primary }
