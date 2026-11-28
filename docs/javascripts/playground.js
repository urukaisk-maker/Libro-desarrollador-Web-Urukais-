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
  // Permisos del iframe: solo lo imprescindible para que el ejemplo funcione.
  // Nada de allow-same-origin (eso permitiría al código del usuario leer el DOM
  // del libro y su localStorage). Sin allow-top-navigation no puede redirigir.
  const SANDBOX = 'allow-scripts allow-modals allow-forms allow-popups';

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
      const html = (container.querySelector('textarea[data-lang="html"]') || {}).value || '';
      const css = (container.querySelector('textarea[data-lang="css"]') || {}).value || '';
      const js = (container.querySelector('textarea[data-lang="js"]') || {}).value || '';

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
    'use strict';
    (function () {
      // Muestra el error en el propio iframe sin tocar el DOM del libro.
      function mostrarError(mensaje) {
        var pre = document.createElement('pre');
        pre.style.cssText = 'color:#b91c1c;background:#fee2e2;padding:.75rem 1rem;' +
                            'border-radius:6px;margin:1rem;white-space:pre-wrap;font-size:.85rem';
        pre.textContent = 'Error en tu código: ' + mensaje;
        document.body.appendChild(pre);
      }
      window.addEventListener('error', function (e) {
        mostrarError(e.message || 'error desconocido');
      });
      try {
        ${js}
      } catch (e) {
        mostrarError(e && e.message ? e.message : String(e));
      }
    })();
  <\/script>
</body>
</html>`;

      output.setAttribute('sandbox', SANDBOX);
      output.removeAttribute('allow');
      output.srcdoc = content;
    }

    // Reiniciar a valores por defecto (solo en playground principal)
    if (resetBtn) {
      const taHtml = container.querySelector('textarea[data-lang="html"]');
      const taCss = container.querySelector('textarea[data-lang="css"]');
      const taJs = container.querySelector('textarea[data-lang="js"]');

      const defaults = {
        html: (taHtml && (taHtml.getAttribute('data-default') || taHtml.value)) || '',
        css: (taCss && (taCss.getAttribute('data-default') || taCss.value)) || '',
        js: (taJs && (taJs.getAttribute('data-default') || taJs.value)) || '',
      };

      resetBtn.addEventListener('click', () => {
        if (taHtml) taHtml.value = defaults.html;
        if (taCss) taCss.value = defaults.css;
        if (taJs) taJs.value = defaults.js;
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