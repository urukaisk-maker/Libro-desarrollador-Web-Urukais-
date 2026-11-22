(function () {
  'use strict';

  // ─── Menú de proyectos ─────────────────────────────────────────
  function initProjectMenu() {
    const menu = document.getElementById('uruProjectMenu');
    if (!menu || menu.dataset.init === 'true') return;
    menu.dataset.init = 'true';

    const headerInner = document.querySelector('.md-header__inner');
    const searchBtn = headerInner
      ? headerInner.querySelector('label[for="__search"]')
      : null;

    if (headerInner && searchBtn && !document.querySelector('.uru-menu-trigger')) {
      const triggerBtn = document.createElement('button');
      triggerBtn.type = 'button';
      triggerBtn.className = 'md-header__button md-icon uru-menu-trigger';
      triggerBtn.setAttribute('aria-label', 'Abrir menú del proyecto');
      triggerBtn.setAttribute('aria-expanded', 'false');
      triggerBtn.setAttribute('aria-controls', 'uruProjectMenu');
      triggerBtn.innerHTML =
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20">' +
        '<path fill="currentColor" d="M16 12a2 2 0 0 1 2-2 2 2 0 0 1 2 2 2 2 0 0 1-2 2 2 2 0 0 1-2-2' +
        'm-6 0a2 2 0 0 1 2-2 2 2 0 0 1 2 2 2 2 0 0 1-2 2 2 2 0 0 1-2-2' +
        'm-6 0a2 2 0 0 1 2-2 2 2 0 0 1 2 2 2 2 0 0 1-2 2 2 2 0 0 1-2-2z"/></svg>';
      searchBtn.parentNode.insertBefore(triggerBtn, searchBtn);
    }

    const trigger = document.querySelector('.uru-menu-trigger');
    if (!trigger) return;

    function open() {
      menu.classList.add('is-open');
      menu.setAttribute('aria-hidden', 'false');
      trigger.classList.add('is-active');
      trigger.setAttribute('aria-expanded', 'true');
    }

    function close() {
      menu.classList.remove('is-open');
      menu.setAttribute('aria-hidden', 'true');
      trigger.classList.remove('is-active');
      trigger.setAttribute('aria-expanded', 'false');
    }

    function toggle() {
      menu.classList.contains('is-open') ? close() : open();
    }

    trigger.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      toggle();
    });

    document.addEventListener('click', (e) => {
      if (
        menu.classList.contains('is-open') &&
        !menu.contains(e.target) &&
        !trigger.contains(e.target)
      ) {
        close();
      }
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && menu.classList.contains('is-open')) close();
    });
  }

  // ─── A11Y: aria-label del dialog de búsqueda ───────────────────
  function fixSearchAria() {
    document.querySelectorAll('.md-search[role="dialog"]').forEach(function (el) {
      if (!el.getAttribute('aria-label')) {
        el.setAttribute('aria-label', 'Búsqueda');
      }
    });
  }

  // ─── A11Y: aria-label de botones "Editar esta página" / "Ver código" ─
  function fixEditLinkAria() {
    document.querySelectorAll('.md-content__button, .md-content__button.md-icon').forEach(function (el) {
      if (!el.getAttribute('aria-label') && el.title) {
        el.setAttribute('aria-label', el.title);
      }
    });
  }

  // ─── A11Y: aria-label del progressbar de navigation.instant ───
  function fixProgressbarAria() {
    document.querySelectorAll('[role="progressbar"]').forEach(function (el) {
      if (!el.getAttribute('aria-label') && !el.getAttribute('aria-labelledby')) {
        el.setAttribute('aria-label', 'Progreso de carga');
      }
    });
  }

  // ─── Bootstrap: carga inicial + cada navegación SPA ────────────
  function bootstrapAll() {
    initProjectMenu();
    fixSearchAria();
    fixEditLinkAria();
    fixProgressbarAria();
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(bootstrapAll);
  } else {
    document.addEventListener('DOMContentLoaded', bootstrapAll);
  }

  // ─── MutationObserver: captura el progressbar dinámico ─────────
  // navigation.instant.progress crea/elimina el <div role="progressbar">
  // dinámicamente. Este observer le pone aria-label en cuanto aparece.
  const progressObserver = new MutationObserver(fixProgressbarAria);
  progressObserver.observe(document.body, { childList: true, subtree: true });
})();