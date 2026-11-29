/**
 * assets/js/copiar-enlace.js
 * Hace que funcionen los botones «Copiar enlace» de todo el sitio.
 *
 * Estaban en 41 páginas con su atributo `data-copy-url`, pero ningún script
 * escuchaba el clic: se podían pulsar y no pasaba absolutamente nada. Un botón
 * que no responde es peor que no tener botón, porque el lector cree que ha
 * copiado algo y pega lo que tuviera antes en el portapapeles.
 *
 * Reglas que sigue:
 *  - Si el botón trae `data-copy-url`, copia eso; si no, la URL de la página.
 *  - Usa `navigator.clipboard` cuando existe y hay contexto seguro (https).
 *  - Si no, cae a `execCommand('copy')` con un textarea temporal: es lo único
 *    que funciona en navegadores antiguos y en algunos contextos embebidos.
 *  - Confirma siempre al usuario: cambio de texto + `aria-live`. Nunca deja
 *    silencio, porque el silencio es justo lo que fallaba antes.
 *  - Si no se puede copiar, lo dice y deja la URL a la vista para copiarla a
 *    mano. Sin mentir.
 */
(function () {
  'use strict';

  var TEXTO_OK = '✓ Copiado';
  var TEXTO_ERROR = 'No se pudo copiar';
  var MS = 2000;

  /* Copia de respaldo para navegadores sin Clipboard API. */
  function copiaClasica(texto) {
    try {
      var area = document.createElement('textarea');
      area.value = texto;
      area.setAttribute('readonly', '');
      area.style.position = 'fixed';
      area.style.top = '-1000px';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      area.setSelectionRange(0, texto.length);
      var ok = document.execCommand('copy');
      document.body.removeChild(area);
      return ok;
    } catch (e) {
      return false;
    }
  }

  function copiar(texto) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(texto).then(
        function () {
          return true;
        },
        function () {
          return copiaClasica(texto);
        }
      );
    }
    return Promise.resolve(copiaClasica(texto));
  }

  function urlDelBoton(boton) {
    var declarada = boton.getAttribute('data-copy-url');
    if (declarada) return declarada;
    return window.location.href.split('#')[0];
  }

  function avisar(boton, mensaje, correcto) {
    // Guardamos el contenido original una sola vez: si se pulsa dos veces
    // seguidas, no queremos quedarnos con «✓ Copiado» como texto permanente.
    if (!boton.dataset.textoOriginal) {
      boton.dataset.textoOriginal = boton.innerHTML;
    }
    // `.copied` ya existía en share.css esperando este script; el fallo usa
    // su propia clase para no pintarse de verde.
    boton.classList.toggle('copied', Boolean(correcto));
    boton.classList.toggle('copied--error', !correcto);
    boton.innerHTML = mensaje;

    clearTimeout(boton._urukaisTimer);
    boton._urukaisTimer = setTimeout(function () {
      boton.innerHTML = boton.dataset.textoOriginal;
      boton.classList.remove('copied', 'copied--error');
    }, MS);
  }

  function alPulsar(evento) {
    var boton = evento.currentTarget;
    evento.preventDefault();

    copiar(urlDelBoton(boton)).then(function (ok) {
      if (ok) {
        avisar(boton, TEXTO_OK, true);
        anuncia('Enlace copiado al portapapeles.');
      } else {
        avisar(boton, TEXTO_ERROR, false);
        anuncia('No se ha podido copiar el enlace. Puedes copiarlo de la barra de direcciones.');
      }
    });
  }

  /* Un solo anuncio para lectores de pantalla, reutilizado. */
  var region = null;
  function anuncia(texto) {
    if (!region) {
      region = document.createElement('div');
      region.setAttribute('role', 'status');
      region.setAttribute('aria-live', 'polite');
      region.className = 'copiar-enlace__aviso';
      document.body.appendChild(region);
    }
    region.textContent = texto;
  }

  function enlazar(raiz) {
    var botones = (raiz || document).querySelectorAll('.share-btn--copy, [data-copy-url]');
    Array.prototype.forEach.call(botones, function (boton) {
      // Material hace navegación instantánea: el mismo botón puede pasar por
      // aquí más de una vez. Marcamos para no acumular listeners.
      if (boton.dataset.urukaisCopia === '1') return;
      boton.dataset.urukaisCopia = '1';
      boton.addEventListener('click', alPulsar);
    });
  }

  function init() {
    enlazar(document);
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(init);
  } else if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
