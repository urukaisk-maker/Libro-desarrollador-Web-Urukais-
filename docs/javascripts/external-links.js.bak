// external-links.js — Abrir enlaces externos en pestaña nueva
// Compatible con Material for MkDocs navigation.instant

(function () {
  'use strict';

  function bootstrap() {
    var links = document.querySelectorAll('a[href^="http"]');
    links.forEach(function (link) {
      if (link.getAttribute('target')) return;
      if (link.hostname === window.location.hostname) return;
      link.setAttribute('target', '_blank');
      link.setAttribute('rel', 'noopener noreferrer');
    });
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(bootstrap);
  } else {
    document.addEventListener('DOMContentLoaded', bootstrap);
  }
})();