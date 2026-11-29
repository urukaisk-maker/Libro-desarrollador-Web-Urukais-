/**
 * Service Worker — Libro del Desarrollador Web (PWA)
 *
 * Fuente única de verdad: docs/sw.js
 * El hook hooks/copy_sw.py lo publica en la raíz del sitio (sw.js) y en
 * javascripts/service-worker.js durante el build.
 *
 * Estrategia:
 *   - HTML  → Network First (contenido siempre fresco, caché como respaldo).
 *   - Resto → Stale While Revalidate (respuesta inmediata + actualización).
 *   - Navegación offline → página de respaldo cacheada.
 */

// El nombre lleva la huella del contenido de los assets: la calcula el hook
// hooks/copy_sw.py durante el build y sustituye el marcador de abajo.
//
// Por qué no basta con subirlo a mano: el sitio usa `navigation.instant`
// (Material pide el HTML por fetch y sustituye el <body> sin recargar ni
// revalidar el CSS) y los assets se sirven con Stale While Revalidate. Con un
// nombre congelado, un visitante podía quedarse con el HTML nuevo y el CSS de
// hace meses; el formulario de contacto aparecía a medio maquetar aunque el
// CSS desplegado fuese correcto. Con la huella, cualquier cambio de CSS o JS
// invalida la caché por sí solo.
const CACHE_NAME = 'libro-urukais-__HUELLA_ASSETS__';

// Rutas absolutas desde la raíz del sitio.
const PRECACHE_ASSETS = [
  './',
  './manifest.json',
  './assets/icon-192.png',
  './assets/icon-512.png',
  './assets/css/share.css',
  './assets/css/custom.css',
  './assets/css/efectos.css',
  './assets/css/certificado.css',
  './assets/js/certificado.js',
  './assets/js/share.js',
  './assets/js/copiar-enlace.js',
  './assets/logo.svg',
  './assets/favicon.svg',
];

const OFFLINE_FALLBACK = './';

// ─── Install: precarga de assets estáticos ────────────────────────────────
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) =>
      // addAll falla entero si un recurso falla: añadimos uno a uno.
      Promise.all(
        PRECACHE_ASSETS.map((url) =>
          cache.add(url).catch((err) => console.warn('[SW] No cacheado:', url, err))
        )
      )
    )
  );
  self.skipWaiting();
});

// ─── Activate: limpieza de cachés antiguas ────────────────────────────────
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key)))
      )
      .then(() => self.clients.claim())
  );
});

// ─── Fetch ────────────────────────────────────────────────────────────────
self.addEventListener('fetch', (event) => {
  const { request } = event;

  // Solo GET y mismo origen.
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  // Navegación / HTML → Network First con respaldo en caché.
  if (request.mode === 'navigate' || (request.headers.get('accept') || '').includes('text/html')) {
    event.respondWith(
      fetch(request)
        .then((response) => {
          if (response.ok) {
            const clone = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, clone));
          }
          return response;
        })
        .catch(() =>
          caches.match(request).then((cached) => cached || caches.match(OFFLINE_FALLBACK))
        )
    );
    return;
  }

  // Assets → Stale While Revalidate.
  event.respondWith(
    caches.match(request).then((cached) => {
      const network = fetch(request)
        .then((response) => {
          if (response.ok) {
            const clone = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, clone));
          }
          return response;
        })
        .catch(() => cached);

      return cached || network;
    })
  );
});

// ─── Mensajes desde el cliente ────────────────────────────────────────────
self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
});
