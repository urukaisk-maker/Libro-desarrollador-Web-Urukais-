/**
 * Command Palette
 * Paleta de comandos tipo VS Code (Ctrl+K / Ctrl+P)
 */

(function () {
  'use strict';

  const PALETTE_KEY = 'command-palette';
  let palette = null;
  let input = null;
  let results = null;
  let items = [];

  function buildItems() {
    items = [];
    document.querySelectorAll('.md-nav__link[href]').forEach((link) => {
      const href = link.getAttribute('href');
      const text = link.textContent.trim();
      if (href && text && !href.startsWith('#')) {
        items.push({ title: text, url: href, element: link });
      }
    });
  }

  function filterItems(query) {
    const q = query.toLowerCase();
    return items.filter((item) => item.title.toLowerCase().includes(q));
  }

  function renderResults(filtered) {
    results.innerHTML = '';
    if (filtered.length === 0) {
      results.innerHTML = '<div class="cp-empty">No se encontraron resultados</div>';
      return;
    }
    filtered.slice(0, 8).forEach((item, idx) => {
      const el = document.createElement('div');
      el.className = 'cp-item' + (idx === 0 ? ' cp-selected' : '');
      el.dataset.url = item.url;
      el.innerHTML = `<span class="cp-title">${item.title}</span>`;
      results.appendChild(el);
    });
  }

  function selectResult(direction) {
    const selected = results.querySelector('.cp-selected');
    const items = results.querySelectorAll('.cp-item');
    if (!items.length) return;
    let idx = Array.from(items).indexOf(selected);
    idx = (idx + direction + items.length) % items.length;
    items.forEach((el, i) => el.classList.toggle('cp-selected', i === idx));
  }

  function openSelected() {
    const selected = results.querySelector('.cp-selected');
    if (selected) {
      window.location.href = selected.dataset.url;
      closePalette();
    }
  }

  function openPalette() {
    if (palette.classList.contains('cp-open')) return;
    buildItems();
    palette.classList.add('cp-open');
    input.value = '';
    input.focus();
    renderResults(items);
    document.body.style.overflow = 'hidden';
  }

  function closePalette() {
    palette.classList.remove('cp-open');
    document.body.style.overflow = '';
  }

  function createPalette() {
    palette = document.createElement('div');
    palette.className = 'command-palette';
    palette.innerHTML = `
      <div class="cp-backdrop"></div>
      <div class="cp-window">
        <div class="cp-header">
          <kbd>⌘</kbd><kbd>K</kbd>
          <input type="text" class="cp-input" placeholder="Buscar páginas..." autocomplete="off" spellcheck="false">
          <kbd>Esc</kbd>
        </div>
        <div class="cp-results"></div>
        <div class="cp-footer">↑↓ Navegar · Enter Abrir · Esc Cerrar</div>
      </div>
    `;
    input = palette.querySelector('.cp-input');
    results = palette.querySelector('.cp-results');

    // Events
    palette.querySelector('.cp-backdrop').addEventListener('click', closePalette);
    input.addEventListener('input', () => renderResults(filterItems(input.value)));
    input.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        selectResult(1);
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        selectResult(-1);
      } else if (e.key === 'Enter') {
        e.preventDefault();
        openSelected();
      } else if (e.key === 'Escape') {
        closePalette();
      }
    });

    document.body.appendChild(palette);

    // Global shortcut: Ctrl/Cmd + K
    document.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        openPalette();
      }
      if (e.key === '/' && e.target === document.body) {
        e.preventDefault();
        openPalette();
      }
    });
  }

  function init() {
    createPalette();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(() => {
      if (palette) palette.remove();
      createPalette();
    });
  }
})();