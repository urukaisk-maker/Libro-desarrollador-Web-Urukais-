// service-worker-registration.js — Registro de la PWA
//
// · No registra el SW en localhost ni en file:// (evita "fantasmas" en desarrollo).
// · Registra con ruta relativa al scope, para que funcione en cualquier subcarpeta.
// · Avisa de actualizaciones con un toast accesible en lugar de confirm().
// · Si falla el registro, no rompe nada: el sitio sigue funcionando online.

(function () {
  'use strict';

  var isLocalHost = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(window.location.hostname);

  if (!('serviceWorker' in navigator)) return;
  if (isLocalHost || window.location.protocol === 'file:') return;

  // Ruta absoluta desde la raíz del sitio publicado (GitHub Pages sirve en /).
  var swUrl = new URL('sw.js', document.baseURI).href;

  function showUpdateToast(onReload) {
    if (document.getElementById('sw-update-toast')) return;

    var toast = document.createElement('div');
    toast.id = 'sw-update-toast';
    toast.className = 'sw-update-toast';
    toast.setAttribute('role', 'status');
    toast.setAttribute('aria-live', 'polite');

    var text = document.createElement('span');
    text.textContent = 'Hay una versión nueva del libro disponible.';

    var reloadBtn = document.createElement('button');
    reloadBtn.type = 'button';
    reloadBtn.className = 'sw-update-toast__btn';
    reloadBtn.textContent = 'Actualizar';
    reloadBtn.addEventListener('click', onReload);

    var closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'sw-update-toast__close';
    closeBtn.setAttribute('aria-label', 'Descartar aviso');
    closeBtn.textContent = '×';
    closeBtn.addEventListener('click', function () {
      toast.remove();
    });

    toast.append(text, reloadBtn, closeBtn);
    document.body.appendChild(toast);
  }

  window.addEventListener('load', function () {
    navigator.serviceWorker
      .register(swUrl, { scope: './' })
      .then(function (registration) {
        // ¿Ya hay una versión esperando relevo?
        if (registration.waiting && navigator.serviceWorker.controller) {
          showUpdateToast(function () {
            registration.waiting.postMessage({ type: 'SKIP_WAITING' });
          });
        }

        registration.addEventListener('updatefound', function () {
          var nuevo = registration.installing;
          if (!nuevo) return;

          nuevo.addEventListener('statechange', function () {
            if (nuevo.state !== 'installed') return;
            if (!navigator.serviceWorker.controller) return; // primera instalación

            showUpdateToast(function () {
              nuevo.postMessage({ type: 'SKIP_WAITING' });
            });
          });
        });
      })
      .catch(function (error) {
        // Un fallo de registro (CSP, scope, navegador) nunca debe romper la web.
        console.warn('[SW] No se pudo registrar el service worker:', error && error.message);
      });
  });

  // Cuando el SW nuevo toma el control, recargamos una sola vez.
  var refreshing = false;
  navigator.serviceWorker.addEventListener('controllerchange', function () {
    if (refreshing) return;
    refreshing = true;
    window.location.reload();
  });
})();
