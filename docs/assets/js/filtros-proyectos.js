// Filtros de la galería de proyectos — Libro del Desarrollador Web
//
// Por qué existe
// --------------
// `proyectos-lectores.md` tenía siete botones de «Filtrar por nivel» y ningún
// script ni CSS que los atendiera: se pulsaban y no pasaba absolutamente nada.
// Estaban así desde que se escribió la página.
//
// Cómo funciona
// -------------
// El nivel de cada tarjeta se lee del texto de `.proyecto-card__nivel`
// («🟢 Principiante»), que es lo que hay escrito en el HTML. No hay copia del
// dato ni hay que tocar las 6 tarjetas: si mañana se añade una, funciona sola.
//
// Accesibilidad: el botón activo se marca con `.is-active` y `aria-pressed`.
// Moverse con el teclado por los filtros es tabular + Intro, sin trucos.
(function () {
  'use strict';

  // Singular y plural, sin acentos ni mayúsculas: «🚀 Vanguardia» → vanguardia.
  function nivelDe(texto) {
    return String(texto)
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .toLowerCase()
      .replace(/[^a-z]/g, '');
  }

  function initFiltros() {
    const filtros = document.querySelectorAll('.proyecto-filtro[data-nivel]');
    if (!filtros.length) return;

    const tarjetas = Array.from(document.querySelectorAll('.proyecto-card')).map(function (card) {
      const etiqueta = card.querySelector('.proyecto-card__nivel');
      return { card: card, nivel: etiqueta ? nivelDe(etiqueta.textContent) : '' };
    });

    // Si la página no trae tarjetas, no se toca nada (p. ej. en print_page).
    if (!tarjetas.length) return;

    filtros.forEach(function (boton) {
      const elegido = boton.getAttribute('data-nivel');
      boton.setAttribute('type', 'button');
      boton.setAttribute('aria-pressed', boton.classList.contains('is-active') ? 'true' : 'false');

      boton.addEventListener('click', function () {
        filtros.forEach(function (b) {
          b.classList.remove('is-active');
          b.setAttribute('aria-pressed', 'false');
        });
        boton.classList.add('is-active');
        boton.setAttribute('aria-pressed', 'true');

        let visibles = 0;
        tarjetas.forEach(function (t) {
          const coincide = elegido === 'todos' || t.nivel === elegido;
          t.card.hidden = !coincide;
          if (coincide) visibles += 1;
        });

        // Contarlo en voz alta: un filtro que esconde cosas sin decir cuántas
        // queda parece una página rota.
        const aviso = document.getElementById('proyectos-filtro-aviso');
        if (aviso) {
          const texto = boton.textContent.replace(/[^\p{L}\s]/gu, '').trim();
          aviso.textContent =
            visibles === 1
              ? '1 proyecto de nivel ' + texto + '.'
              : visibles + ' proyectos de nivel ' + texto + '.';
        }
      });
    });
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(initFiltros);
  }
  // Igual que en quiz.js: `document$` ya emitió si el script llega tarde, así
  // que hace falta una pasada inmediata o la primera página se queda sin
  // filtros. Esto ya nos mordió una vez.
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initFiltros);
  } else {
    initFiltros();
  }
})();
