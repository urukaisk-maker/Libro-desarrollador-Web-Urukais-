/**
 * Service Worker Registration
 * Registra el Service Worker para funcionalidad PWA
 */

(function () {
  'use strict';

  if (!('serviceWorker' in navigator)) {
    return;
  }

  function registerSW() {
    navigator.serviceWorker
      .register('/sw.js', { scope: '/' })
      .then((registration) => {
        console.log('SW: Registered with scope', registration.scope);

        // Check for updates
        registration.addEventListener('updatefound', () => {
          const newWorker = registration.installing;
          newWorker.addEventListener('statechange', () => {
            if (newWorker.state === 'installed' && navigator.serviceWorker.controller) {
              // New version available
              showUpdateNotification(registration);
            }
          });
        });
      })
      .catch((err) => {
        console.warn('SW: Registration failed', err);
      });
  }

  function showUpdateNotification(registration) {
    // Create notification banner
    const banner = document.createElement('div');
    banner.className = 'sw-update-banner';
    banner.innerHTML = `
      <p>Hay una nueva versión disponible.</p>
      <button id="sw-update-btn">Actualizar</button>
      <button id="sw-dismiss-btn" aria-label="Descartar">×</button>
    `;
    document.body.appendChild(banner);

    document.getElementById('sw-update-btn').addEventListener('click', () => {
      registration.waiting?.postMessage({ type: 'SKIP_WAITING' });
      window.location.reload();
    });

    document.getElementById('sw-dismiss-btn').addEventListener('click', () => {
      banner.remove();
    });
  }

  // Register when page loads
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', registerSW);
  } else {
    registerSW();
  }
})();