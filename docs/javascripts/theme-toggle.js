// theme-toggle.js — Cambio de tema con animación circular (View Transitions API)
//
// No interceptamos el evento `change`: eso peleaba con el gestor de paletas de
// Material (doble aplicación del tema y el radio quedaba desmarcado). En su
// lugar envolvemos el click del label en `startViewTransition`, de modo que
// Material reciba un único `change` nativo pero el repintado ocurra dentro de
// la transición.
(function () {
  'use strict';

  function initThemeToggle() {
    const palette = document.querySelector('[data-md-component="palette"]');
    if (!palette || palette.dataset.viewTransition === 'true') return;

    // Sin View Transitions dejamos el comportamiento normal de Material.
    if (!document.startViewTransition) return;

    palette.dataset.viewTransition = 'true';

    const setOrigin = (event) => {
      const rect = palette.getBoundingClientRect();
      const x = event && event.clientX ? event.clientX : rect.left + rect.width / 2;
      const y = event && event.clientY ? event.clientY : rect.top + rect.height / 2;
      document.documentElement.style.setProperty('--theme-toggle-x', `${x}px`);
      document.documentElement.style.setProperty('--theme-toggle-y', `${y}px`);
    };

    setOrigin(null);

    // Click en cualquiera de los dos labels del toggle.
    palette.addEventListener(
      'click',
      (event) => {
        const label = event.target.closest('label');
        if (!label) return;

        // `label.control` resuelve el radio asociado vía el atributo `for`.
        const input =
          (label.control instanceof HTMLInputElement && label.control) ||
          document.getElementById(label.getAttribute('for') || '');
        if (!input) return;

        event.preventDefault();
        setOrigin(event);

        document.startViewTransition(() => {
          input.click(); // un único change nativo para Material
        });
      },
      true
    );
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(initThemeToggle);
  } else {
    document.addEventListener('DOMContentLoaded', initThemeToggle);
  }
})();
