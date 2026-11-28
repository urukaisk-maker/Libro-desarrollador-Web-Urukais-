/**
 * Service Worker — Libro del Desarrollador Web
 *
 * Estrategia por tipo de recurso:
 *   · Navegaciones (HTML)  -> Network First con timeout y caché de respaldo.
 *                             Si no hay red, se sirve la última copia buena.
 *   · Assets estáticos     -> Stale While Revalidate (rápido, se refresca solo).
 *   · Resto (API, etc.)    -> Red directa, sin cachear.
 *
 * Reglas de seguridad:
 *   · Solo se cachean respuestas del MISMO origen y con status 200 (response.ok).
 *     Cachear respuestas opacas o de terceros provoca fugas de contenido.
 *   · Solo se cachean métodos GET.
 *   · Las peticiones de rango (audio/vídeo) se dejan pasar: cachearlas rompe
 *     el streaming y el seek.
 *
 * IMPORTANTE: este fichero es la ÚNICA fuente de verdad. El hook
 * hooks/copy_sw.py lo copia a site/sw.js y site/javascripts/service-worker.js.
 * No edites las copias de site/.
 *
 * Versionado: sube CACHE_VERSION al cambiar assets para invalidar la caché.
 */

const CACHE_VERSION = 'v2.0.0';
const CACHE_NAME = `libro-urukais-${CACHE_VERSION}`;

// Solo el cascarón mínimo: el resto se cachea a medida que se visita.
const PRECACHE_URLS = [
  'manifest.json',
  'assets/favicon.svg',
  'assets/logo.svg',
];

// Páginas que queremos disponibles sin conexión desde la primera visita.
const OFFLINE_FALLBACK = 'index.html';

self.addEventListener('install', (event) => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(CACHE_NAME);
      // addAll falla entero si un recurso falla: los añadimos uno a uno.
      await Promise.all(
        PRECACHE_URLS.map(async (url) => {
          try {
            const response = await fetch(url, { cache: 'reload' });
            if (response.ok) await cache.put(url, response);
          } catch {
            /* Recurso no disponible: se cacheará al visitarlo. */
          }
        })
      );
      await self.skipWaiting();
    })()
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      const keys = await caches.keys();
      await Promise.all(
        keys
          .filter((key) => key.startsWith('libro-urukais-') && key !== CACHE_NAME)
          .map((key) => caches.delete(key))
      );
      await self.clients.claim();
    })()
  );
});

self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
});

/** ¿Merece la pena guardar esta respuesta en caché? */
function isCacheable(request, response) {
  if (!response || !response.ok) return false;
  if (response.type !== 'basic') return false; // mismo origen únicamente
  if (request.method !== 'GET') return false;
  if (request.headers.has('range')) return false;
  return true;
}

/** Network First con límite de tiempo: ideal para HTML siempre fresco. */
async function networkFirst(request) {
  const cache = await caches.open(CACHE_NAME);
  try {
    const fresh = await Promise.race([
      fetch(request),
      new Promise((_, reject) => setTimeout(() => reject(new Error('timeout')), 5000)),
    ]);
    if (isCacheable(request, fresh)) cache.put(request, fresh.clone());
    return fresh;
  } catch {
    const cached = await cache.match(request, { ignoreSearch: false });
    if (cached) return cached;
    // Último recurso: portada cacheada o una respuesta mínima.
    const fallback = await cache.match(OFFLINE_FALLBACK) || await cache.match('./');
    if (fallback) return fallback;
    return new Response(
      '<!doctype html><meta charset="utf-8"><title>Sin conexión</title>' +
        '<style>body{font-family:system-ui;padding:2rem;line-height:1.6}</style>' +
        '<h1>Sin conexión</h1><p>No hay red y esta página aún no está guardada. ' +
        'Vuelve a intentarlo cuando recuperes la conexión.</p>',
      { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8' } }
    );
  }
}

/** Stale While Revalidate: responde al instante y actualiza en segundo plano. */
async function staleWhileRevalidate(request) {
  const cache = await caches.open(CACHE_NAME);
  const cached = await cache.match(request);

  const network = fetch(request)
    .then((response) => {
      if (isCacheable(request, response)) cache.put(request, response.clone());
      return response;
    })
    .catch(() => null);

  return cached || network || Response.error();
}

self.addEventListener('fetch', (event) => {
  const { request } = event;

  if (request.method !== 'GET') return;

  const url = new URL(request.url);

  // Nunca interceptamos terceros: su caché y sus políticas son suyas.
  if (url.origin !== self.location.origin) return;

  // Audio/vídeo con Range: directo a la red (el streaming no se cachea).
  if (request.headers.has('range') || request.destination === 'audio' || request.destination === 'video') {
    return;
  }

  // Navegaciones: Network First.
  if (request.mode === 'navigate' || (request.headers.get('accept') || '').includes('text/html')) {
    event.respondWith(networkFirst(request));
    return;
  }

  // Assets estáticos: Stale While Revalidate.
  event.respondWith(staleWhileRevalidate(request));
});
