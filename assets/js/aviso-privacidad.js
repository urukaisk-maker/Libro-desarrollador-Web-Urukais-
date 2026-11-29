/**
 * aviso-privacidad.js — muestra y descarta el aviso de privacidad.
 *
 * El banner existía pero nunca se veía: su clase base es display:none y
 * ningún script lo gestionaba, así que el botón «Aceptar» no hacía nada.
 *
 * OJO: el sitio SÍ carga Google Analytics (mkdocs.yml -> extra.analytics), y
 * GA4 instala cookies (_ga). Por tanto esto NO es un banner de consentimiento
 * válido: se muestra en todas las páginas y solo informa. Convertirlo en
 * consentimiento real exige cargar GA únicamente tras aceptar, y decidir qué
 * pasa con quien rechaza (hoy no hay opción de rechazar).
 */
(function () {
  'use strict';

  var CLAVE = 'uru-aviso-privacidad';
  var banner = document.getElementById('cookieBanner');
  if (!banner) return;

  var boton = document.getElementById('acceptCookies');

  function puedeGuardar() {
    try {
      window.localStorage.setItem(CLAVE + '-prueba', '1');
      window.localStorage.removeItem(CLAVE + '-prueba');
      return true;
    } catch (e) {
      return false; // modo privado o almacenamiento bloqueado
    }
  }

  function yaLeido() {
    try {
      return window.localStorage.getItem(CLAVE) === '1';
    } catch (e) {
      return false;
    }
  }

  var guardable = puedeGuardar();

  // Sin almacenamiento no se puede recordar: mejor no mostrarlo en bucle.
  if (guardable && yaLeido()) return;

  banner.classList.add('cookie-banner--visible');

  if (boton) {
    boton.addEventListener('click', function () {
      banner.classList.remove('cookie-banner--visible');
      if (guardable) {
        try {
          window.localStorage.setItem(CLAVE, '1');
        } catch (e) {
          /* sin persistencia: se volverá a mostrar, sin más */
        }
      }
    });
  }
})();
