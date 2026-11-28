/**
 * Theme Toggle Enhancement
 * Mejora el toggle de tema de Material para MkDocs
 */

(function () {
  'use strict';

  const STORAGE_KEY = 'md-color-scheme';

  function getSystemTheme() {
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'slate' : 'default';
  }

  function applyTheme(scheme) {
    document.body.setAttribute('data-md-color-scheme', scheme);
    localStorage.setItem(STORAGE_KEY, scheme);
  }

  function initThemeToggle() {
    const toggles = document.querySelectorAll('[data-md-color-scheme]');
    toggles.forEach((toggle) => {
      toggle.addEventListener('change', (e) => {
        const scheme = e.target.value || (e.target.checked ? 'slate' : 'default');
        applyTheme(scheme);
      });
    });

    // Sync with system preference changes
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (!stored) {
        applyTheme(e.matches ? 'slate' : 'default');
      }
    });
  }

  // Restore theme on load
  function restoreTheme() {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) {
      applyTheme(stored);
    }
  }

  restoreTheme();

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initThemeToggle);
  } else {
    initThemeToggle();
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(initThemeToggle);
  }
})();