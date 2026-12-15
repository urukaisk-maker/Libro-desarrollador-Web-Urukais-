// custom.js — Scripts de página personalizados
// Compatible con Material para MkDocs navigation.instant
// (command palette eliminada: vive solo en command-palette.js)
//
// NOTA: la gamificación (marcar capítulo, dashboard, toast de insignia) salió
// de aquí a assets/js/progreso.js y assets/js/marcar-progreso.js, porque este
// fichero escribía en 'completed_chapters' mientras logros.js y certificado.js
// leían 'urukais_cap_completados': dos sistemas que nunca se hablaban.
// También se quitó initTaskList(): buscaba #form-tarea, que solo existe dentro
// de un bloque de código de proyectos-guiados.md, así que no hacía nada en
// ninguna página y se ejecutaba en las 128.
// Y se quitaron initQuiz() (leía data-answer, que el sitio ya no pone en el
// HTML: la respuesta vive en data-correct y la gestiona quiz.js) y
// initAiExplain() (deshactivado el 29/11/2026 por un proxy muerto; el código
// muerto solo invita a reactivarlo sin leer la historia).

(function () {
  'use strict';

  // ─────────────────────────────────────────────────────────
  // 3. ANIMACIONES DE SCROLL (FADE-IN)
  // ─────────────────────────────────────────────────────────
  var fadeObserver = null;
  function initFadeIn() {
    var els = document.querySelectorAll(
      '.md-typeset h2:not(.fade-in-section), ' +
      '.md-typeset h3:not(.fade-in-section), ' +
      '.grid.cards > ul > li:not(.fade-in-section), ' +
      '.quiz-container:not(.fade-in-section), ' +
      '.live-sandbox-wrapper:not(.fade-in-section)'
    );
    if (!els.length) return;

    if (!fadeObserver) {
      fadeObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            fadeObserver.unobserve(entry.target);
          }
        });
      }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });
    }

    els.forEach(function (el) {
      el.classList.add('fade-in-section');
      fadeObserver.observe(el);
    });
  }

  // ─────────────────────────────────────────────────────────
  // 4. CALENDARIO (solo si existe el contenedor de la agenda y FullCalendar)
  // ─────────────────────────────────────────────────────────
  // Ojo con el id: docs/agenda.md pinta #agenda-calendario. Este init buscaba
  // #calendar, que no existe en ninguna página, así que el calendario salía
  // vacío sin que ningún test se quejara. Se comprueba el real y, por si se
  // recupera el nombre antiguo, también el antiguo.
  function initCalendar() {
    var calendarEl =
      document.getElementById('agenda-calendario') || document.getElementById('calendar');
    if (!calendarEl || calendarEl.dataset.init === 'true') return;
    if (typeof FullCalendar === 'undefined') return;
    calendarEl.dataset.init = 'true';

    // La agenda y el calendario comparten el mismo filtro: solo fechas válidas
    // confirmadas. Los eventos personales del lector se conservan por separado.
    var eventosOficiales = window.URUKAIS_AGENDA ? window.URUKAIS_AGENDA.confirmados() : [];

    var eventosUsuario = [];
    try {
      var guardados = JSON.parse(localStorage.getItem('mis_eventos_urukais') || '[]');
      if (Array.isArray(guardados)) eventosUsuario = guardados;
    } catch (_) {
      // Un almacenamiento corrupto no debe impedir mostrar el calendario.
    }
    calendarEl.textContent = '';

    var calendar = new FullCalendar.Calendar(calendarEl, {
      initialView: 'dayGridMonth',
      locale: 'es',
      selectable: true,
      headerToolbar: {
        left: 'prev,next today',
        center: 'title',
        right: 'dayGridMonth,listWeek'
      },
      buttonText: { today: 'Hoy', month: 'Mes', week: 'Semana', list: 'Lista' },
      events: eventosOficiales.concat(eventosUsuario),

      dateClick: function (info) {
        var titulo = prompt('📌 Añadir evento para el ' + info.dateStr + ':\n(Escribe el título o deja vacío para cancelar)');
        if (!titulo || !titulo.trim()) return;
        var nuevoEvento = {
          id: 'user_' + Date.now(),
          title: '📌 ' + titulo.trim(),
          start: info.dateStr,
          color: '#16a34a',
          allDay: true
        };
        eventosUsuario.push(nuevoEvento);
        localStorage.setItem('mis_eventos_urukais', JSON.stringify(eventosUsuario));
        calendar.addEvent(nuevoEvento);
      },

      eventClick: function (info) {
        var id = info.event.id;
        if (id && id.indexOf('user_') === 0) {
          if (confirm('¿Eliminar "' + info.event.title + '"?')) {
            info.event.remove();
            eventosUsuario = eventosUsuario.filter(function (e) { return e.id !== id; });
            localStorage.setItem('mis_eventos_urukais', JSON.stringify(eventosUsuario));
          }
        } else {
          alert(info.event.title + '\n📅 ' + info.event.startStr);
        }
      }
    });

    calendar.render();

    var btnClear = document.getElementById('clearEvents');
    if (btnClear) {
      btnClear.addEventListener('click', function () {
        if (!confirm('¿Seguro que quieres borrar todos tus eventos?')) return;
        localStorage.removeItem('mis_eventos_urukais');
        eventosUsuario = [];
        calendar.getEvents().forEach(function (e) {
          if (e.id && e.id.indexOf('user_') === 0) e.remove();
        });
      });
    }
  }

  // ─────────────────────────────────────────────────────────
  // PUNTO DE ENTRADA ÚNICO
  // ─────────────────────────────────────────────────────────
  function runAll() {
    initFadeIn();
    initCalendar();
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(runAll);
  } else {
    document.addEventListener('DOMContentLoaded', runAll);
  }
})();
