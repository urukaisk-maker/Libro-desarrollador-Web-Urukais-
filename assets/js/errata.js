/**
 * errata.js — enlace «Reportar una errata» por página.
 *
 * Añade un botón que abre un issue con el título y el cuerpo ya rellenados:
 * la página exacta, la clave del capítulo y el navegador. La idea es que
 * quien ve un fallo no tenga que describir *dónde* está: el enlace lo sabe.
 *
 * Sin terceros, sin backend: es un enlace a GitHub. Quien no tenga cuenta
 * sigue teniendo el formulario de contacto.
 *
 * Se apoya en el mismo patrón SPA que el resto del sitio (document$ de
 * Material): el botón se recrea en cada navegación.
 */
(function () {
  'use strict';

  var REPO_ISSUES = 'https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new';

  // Se construye con ?title=&body= y NO con ?template=: con
  // blank_issues_enabled: false, un enlace con solo ?template= se queda en el
  // selector de plantillas sin rellenar nada. Con title+body se abre el
  // formulario en blanco ya relleno, y los datos que más cuestan (dónde está)
  // vienen puestos.
  function construirUrl(pagina, titulo, clave) {
    var esEn = (document.documentElement.lang || 'es').toLowerCase().indexOf('en') === 0;

    var cuerpo = esEn
      ? [
          '### Where',
          '',
          '- **Page:** ' + pagina,
          '- **Section / chapter:** ' + titulo,
          '- **Anchor:** ' + (clave || '(none)'),
          '',
          '### What is wrong',
          '',
          '<!-- One sentence is enough: "It says X, but it should be Y". -->',
          '',
          '### What it should say',
          '',
          '<!-- If you are not sure, leave it blank: we will check it. -->',
          '',
          '### Checks',
          '',
          '- [ ] I tried the example code and it does not work',
          '- [ ] I checked against a source (MDN, spec, official docs)',
          '- [ ] It is a typo',
          '',
          '---',
          '',
          '_Sent from the book page._',
          'Browser: ' + navigator.userAgent,
        ].join('\n')
      : [
          '### Dónde está',
          '',
          '- **Página:** ' + pagina,
          '- **Sección / capítulo:** ' + titulo,
          '- **Ancla:** ' + (clave || '(ninguna)'),
          '',
          '### Qué está mal',
          '',
          '<!-- Una frase basta: «Dice que X, pero debería decir Y». -->',
          '',
          '### Qué debería decir',
          '',
          '<!-- Si no lo sabes, déjalo en blanco: lo comprobamos nosotros. -->',
          '',
          '### Comprobación',
          '',
          '- [ ] He probado el código del ejemplo y no funciona',
          '- [ ] Lo he comprobado con una fuente (MDN, especificación, documentación oficial)',
          '- [ ] Es una errata de texto',
          '',
          '---',
          '',
          '_Enviado desde la página del libro._',
          'Navegador: ' + navigator.userAgent,
        ].join('\n');

    var prefijoTitulo = esEn ? '[ERRATA] ' : '[ERRATA] ';
    var tituloFinal = prefijoTitulo + titulo;

    return (
      REPO_ISSUES +
      '?title=' + encodeURIComponent(tituloFinal) +
      '&body=' + encodeURIComponent(cuerpo) +
      '&labels=' + encodeURIComponent('errata')
    );
  }

  function claveDePagina() {
    // Clave estable por página: el pathname sin barras sobrantes.
    // Es lo mismo que usa giscus para mapear las discusiones.
    return location.pathname.replace(/^\/|\/$/g, '') || 'inicio';
  }

  function insertar() {
    var article = document.querySelector('.md-content__inner');
    if (!article) return false;

    // Una sola vez por página y navegación.
    var anterior = document.getElementById('errata-reportar');
    if (anterior) anterior.parentNode.removeChild(anterior);
    if (article.querySelector('#errata-reportar')) return true;

    var esEn = (document.documentElement.lang || 'es').toLowerCase().indexOf('en') === 0;
    var titulo = (document.title || '').split(' - ')[0].trim();

    var caja = document.createElement('p');
    caja.id = 'errata-reportar';
    caja.className = 'errata-reportar';

    var enlace = document.createElement('a');
    enlace.className = 'errata-reportar__link';
    enlace.href = construirUrl(location.href, titulo, claveDePagina());
    enlace.target = '_blank';
    enlace.rel = 'noopener noreferrer';
    enlace.textContent = esEn
      ? '✏️ Found a mistake on this page? Report it'
      : '✏️ ¿Has visto un error en esta página? Repórtalo';

    caja.appendChild(enlace);

    // Va justo antes del bloque de compartir que inyecta share.js, para que
    // «reportar» (acción correctiva) quede por encima de «compartir».
    var compartir = article.querySelector('.share-buttons');
    if (compartir && compartir.parentNode) {
      compartir.parentNode.insertBefore(caja, compartir);
    } else {
      article.appendChild(caja);
    }
    return true;
  }

  function bootstrap() {
    if (insertar()) return;
    // share.js puede llegar después: reintentamos brevemente para colocar el
    // enlace encima del bloque de compartir.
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
