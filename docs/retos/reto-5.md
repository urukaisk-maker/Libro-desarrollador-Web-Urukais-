---
description: "Reto 5: Validador de formulario. Practica tus habilidades de desarrollo web con este desafío del Libro del Desarrollador Web."
---
# 🎯 Reto #5: Validador de formulario

!!! quote "Reto de nivel intermedio"
    Construye un formulario con validación en tiempo real usando la Constraint Validation API. Ideal para practicar formularios y accesibilidad.

---

## 🎯 Objetivo

Crea un formulario de registro con:

1. Campos: **email**, **contraseña**, **confirmar contraseña**.
2. Validación **en tiempo real**.
3. Mensajes de **error descriptivos**.
4. **Accesibilidad** (aria-invalid, aria-describedby).
5. Que no se pueda enviar si hay errores.

## 🧠 Conceptos

- Constraint Validation API
- Eventos `input` y `blur`
- Accesibilidad

## 🖥️ Editor

<div class="playground-ejercicio" data-ejercicio="reto-5">
<div class="playground__editor">
<div class="playground__tabs">
<button class="playground__tab is-active" data-lang="html">HTML</button>
<button class="playground__tab" data-lang="css">CSS</button>
<button class="playground__tab" data-lang="js">JS</button>
</div>
<textarea class="playground__textarea" data-lang="html" spellcheck="false"><form id="registro" novalidate>
  <div>
    <label for="email">Email</label>
    <input type="email" id="email" name="email" aria-describedby="email-error" required>
    <small class="error" id="email-error"></small>
  </div>
  <div>
    <label for="password">Contraseña</label>
    <input type="password" id="password" name="password" aria-describedby="password-error" required minlength="8">
    <small class="error" id="password-error"></small>
  </div>
  <div>
    <label for="confirmar">Confirmar contraseña</label>
    <input type="password" id="confirmar" name="confirmar" aria-describedby="confirmar-error" required>
    <small class="error" id="confirmar-error"></small>
  </div>
  <button type="submit">Registrarse</button>
</form></textarea>
<textarea class="playground__textarea is-hidden" data-lang="css" spellcheck="false">body { font-family: system-ui; padding: 1.5rem; }
form { max-width: 400px; }
div { margin-bottom: 1rem; display: flex; flex-direction: column; }
label { font-weight: 600; font-size: .85rem; margin-bottom: .25rem; }
input { padding: .5rem; border: 1px solid #ddd; border-radius: 6px; }
input.invalido { border-color: #dc3545; }
.error { color: #dc3545; font-size: .75rem; margin-top: .25rem; min-height: 1rem; }
button { padding: .75rem 1.5rem; background: #6a5acd; color: #fff; border: none; border-radius: 6px; cursor: pointer; }</textarea>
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


??? tip "Pista 1 — Usa `input.validity` y `novalidate`"

    El formulario ya incluye `novalidate`; inspecciona `input.validity` (`valueMissing`, `typeMismatch`, `tooShort`) para generar mensajes claros en `#<id>-error` y bloquear envíos inválidos con `e.preventDefault()`.


??? tip "Pista 2 — Valida coincidencia y sincroniza atributos ARIA"

    Comprueba que `confirmar.value === password.value`. Los campos ya están asociados a sus errores mediante `aria-describedby`; alterna `aria-invalid="true"` o `"false"` junto con la clase `invalido`.


??? tip "Pista 3 — Revalida en `input`, `blur` y al editar `password`"

    Escucha `input` y `blur` en los tres campos, y si el usuario cambia `password` cuando `confirmar` ya tiene valor, revalida también `confirmar`.

??? success "Solución de ejemplo"
    Es una demostración local: no envía datos ni crea ninguna cuenta. No uses contraseñas reales.

    ```javascript
    const form = document.getElementById('registro');
    const email = document.getElementById('email');
    const password = document.getElementById('password');
    const confirmar = document.getElementById('confirmar');
    const campos = [email, password, confirmar];

    function actualizarCoincidencia() {
      confirmar.setCustomValidity(
        confirmar.value && confirmar.value !== password.value
          ? 'Las contraseñas no coinciden' : ''
      );
    }

    function validar(input) {
      const estado = input.validity;
      let mensaje = '';
      if (estado.valueMissing) mensaje = 'Este campo es obligatorio';
      else if (estado.typeMismatch) mensaje = 'Introduce un email válido';
      else if (estado.tooShort) mensaje = 'Mínimo ' + input.minLength + ' caracteres';
      else if (estado.customError) mensaje = input.validationMessage;
      else if (!estado.valid) mensaje = 'Valor inválido';
      document.getElementById(input.id + '-error').textContent = mensaje;
      input.classList.toggle('invalido', Boolean(mensaje));
      input.setAttribute('aria-invalid', mensaje ? 'true' : 'false');
      return !mensaje;
    }

    campos.forEach((input) => {
      function revisar() {
        actualizarCoincidencia();
        validar(input);
        if (input === password && confirmar.value) validar(confirmar);
      }
      input.addEventListener('input', revisar);
      input.addEventListener('blur', revisar);
    });
    form.addEventListener('submit', (evento) => {
      evento.preventDefault();
      actualizarCoincidencia();
      const resultados = campos.map(validar); // Revisar todos, no solo el primero.
      const primerError = resultados.indexOf(false);
      if (primerError !== -1) campos[primerError].focus();
      else alert('Formulario válido (demostración; no se ha enviado).');
    });
    ```

## ✅ Checklist de comprobación


- [ ] Valida `email`, `password` (mínimo 8 caracteres) y `confirmar` (coincide con `password`) en tiempo real (`input` y `blur`).

- [ ] Muestra mensajes descriptivos en `#<id>-error`, actualiza `aria-invalid` y vincula `aria-describedby`.

- [ ] Impide enviar el formulario (`submit`) si hay errores y confirma el envío solo cuando es válido.

## 🚀 Retos extra

- [ ] **Indicador de fortaleza** de contraseña.
- [ ] **Términos y condiciones** con checkbox.
- [ ] **Medidor de progreso** del formulario.

---

[← Volver a retos](../retos.md){ .md-button }
[🎯 Ver todos los retos](../retos.md){ .md-button .md-button--primary }

## Pistas y criterios de evaluación

- Valida correctamente los campos y muestra mensajes claros.
- Usa la Constraint Validation API y accesibilidad ARIA.
- Evita que el formulario se envíe con errores.
