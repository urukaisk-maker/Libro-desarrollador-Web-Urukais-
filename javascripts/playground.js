/**
 * Playground Runtime
 * Ejecuta HTML, CSS y JS en un iframe aislado con sandbox.
 * Soporta múltiples editores en la misma página.
 */

(function () {
  'use strict';

  /**
   * Inicializa un editor playground individual
   * @param {HTMLElement} container - Elemento contenedor .playground o .playground-ejercicio
   */
  function initPlayground(container) {
    // Detectar tipo de playground
    const isExercise = container.classList.contains('playground-ejercicio');
    const prefix = isExercise ? 'data-' : 'pg-';

    // Elementos del editor
    const tabs = container.querySelectorAll('.playground__tab');
    const textareas = container.querySelectorAll('.playground__textarea');
    const runBtn = container.querySelector('[data-run]') || container.querySelector('#pg-run');
    const resetBtn = container.querySelector('#pg-reset');
    const output = container.querySelector('[data-output]') || container.querySelector('#pg-output');

    if (!output) return;

    // Estado actual
    let currentLang = 'html';

    // Cambiar pestaña
    tabs.forEach((tab) => {
      tab.addEventListener('click', () => {
        const lang = tab.dataset.lang;
        if (lang === currentLang) return;

        tabs.forEach((t) => t.classList.toggle('is-active', t === tab));
        textareas.forEach((ta) => ta.classList.toggle('is-hidden', ta.dataset.lang !== lang));
        currentLang = lang;
      });
    });

    // Ejecutar código
    function run() {
      const html = container.querySelector(`textarea[data-lang="html"]`).value;
      const css = container.querySelector(`textarea[data-lang="css"]`).value;
      const js = container.querySelector(`textarea[data-lang="js"]`).value;

      const content = `
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <style>${css}</style>
</head>
<body>
  ${html}
  <script>
    try {
      ${js}
    } catch (e) {
      console.error(e);
      document.body.innerHTML += '<pre style="color:red;padding:1rem;background:#fee;">' + e.message + '</pre>';
    }
  <\/script>
</body>
</html>`;

      output.srcdoc = content;
    }

    // Reiniciar a valores por defecto (solo en playground principal)
    if (resetBtn) {
      const defaults = {
        html: container.querySelector('textarea[data-lang="html"]').getAttribute('data-default') || container.querySelector('textarea[data-lang="html"]').value,
        css: container.querySelector('textarea[data-lang="css"]').getAttribute('data-default') || container.querySelector('textarea[data-lang="css"]').value,
        js: container.querySelector('textarea[data-lang="js"]').getAttribute('data-default') || container.querySelector('textarea[data-lang="js"]').value,
      };

      resetBtn.addEventListener('click', () => {
        container.querySelector('textarea[data-lang="html"]').value = defaults.html;
        container.querySelector('textarea[data-lang="css"]').value = defaults.css;
        container.querySelector('textarea[data-lang="js"]').value = defaults.js;
        run();
      });
    }

    // Guardar defaults en atributos para reset
    textareas.forEach((ta) => {
      if (!ta.hasAttribute('data-default')) {
        ta.setAttribute('data-default', ta.value);
      }
    });

    // Event listeners
    if (runBtn) {
      runBtn.addEventListener('click', run);
    }

    // Ctrl+Enter para ejecutar
    textareas.forEach((ta) => {
      ta.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
          e.preventDefault();
          run();
        }
      });
    });

    // Ejecutar al cargar (solo playground principal)
    if (!isExercise) {
      run();
    }
  }

  /**
   * Inicializa todos los playgrounds en la página
   */
  function initAll() {
    const playgrounds = document.querySelectorAll('.playground, .playground-ejercicio');
    playgrounds.forEach(initPlayground);
  }

  // Inicializar cuando el DOM esté listo
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAll);
  } else {
    initAll();
  }

  // Re-inicializar en navegación instantánea (MkDocs Material)
  if (typeof document$ !== 'undefined') {
    document$.subscribe(initAll);
  }
})();