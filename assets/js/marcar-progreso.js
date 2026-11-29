/**
 * marcar-progreso.js — el botón que marca capítulos, ejercicios y retos.
 *
 * Sustituye a los dos botones que había (uno de custom.js, otro de logros.js)
 * y que escribían en claves distintas. Ahora hay un botón, una clave y una
 * acción explícita: nada se marca solo por visitar la página.
 *
 * Se apoya en window.Progreso (assets/js/progreso.js), que debe cargarse antes.
 */
(function () {
  'use strict';

  var TEXTOS = {
    capitulo: {
      titulo: function (n) { return 'Progreso del capítulo ' + String(n).padStart(2, '0'); },
      pendiente: 'Márcalo como completado al terminar de leerlo y practicar.',
      marcar: 'Marcar capítulo como completado',
      hecho: '✅ Capítulo completado'
    },
    ejercicio: {
      titulo: function (n) { return 'Progreso del ejercicio ' + String(n).padStart(2, '0'); },
      pendiente: 'Márcalo cuando lo hayas resuelto por tu cuenta.',
      marcar: 'Marcar ejercicio como resuelto',
      hecho: '✅ Ejercicio resuelto'
    },
    reto: {
      titulo: function (n) { return 'Progreso del reto ' + n; },
      pendiente: 'Márcalo cuando hayas entregado tu solución.',
      marcar: 'Marcar reto como superado',
      hecho: '✅ Reto superado'
    }
  };

  function tipoYNumero() {
    if (!window.Progreso) return null;
    var path = window.location.pathname || '';

    var nCap = window.Progreso.numeroDeCapitulo(path);
    if (nCap) return { tipo: 'capitulo', numero: nCap };

    var nEj = window.Progreso.numeroDeEjercicio(path);
    if (nEj) return { tipo: 'ejercicio', numero: nEj };

    var nReto = window.Progreso.numeroDeReto(path);
    if (nReto) return { tipo: 'reto', numero: nReto };

    return null;
  }

  function pintar(box, btn, estado, textos, numero) {
    var texto = box.querySelector('.uru-marcar__texto span');
    if (estado) {
      btn.textContent = textos.hecho;
      btn.classList.remove('md-button--primary');
      btn.setAttribute('aria-pressed', 'true');
      if (texto) texto.textContent = 'Lo has marcado como completado. Puedes desmarcarlo si quieres.';
    } else {
      btn.textContent = textos.marcar;
      btn.classList.add('md-button--primary');
      btn.setAttribute('aria-pressed', 'false');
      if (texto) texto.textContent = textos.pendiente;
    }
    btn.dataset.numero = String(numero);
  }

  function insertar() {
    var objetivo = tipoYNumero();
    if (!objetivo) return false;

    var article = document.querySelector('article.md-content__inner') ||
                  document.querySelector('.md-content__inner');
    if (!article) return false;
    if (document.getElementById('uru-marcar')) return true;

    var textos = TEXTOS[objetivo.tipo];
    // Se CONSULTA el estado; alternar() solo al pulsar.
    var yaHecho =
      objetivo.tipo === 'capitulo'
        ? window.Progreso.estaCapitulo(objetivo.numero)
        : window.Progreso[objetivo.tipo + 's']().indexOf(objetivo.numero) !== -1;

    var box = document.createElement('div');
    box.id = 'uru-marcar';
    box.className = 'uru-marcar';
    box.innerHTML =
      '<div class="uru-marcar__texto">' +
        '<strong>' + textos.titulo(objetivo.numero) + '</strong>' +
        '<span>' + (yaHecho ? 'Lo has marcado como completado. Puedes desmarcarlo si quieres.' : textos.pendiente) + '</span>' +
      '</div>' +
      '<button type="button" id="uru-btn-marcar" class="md-button' +
        (yaHecho ? '' : ' md-button--primary') + '" aria-pressed="' + (yaHecho ? 'true' : 'false') + '">' +
        (yaHecho ? textos.hecho : textos.marcar) +
      '</button>';

    // Antes del bloque de compartir si existe, para no competir con él.
    var compartir = article.querySelector('.share-buttons');
    if (compartir && compartir.parentNode) {
      compartir.parentNode.insertBefore(box, compartir);
    } else {
      article.appendChild(box);
    }

    var btn = document.getElementById('uru-btn-marcar');
    if (btn) {
      btn.addEventListener('click', function () {
        var ahora = window.Progreso.alternar(objetivo.tipo, objetivo.numero);
        pintar(box, btn, ahora, textos, objetivo.numero);
      });
      btn.dataset.numero = String(objetivo.numero);
    }
    return true;
  }

  function bootstrap() {
    if (insertar()) return;
    var intentos = 0;
    var timer = setInterval(function () {
      if (insertar() || ++intentos > 25) clearInterval(timer);
    }, 200);
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(bootstrap);
  } else {
    document.addEventListener('DOMContentLoaded', bootstrap);
  }
})();
