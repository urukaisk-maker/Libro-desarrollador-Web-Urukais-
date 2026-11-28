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
      // SVG construido con la API de DOM (sin innerHTML): más seguro y permite
      // reutilizar exactamente el mismo icono en cualquier tema.
      const SVG_NS = 'http://www.w3.org/2000/svg';
      const svg = document.createElementNS(SVG_NS, 'svg');
      svg.setAttribute('viewBox', '0 0 24 24');
      svg.setAttribute('width', '20');
      svg.setAttribute('height', '20');
      svg.setAttribute('aria-hidden', 'true');
      svg.setAttribute('focusable', 'false');

      const path = document.createElementNS(SVG_NS, 'path');
      path.setAttribute('fill', 'currentColor');
      path.setAttribute(
        'd',
        'M16 12a2 2 0 0 1 2-2 2 2 0 0 1 2 2 2 2 0 0 1-2 2 2 2 0 0 1-2-2' +
          'm-6 0a2 2 0 0 1 2-2 2 2 0 0 1 2 2 2 2 0 0 1-2 2 2 2 0 0 1-2-2' +
          'm-6 0a2 2 0 0 1 2-2 2 2 0 0 1 2 2 2 2 0 0 1-2 2 2 2 0 0 1-2-2z'
      );
      svg.appendChild(path);
      triggerBtn.appendChild(svg);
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

  // ─── SEO: aria-label descriptivo en los headerlinks "¶" ────────
  function fixHeaderlinkAria() {
    document.querySelectorAll('.headerlink').forEach(function (el) {
      if (el.getAttribute('aria-label')) return;
      var heading = el.closest('h1, h2, h3, h4, h5, h6');
      var text = heading
        ? heading.textContent.replace('¶', '').trim()
        : '';
      el.setAttribute(
        'aria-label',
        text ? 'Enlace permanente a: ' + text : 'Enlace permanente'
      );
    });
  }

  // ─── SEO: alt descriptivo en el logo del header ─────────────────
  function fixLogoAlt() {
    document.querySelectorAll('a.md-logo img, a.md-nav__button.md-logo img').forEach(function (el) {
      if (!el.getAttribute('alt') || el.getAttribute('alt') === 'logo') {
        el.setAttribute('alt', 'Libro del Desarrollador Web — Urukais');
      }
    });
  }

  // ─── Bootstrap: carga inicial + cada navegación SPA ────────────
  function bootstrapAll() {
    initProjectMenu();
    fixSearchAria();
    fixEditLinkAria();
    fixProgressbarAria();
    fixHeaderlinkAria();
    fixLogoAlt();
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(bootstrapAll);
  } else {
    document.addEventListener('DOMContentLoaded', bootstrapAll);
  }

  // ─── MutationObserver: captura el progressbar dinámico ─────────
  const progressObserver = new MutationObserver(fixProgressbarAria);
  progressObserver.observe(document.body, { childList: true, subtree: true });
})();