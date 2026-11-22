/**
 * Dropdown Menu
 * Menús desplegables accesibles
 */

(function () {
  'use strict';

  function initDropdowns() {
    document.querySelectorAll('[data-dropdown]').forEach((trigger) => {
      const targetId = trigger.getAttribute('data-dropdown');
      const dropdown = document.getElementById(targetId);
      if (!dropdown) return;

      let isOpen = false;

      function open() {
        dropdown.hidden = false;
        trigger.setAttribute('aria-expanded', 'true');
        isOpen = true;
      }

      function close() {
        dropdown.hidden = true;
        trigger.setAttribute('aria-expanded', 'false');
        isOpen = false;
      }

      function toggle() {
        isOpen ? close() : open();
      }

      trigger.addEventListener('click', (e) => {
        e.stopPropagation();
        toggle();
      });

      // Close on outside click
      document.addEventListener('click', (e) => {
        if (isOpen && !trigger.contains(e.target) && !dropdown.contains(e.target)) {
          close();
        }
      });

      // Close on Escape
      document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && isOpen) {
          close();
          trigger.focus();
        }
      });

      // Keyboard navigation inside dropdown
      dropdown.addEventListener('keydown', (e) => {
        const items = dropdown.querySelectorAll('[role="menuitem"], a, button');
        if (!items.length) return;
        const idx = Array.from(items).indexOf(document.activeElement);
        if (e.key === 'ArrowDown') {
          e.preventDefault();
          items[(idx + 1) % items.length].focus();
        } else if (e.key === 'ArrowUp') {
          e.preventDefault();
          items[(idx - 1 + items.length) % items.length].focus();
        } else if (e.key === 'Home') {
          e.preventDefault();
          items[0].focus();
        } else if (e.key === 'End') {
          e.preventDefault();
          items[items.length - 1].focus();
        }
      });

      // Initialize ARIA
      trigger.setAttribute('aria-haspopup', 'true');
      trigger.setAttribute('aria-expanded', 'false');
      dropdown.setAttribute('role', 'menu');
      dropdown.hidden = true;
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initDropdowns);
  } else {
    initDropdowns();
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(initDropdowns);
  }
})();