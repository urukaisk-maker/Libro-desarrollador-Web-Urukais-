/**
 * Custom Site JavaScript
 * Funcionalidades personalizadas del sitio
 */

(function () {
  'use strict';

  // Smooth scroll for anchor links
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener('click', function (e) {
      const targetId = this.getAttribute('href').slice(1);
      const target = document.getElementById(targetId);
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        target.focus({ preventScroll: true });
      }
    });
  });

  // Copy code blocks
  document.querySelectorAll('pre code').forEach((block) => {
    const btn = document.createElement('button');
    btn.className = 'copy-code-btn';
    btn.textContent = 'Copiar';
    btn.setAttribute('aria-label', 'Copiar código al portapapeles');
    block.parentElement.style.position = 'relative';
    block.parentElement.appendChild(btn);

    btn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(block.textContent);
        btn.textContent = '✅ Copiado';
        setTimeout(() => (btn.textContent = 'Copiar'), 2000);
      } catch (e) {
        btn.textContent = 'Error';
        setTimeout(() => (btn.textContent = 'Copiar'), 2000);
      }
    });
  });

  // Keyboard navigation for tabs
  document.querySelectorAll('.playground__tab, .md-tabs__link').forEach((tab) => {
    tab.addEventListener('keydown', (e) => {
      const tabs = Array.from(tab.parentElement.querySelectorAll(tab.tagName.toLowerCase()));
      const idx = tabs.indexOf(tab);
      if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
        e.preventDefault();
        tabs[(idx + 1) % tabs.length].focus();
      } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
        e.preventDefault();
        tabs[(idx - 1 + tabs.length) % tabs.length].focus();
      }
    });
  });
})();