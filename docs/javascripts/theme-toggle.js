// theme-toggle.js — Cambio de tema con animación circular (View Transitions API)
//
// IMPORTANTE: el cambio de tema lo hace Material for MkDocs con sus dos radios
// (<input class="md-option" type="radio" name="__palette">). Este script NO
// toca el estado del tema: solo añade una transición circular opcional desde el
// punto donde se pulsa. Si la API no existe o el usuario prefiere menos
// movimiento, el conmutador sigue funcionando exactamente igual, sin JS.

(function () {
  'use strict';

  var prefersReducedMotion = window.matchMedia
    ? window.matchMedia('(prefers-reduced-motion: reduce)')
    : { matches: false };

  function initThemeRipple() {
    var palette = document.querySelector('[data-md-component="palette"]');
    if (!palette) return;
    if (palette.dataset.rippleInit === 'true') return;
    palette.dataset.rippleInit = 'true';

    // Sin soporte de View Transitions: no hacemos nada, Material conmuta igual.
    if (typeof document.startViewTransition !== 'function') return;

    var labels = palette.querySelectorAll('label');
    if (!labels.length) return;

    var applying = false;

    labels.forEach(function (label) {
      label.addEventListener('click', function (event) {
        // Segundo click sintético dentro de la transición: dejamos pasar.
        if (applying || prefersReducedMotion.matches) return;

        var rect = label.getBoundingClientRect();
        var x = event.clientX || rect.left + rect.width / 2;
        var y = event.clientY || rect.top + rect.height / 2;
        var root = document.documentElement;
        root.style.setProperty('--theme-toggle-x', x + 'px');
        root.style.setProperty('--theme-toggle-y', y + 'px');

        // Dejamos que el navegador haga su trabajo (marcar el radio y cambiar el
        // tema) dentro de la transición de vista, para que el "círculo" revele
        // el tema nuevo en lugar de aparecer un parpadeo.
        event.preventDefault();

        function aplicarTema() {
          applying = true;
          try {
            label.click();
          } finally {
            applying = false;
          }
        }

        // Si la transición falla por lo que sea, el tema se cambia igualmente:
        // el conmutador NUNCA debe quedarse bloqueado.
        try {
          var transition = document.startViewTransition(aplicarTema);
          if (transition && transition.finished) {
            transition.finished.finally(function () {
              root.style.removeProperty('--theme-toggle-x');
              root.style.removeProperty('--theme-toggle-y');
            });
          }
        } catch (err) {
          aplicarTema();
        }
      });
    });
  }

  function boot() {
    initThemeRipple();
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(boot);
  } else if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
