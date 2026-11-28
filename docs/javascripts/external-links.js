// external-links.js — Endurece todos los enlaces externos del sitio.
//
// · Añade target="_blank" a los enlaces externos (cómodo para el lector).
// · Añade SIEMPRE rel="noopener noreferrer" a cualquier enlace con target="_blank",
//   venga del Markdown, de una plantilla o de un widget. Sin noopener, la página
//   destino puede manipular la pestaña de origen (tabnabbing).
// · Compatible con la navegación instantánea de Material (document$).

(function () {
  'use strict';

  var EXTERNAL = /^https?:\/\//i;

  function harden(link) {
    var href = link.getAttribute('href') || '';
    if (!href || href.charAt(0) === '#') return;

    var isExternal = EXTERNAL.test(href) && link.hostname !== window.location.hostname;
    if (!isExternal) return;

    var rel = (link.getAttribute('rel') || '').toLowerCase().split(/\s+/).filter(Boolean);

    // Los enlaces internos con target propio no nos interesan; los externos sí.
    if (!link.getAttribute('target')) link.setAttribute('target', '_blank');

    if (link.getAttribute('target') === '_blank') {
      if (rel.indexOf('noopener') === -1) rel.push('noopener');
      if (rel.indexOf('noreferrer') === -1) rel.push('noreferrer');
      link.setAttribute('rel', rel.join(' '));
    }

    // Aviso accesible de que se abre en otra pestaña (solo la primera vez).
    if (!link.querySelector('.visually-hidden-newtab') && link.getAttribute('target') === '_blank') {
      var hint = document.createElement('span');
      hint.className = 'visually-hidden-newtab';
      hint.textContent = ' (se abre en una pestaña nueva)';
      link.appendChild(hint);
    }
  }

  function bootstrap() {
    document.querySelectorAll('a[href]').forEach(harden);
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(bootstrap);
  } else if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', bootstrap);
  } else {
    bootstrap();
  }
})();
