// service-worker-registration.js
// Registra el Service Worker para la PWA (+ recarga cuando llega una versión nueva).

(function () {
  'use strict';

  if (!('serviceWorker' in navigator)) return;

  // En la primera visita no hay controlador: no hay que recargar.
  const hadController = Boolean(navigator.serviceWorker.controller);
  let refreshing = false;

  // Si un nuevo SW toma el control, recarga una sola vez.
  navigator.serviceWorker.addEventListener('controllerchange', function () {
    if (!hadController || refreshing) return;
    refreshing = true;
    console.log('[SW] Nueva versión activa. Recargando…');
    window.location.reload();
  });

  window.addEventListener('load', function () {
    navigator.serviceWorker.register('/sw.js')
      .then(function (registration) {
        console.log('[SW] Registrado con éxito:', registration.scope);

        registration.addEventListener('updatefound', function () {
          const newWorker = registration.installing;
          if (!newWorker) return;

          newWorker.addEventListener('statechange', function () {
            if (newWorker.state === 'installed' && navigator.serviceWorker.controller) {
              // No bloqueamos la navegación con un confirm(): el SW nuevo toma el
              // control y el listener de `controllerchange` recarga una sola vez,
              // ya con el HTML y el CSS de la misma versión.
              console.log('[SW] Nueva versión disponible.');
              newWorker.postMessage({ type: 'SKIP_WAITING' });
            }
          });
        });
      })
      .catch(function (error) {
        console.error('[SW] Error en registro:', error);
      });
  });
})();
