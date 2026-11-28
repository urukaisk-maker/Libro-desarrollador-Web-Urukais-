/**
 * External Links Handler
 * Abre enlaces externos en nueva pestaña con rel="noopener noreferrer"
 */

(function () {
  'use strict';

  function initExternalLinks() {
    document.querySelectorAll('a[href^="http"]').forEach((link) => {
      const url = new URL(link.href);
      if (url.origin !== window.location.origin) {
        link.setAttribute('target', '_blank');
        link.setAttribute('rel', 'noopener noreferrer');
      }
    });
  }

  // Run on DOM ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initExternalLinks);
  } else {
    initExternalLinks();
  }

  // Re-run on instant navigation
  if (typeof document$ !== 'undefined') {
    document$.subscribe(initExternalLinks);
  }
})();