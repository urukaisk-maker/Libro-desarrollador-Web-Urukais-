/**
 * analitica-consentida.js — Google Analytics solo si el lector dice que sí.
 *
 * El problema
 * -----------
 * `mkdocs.yml` declaraba `analytics.provider: google`, así que Material incrustaba
 * el snippet de gtag.js en las 126 páginas. Resultado: al abrir cualquier página
 * se instalaban las cookies `_ga`/`_ga_*` antes de que nadie hubiera decidido
 * nada, y el aviso de abajo solo informaba («Entendido»). Un aviso que no puede
 * decir «no» no es consentimiento.
 *
 * Cómo queda
 * ----------
 *   - Material ya no inyecta nada (`provider: custom` + plantilla vacía).
 *   - El identificador viaja en `<meta name="ga4-id">`, sacado de mkdocs.yml.
 *   - Este script carga gtag.js **solo** tras pulsar «Aceptar».
 *   - «Rechazar» es un botón igual de visible y deja el sitio sin analítica.
 *   - La elección se guarda; se puede cambiar desde el pie («Cookies»).
 *
 * Lo que NO hace
 * --------------
 * No borra cookies: no puede, y quien aceptó no tiene por qué perder lo elegido.
 * Al rechazar no se carga nada, así que tampoco se crea nada.
 */
(function () {
  'use strict';

  var CLAVE = 'uru-analitica';
  var META = document.querySelector('meta[name="ga4-id"]');
  var ID = META ? META.getAttribute('content') : '';
  var cargado = false;

  function leer() {
    try {
      var v = window.localStorage.getItem(CLAVE);
      return v === 'si' || v === 'no' ? v : null;
    } catch (e) {
      return null; // modo privado: se pregunta cada vez, sin romperse
    }
  }

  function guardar(valor) {
    try {
      window.localStorage.setItem(CLAVE, valor);
    } catch (e) {
      /* sin persistencia: la elección vale para esta página, y ya */
    }
  }

  /** Carga gtag.js una sola vez. Idempotente: dos «Aceptar» no duplican nada. */
  function cargar() {
    if (cargado || !ID) return;
    cargado = true;

    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(ID);
    document.head.appendChild(s);

    window.dataLayer = window.dataLayer || [];
    function gtag() {
      window.dataLayer.push(arguments);
    }
    gtag('js', new Date());
    // Sin publicidad ni perfilado: solo medir visitas.
    gtag('config', ID, { anonymize_ip: true });
  }

  /* ── El aviso ─────────────────────────────────────────────────────────── */

  function pintaBanner(banner, aceptar, rechazar) {
    banner.classList.add('cookie-banner--visible');
    banner.removeAttribute('aria-hidden');

    function cierra() {
      banner.classList.remove('cookie-banner--visible');
      banner.setAttribute('aria-hidden', 'true');
    }

    aceptar.addEventListener('click', function () {
      guardar('si');
      cargar();
      cierra();
    });

    rechazar.addEventListener('click', function () {
      guardar('no');
      cierra();
    });
  }

  /**
   * Botón «Cookies» del pie para cambiar de idea.
   * El botón ya está en el HTML (overrides/partials/footer.html) con `hidden`;
   * aquí solo se le quita el `hidden` y se le pone el listener. Sin JavaScript
   * no se ve, que es lo correcto: sin JS no hay nada que consentir.
   */
  function pintaEnlaceCambio(banner, aceptar, rechazar) {
    var enlace = document.querySelector('.uru-cookies');
    if (!enlace || enlace.hasAttribute('data-conectado')) return;

    enlace.removeAttribute('hidden');
    enlace.setAttribute('data-conectado', 'true');
    enlace.addEventListener('click', function () {
      pintaBanner(banner, aceptar, rechazar);
    });
  }

  function init() {
    var banner = document.getElementById('cookieBanner');
    if (!banner) return;

    var aceptar = document.getElementById('acceptCookies');
    var rechazar = document.getElementById('rejectCookies');
    if (!aceptar || !rechazar) return;

    // Un solo listener aunque el script se reevalúe en cada navegación.
    if (!banner.hasAttribute('data-consentimiento')) {
      banner.setAttribute('data-consentimiento', 'true');
      pintaBanner(banner, aceptar, rechazar);
      pintaEnlaceCambio(banner, aceptar, rechazar);

      // Reevalúa la visibilidad: si ya eligió, no se le vuelve a preguntar.
      var eleccion = leer();
      if (eleccion === 'si') {
        banner.classList.remove('cookie-banner--visible');
        banner.setAttribute('aria-hidden', 'true');
        cargar();
      } else if (eleccion === 'no') {
        banner.classList.remove('cookie-banner--visible');
        banner.setAttribute('aria-hidden', 'true');
      }
    }
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(init);
  }
  // Pasada inmediata: con navigation.instant el script puede llegar tarde y
  // `document$` no vuelve a emitir (esto ya nos mordió con el quiz).
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
