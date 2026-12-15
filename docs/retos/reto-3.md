---
description: "Reto 3: Contador de clics. Practica tus habilidades de desarrollo web con este desafío del Libro del Desarrollador Web."
---
# 🎯 Reto #3: Contador de clics

!!! quote "Reto de nivel principiante"
    Un contador que persiste en localStorage, con botones para incrementar, decrementar y resetear. Ideal para practicar estado y persistencia.

---

## 🎯 Objetivo

Crea un contador con:

1. Botón **+1** y botón **-1**.
2. Botón de **reset**.
3. Persistencia con **localStorage**.
4. Que no baje de 0.

## 🧠 Conceptos

- Variables y estado
- localStorage
- Eventos

## 🖥️ Editor

!!! note "Persistencia y seguridad del editor"
    La vista previa se ejecuta en un iframe aislado, sin acceso a `localStorage`. Aquí puedes probar los botones y el límite de cero; para comprobar que el valor sobrevive a una recarga, ejecuta tu solución fuera de este iframe, en una página de prueba servida desde un origen propio y de confianza. No cambies el aislamiento del editor.

<div class="playground-ejercicio" data-ejercicio="reto-3">
<div class="playground__editor">
<div class="playground__tabs">
<button class="playground__tab is-active" data-lang="html">HTML</button>
<button class="playground__tab" data-lang="css">CSS</button>
<button class="playground__tab" data-lang="js">JS</button>
</div>
<textarea class="playground__textarea" data-lang="html" spellcheck="false"><h2 id="numero">0</h2>
<p id="estado-guardado" role="status"></p>
<button id="mas">+1</button>
<button id="menos">−1</button>
<button id="reset">Reset</button></textarea>
<textarea class="playground__textarea is-hidden" data-lang="css" spellcheck="false">body { font-family: system-ui; padding: 1.5rem; text-align: center; }
h2 { font-size: 4rem; color: #6a5acd; margin: 0 0 1rem; }
button { padding: .75rem 1.5rem; font-size: 1rem; margin: .25rem; border: none; border-radius: 6px; cursor: pointer; background: #6a5acd; color: #fff; }
#reset { background: #dc3545; }</textarea>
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


??? tip "Pista 1 — Hidrata el estado desde `localStorage`"

    En un entorno con almacenamiento disponible, lee la clave guardada en `localStorage`, conviértela a número y usa `0` si no hay un valor válido. En el iframe aislado, captura el error y conserva el valor en memoria durante esa ejecución.


??? tip "Pista 2 — Protege el límite inferior en `-1`"

    Antes de restar en `#menos`, comprueba `if (count > 0)` para que el contador nunca baje de `0`, y en `#reset` devuelve el contador a `0`.


??? tip "Pista 3 — Guarda cada cambio en `localStorage`"

    Cada vez que cambie `count` (`+1`, `-1` o `reset`), actualiza `#numero.textContent` y guarda el nuevo valor en `localStorage.setItem(...)`.

??? success "Solución de ejemplo"
    ```javascript
    const clave = 'reto-contador';
    const numero = document.getElementById('numero');
    const aviso = document.getElementById('estado-guardado');
    let cuenta = 0;

    try {
      const guardado = Number(localStorage.getItem(clave));
      if (Number.isInteger(guardado) && guardado >= 0) cuenta = guardado;
    } catch (error) {
      aviso.textContent = 'Sin almacenamiento: el valor solo dura esta ejecución.';
    }

    function mostrarYGuardar() {
      numero.textContent = cuenta;
      try {
        localStorage.setItem(clave, String(cuenta));
      } catch (error) {
        aviso.textContent = 'Sin almacenamiento: el valor solo dura esta ejecución.';
      }
    }

    document.getElementById('mas').addEventListener('click', () => {
      cuenta++;
      mostrarYGuardar();
    });
    document.getElementById('menos').addEventListener('click', () => {
      cuenta = Math.max(0, cuenta - 1);
      mostrarYGuardar();
    });
    document.getElementById('reset').addEventListener('click', () => {
      cuenta = 0;
      mostrarYGuardar();
    });
    mostrarYGuardar();
    ```

## ✅ Checklist de comprobación


- [ ] Los botones `+1`, `-1` y `Reset` actualizan `#numero`; fuera del iframe, en un origen con almacenamiento disponible, el valor persiste al recargar.

- [ ] El contador nunca baja de `0` al pulsar `-1`.

- [ ] No hay errores en consola y el estado inicial se carga de forma fiable.

## 🚀 Reto extra

- [ ] Muestra un aviso claro si el navegador bloquea el almacenamiento.

[← Volver a retos](../retos.md){ .md-button }
[🎯 Ir al Reto #4](reto-4.md){ .md-button .md-button--primary }

