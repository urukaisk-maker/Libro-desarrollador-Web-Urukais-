// command-palette.js — Buscador rápido tipo VSCode (Ctrl+K / Cmd+K)
// Compatible con Material for MkDocs navigation.instant

(function () {
  'use strict';

  let pages = [];
  let overlay = null;
  let input = null;
  let list = null;
  let selectedIndex = 0;
  let filtered = [];
  let globalShortcutsBound = false;

  function collectPages() {
    pages = [];
    document.querySelectorAll('.md-nav__link[href]').forEach((link) => {
      const href = link.getAttribute('href');
      const label = link.textContent.trim();
      if (!href || !label) return;
      if (href.startsWith('#') || href.startsWith('javascript:')) return;
      if (!pages.some((p) => p.href === href)) {
        pages.push({ href, label });
      }
    });
  }

  function render() {
    if (!list) return;
    list.replaceChildren();
    if (!filtered.length) {
      const empty = document.createElement('li');
      empty.className = 'command-empty';
      empty.textContent = 'Sin resultados';
      list.appendChild(empty);
      return;
    }

    filtered.forEach((page, index) => {
      const item = document.createElement('li');
      item.className = `command-item ${index === selectedIndex ? 'selected' : ''}`;
      item.dataset.index = String(index);
      item.setAttribute('role', 'option');
      item.setAttribute('aria-selected', String(index === selectedIndex));

      const icon = document.createElement('span');
      icon.className = 'icon';
      icon.setAttribute('aria-hidden', 'true');
      icon.textContent = '📄';

      const label = document.createElement('span');
      label.className = 'label';
      label.textContent = page.label;
      item.append(icon, label);
      list.appendChild(item);
    });
  }

  function filter(query) {
    const q = (query || '').toLowerCase().trim();
    filtered = q
      ? pages.filter((p) => p.label.toLowerCase().includes(q))
      : pages;
    selectedIndex = 0;
    render();
  }

  function open() {
    if (!overlay) return;
    overlay.classList.add('active');
    input.value = '';
    filter('');
    setTimeout(() => input && input.focus(), 50);
  }

  function close() {
    if (!overlay) return;
    overlay.classList.remove('active');
  }

  function go(href) {
    if (!href) return;
    try {
      const destination = new URL(href, document.baseURI);
      // El selector solo navega por el libro: no aceptes esquemas ni orígenes
      // externos aunque un enlace del menú se haya manipulado.
      if (destination.origin === window.location.origin) {
        window.location.assign(destination.href);
      }
    } catch {
      // Un destino mal formado no debe interrumpir el buscador.
    }
  }

  function buildOverlay() {
    overlay = document.createElement('div');
    overlay.id = 'cmd-palette-overlay';
    overlay.className = 'command-palette-overlay';
    overlay.setAttribute('role', 'dialog');
    overlay.setAttribute('aria-label', 'Buscador de páginas');
    overlay.innerHTML = `
      <div class="command-palette">
        <input
          type="text"
          class="command-input"
          placeholder="Buscar página… (Esc para cerrar)"
          aria-label="Buscar página"
          autocomplete="off"
          autofocus
        >
        <ul class="command-list" role="listbox"></ul>
      </div>
    `;
    document.body.appendChild(overlay);

    input = overlay.querySelector('.command-input');
    list = overlay.querySelector('.command-list');

    input.addEventListener('input', (e) => filter(e.target.value));

    input.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        selectedIndex = Math.min(selectedIndex + 1, filtered.length - 1);
        render();
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        selectedIndex = Math.max(selectedIndex - 1, 0);
        render();
      } else if (e.key === 'Enter') {
        e.preventDefault();
        if (filtered[selectedIndex]) go(filtered[selectedIndex].href);
      } else if (e.key === 'Escape') {
        close();
      }
    });

    list.addEventListener('click', (e) => {
      const item = e.target.closest('.command-item');
      const index = item ? Number(item.dataset.index) : -1;
      if (Number.isInteger(index) && index >= 0 && filtered[index]) {
        go(filtered[index].href);
      }
    });

    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) close();
    });

    filter('');
  }

  function bindGlobalShortcuts() {
    if (globalShortcutsBound) return;
    globalShortcutsBound = true;

    document.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        if (overlay && overlay.classList.contains('active')) close();
        else open();
      }
      if (e.key === 'Escape' && overlay && overlay.classList.contains('active')) {
        close();
      }
    });
  }

  document$.subscribe(() => {
    collectPages();

    const existing = document.getElementById('cmd-palette-overlay');

    if (existing) {
      overlay = existing;
      input = existing.querySelector('.command-input');
      list = existing.querySelector('.command-list');
      filter(input ? input.value : '');
    } else {
      buildOverlay();
    }

    bindGlobalShortcuts();
  });
})();