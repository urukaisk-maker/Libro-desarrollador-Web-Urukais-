/**
 * Project Menu Overlay
 * Menú lateral con accesos rápidos y estadísticas del proyecto
 */

(function () {
  'use strict';

  const menu = document.getElementById('uruProjectMenu');
  if (!menu) return;

  const openBtn = document.querySelector('[data-md-component="palette"]') || document.querySelector('.md-header__button[for="__drawer"]');
  const closeBtn = menu.querySelector('.uru-pm__close') || menu.querySelector('[aria-label="Cerrar"]');

  function openMenu() {
    menu.setAttribute('aria-hidden', 'false');
    menu.classList.add('uru-pm--open');
    document.body.style.overflow = 'hidden';
    closeBtn?.focus();
  }

  function closeMenu() {
    menu.setAttribute('aria-hidden', 'true');
    menu.classList.remove('uru-pm--open');
    document.body.style.overflow = '';
  }

  // Toggle on logo click (header logo)
  const logo = document.querySelector('.md-header__button.md-logo');
  if (logo) {
    logo.addEventListener('click', (e) => {
      if (e.target.closest('.md-logo img')) {
        e.preventDefault();
        menu.getAttribute('aria-hidden') === 'true' ? openMenu() : closeMenu();
      }
    });
  }

  // Close button
  if (closeBtn) {
    closeBtn.addEventListener('click', closeMenu);
  }

  // Close on backdrop click
  menu.addEventListener('click', (e) => {
    if (e.target === menu) closeMenu();
  });

  // Close on Escape
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && menu.getAttribute('aria-hidden') === 'false') {
      closeMenu();
    }
  });

  // Close on link click
  menu.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', closeMenu);
  });
})();