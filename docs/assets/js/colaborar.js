/**
 * colaborar.js — los formularios de colaboración, sin servidores de terceros.
 *
 * Lo que había
 * ------------
 * Los formularios de `proyectos-lectores`, `hall-of-fame` y `retos-comunidad`
 * llevaban `action="https://formspree.io/f/TU_FORM_ID"`, un marcador de
 * posición que nunca se sustituyó. Al pulsar «Enviar» el navegador salía del
 * sitio y aterrizaba en un 404 de Formspree: quien se molestaba en rellenarlo
 * perdía lo escrito.
 *
 * Y además prometían lo contrario que la propia política de privacidad del
 * libro, que dice que no hay servidores de terceros ni formularios que guarden
 * nada. Formspree es exactamente eso: un tercero que guarda el envío.
 *
 * Lo que hace
 * -----------
 * Lo mismo que el formulario de contacto, que sí funcionaba:
 *   - «Enviar por correo» abre el gestor de correo del lector con todo escrito.
 *   - «Publicar como issue» abre GitHub con el issue prerrellenado.
 * Ninguno de los dos pasa por un servidor mío. Si el lector no tiene correo
 * configurado, el issue es la salida; si no tiene GitHub, el correo.
 *
 * Los campos obligatorios se respetan: si falta uno, se enfoca el primero y no
 * se abre nada. Sin JavaScript, el formulario no se envía a ninguna parte (que
 * es lo honesto) y queda el enlace directo del texto de al lado.
 */
(function () {
  'use strict';

  var CORREO = 'urukaisk@gmail.com';
  var ISSUE_URL = 'https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new';

  /** Nombre del destinatario y asunto, por formulario. */
  var FORMULARIOS = {
    'proyecto-form': {
      clave: 'proyecto',
      asunto: '[Libro Web] Proyecto de lector',
      etiqueta: 'proyecto',
      titulo: 'Proyecto',
    },
    'hall-form': {
      clave: 'perfil',
      asunto: '[Libro Web] Perfil para el Hall of Fame',
      etiqueta: 'hall-of-fame',
      titulo: 'Perfil',
    },
    'reto-form': {
      clave: 'reto',
      asunto: '[Libro Web] Propuesta de reto',
      etiqueta: 'reto',
      titulo: 'Reto',
    },
  };

  function etiquetaDe(campo) {
    var id = campo.id;
    var etiqueta = id ? document.querySelector('label[for="' + id + '"]') : null;
    if (etiqueta) {
      return etiqueta.textContent.replace(/\*/g, '').replace(/\s+/g, ' ').trim();
    }
    return campo.name || id || 'Campo';
  }

  function valor(campo) {
    if (campo.type === 'checkbox') return campo.checked ? 'sí' : 'no';
    return (campo.value || '').trim();
  }

  /** Recoge los campos en orden, saltándose los que no dicen nada. */
  function recoge(form) {
    var pares = [];
    var faltan = [];

    form.querySelectorAll('input, textarea, select').forEach(function (campo) {
      if (!campo.name || campo.type === 'submit' || campo.type === 'button') return;
      var v = valor(campo);
      var obligatorio = campo.hasAttribute('required');
      var etiqueta = etiquetaDe(campo);
      if (obligatorio && !v) faltan.push(campo);
      if (v) pares.push({ etiqueta: etiqueta, valor: v });
    });

    return { pares: pares, faltan: faltan };
  }

  function aTexto(pares, salto) {
    return pares.map(function (p) {
      return p.etiqueta + ': ' + p.valor;
    }).join(salto);
  }

  function aIssue(pares, datos, url) {
    var cuerpo =
      aTexto(pares, '\n') +
      '\n\n---\n\n' +
      'Enviado desde: ' + url + '\n' +
      '_(Formulario de colaboración del Libro del Desarrollador Web)_';

    return (
      ISSUE_URL +
      '?title=' + encodeURIComponent(datos.asunto) +
      '&body=' + encodeURIComponent(cuerpo) +
      '&labels=' + encodeURIComponent(datos.etiqueta)
    );
  }

  function conectar(form, datos) {
    form.removeAttribute('action');
    form.removeAttribute('method');
    form.setAttribute('data-colaborar', datos.clave);

    var salida = form.querySelector('.colaborar-acciones');
    if (!salida) {
      salida = document.createElement('div');
      salida.className = 'colaborar-acciones';
      form.appendChild(salida);
    }

    // Se sustituye el botón «Enviar» (que ya no puede enviar nada) por los dos
    // caminos reales. Se conserva el texto que tenía para no cambiar el diseño.
    var original = form.querySelector('button[type="submit"]');
    var textoBoton = original ? original.textContent.trim() : 'Enviar';
    if (original) original.remove();

    var porCorreo = document.createElement('button');
    porCorreo.type = 'button';
    porCorreo.className = 'md-button md-button--primary';
    porCorreo.textContent = '✉️ ' + textoBoton.replace(/^\S+\s*/, '') + ' por correo';

    var porIssue = document.createElement('button');
    porIssue.type = 'button';
    porIssue.className = 'md-button';
    porIssue.textContent = '🐛 Publicar como issue';

    var aviso = document.createElement('p');
    aviso.className = 'colaborar-aviso';
    aviso.setAttribute('role', 'status');
    aviso.setAttribute('aria-live', 'polite');

    function limpiaErrores() {
      form.querySelectorAll('[aria-invalid="true"]').forEach(function (c) {
        c.removeAttribute('aria-invalid');
      });
    }

    function valida() {
      limpiaErrores();
      var r = recoge(form);
      if (r.faltan.length) {
        r.faltan.forEach(function (c) {
          c.setAttribute('aria-invalid', 'true');
        });
        r.faltan[0].focus();
        aviso.className = 'colaborar-aviso is-error';
        aviso.textContent =
          'Faltan ' + r.faltan.length + ' campo(s): ' + r.faltan.map(etiquetaDe).join(', ') + '.';
        return null;
      }
      return r.pares;
    }

    porCorreo.addEventListener('click', function () {
      var pares = valida();
      if (!pares) return;

      var cuerpo =
        aTexto(pares, '\n') +
        '\n\n---\nEnviado desde ' + window.location.href;

      // Enlace temporal en vez de `location.href`: algunos navegadores ignoran
      // la asignación de un mailto: y con el <a> se comporta igual en todos.
      var enlace = document.createElement('a');
      enlace.href =
        'mailto:' + CORREO +
        '?subject=' + encodeURIComponent(datos.asunto) +
        '&body=' + encodeURIComponent(cuerpo);
      enlace.style.display = 'none';
      document.body.appendChild(enlace);
      enlace.click();
      document.body.removeChild(enlace);

      aviso.className = 'colaborar-aviso is-ok';
      aviso.innerHTML =
        'Se ha abierto tu gestor de correo. ¿No ha pasado nada? ' +
        '<a href="mailto:' + CORREO + '">Escríbeme directamente</a> o pulsa ' +
        '<strong>Publicar como issue</strong>.';
    });

    porIssue.addEventListener('click', function () {
      var pares = valida();
      if (!pares) return;

      window.open(aIssue(pares, datos, window.location.href), '_blank', 'noopener,noreferrer');
      aviso.className = 'colaborar-aviso is-ok';
      aviso.textContent =
        'Se ha abierto GitHub con el contenido preparado. Necesitas cuenta de GitHub para publicarlo.';
    });

    salida.appendChild(porCorreo);
    salida.appendChild(porIssue);
    form.appendChild(aviso);
  }

  function init() {
    Object.keys(FORMULARIOS).forEach(function (clase) {
      document.querySelectorAll('form.' + clase).forEach(function (form) {
        if (form.hasAttribute('data-colaborar')) return; // no duplicar al navegar
        conectar(form, FORMULARIOS[clase]);
      });
    });
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(init);
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
