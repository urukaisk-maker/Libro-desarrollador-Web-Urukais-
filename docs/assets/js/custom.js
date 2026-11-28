// custom.js — Scripts de página personalizados
// Compatible con Material for MkDocs navigation.instant
// (command palette eliminada: vive solo en command-palette.js)

(function () {
  'use strict';

  // ─────────────────────────────────────────────────────────
  // 1. GAMIFICACIÓN: marcar capítulo como completado
  // ─────────────────────────────────────────────────────────
  function initChapterComplete() {
    var path = window.location.pathname;
    if (path.indexOf('/capitulos/') === -1) return;

    setTimeout(function () {
      var content = document.querySelector('.md-content__inner');
      if (!content) return;
      if (content.querySelector('.chapter-complete-wrapper')) return;

      var wrapper = document.createElement('div');
      wrapper.className = 'chapter-complete-wrapper';

      var btn = document.createElement('button');
      btn.className = 'chapter-complete-btn';

      var completedChapters = JSON.parse(localStorage.getItem('completed_chapters') || '[]');
      var isCompleted = completedChapters.indexOf(path) !== -1;

      if (isCompleted) {
        btn.classList.add('completed');
        btn.innerHTML = '✅ Capítulo completado';
        btn.disabled = true;
      } else {
        btn.innerHTML = '🎯 Marcar como completado';
      }

      var navFooter = document.querySelector('.md-footer__inner');
      if (navFooter) {
        navFooter.parentNode.insertBefore(wrapper, navFooter);
      } else {
        content.appendChild(wrapper);
      }
      wrapper.appendChild(btn);

      btn.addEventListener('click', function () {
        if (btn.classList.contains('completed')) return;
        var list = JSON.parse(localStorage.getItem('completed_chapters') || '[]');
        if (list.indexOf(path) === -1) list.push(path);
        localStorage.setItem('completed_chapters', JSON.stringify(list));
        btn.classList.add('completed');
        btn.innerHTML = '✅ Capítulo completado';
        btn.disabled = true;
        mostrarToastInsignia(list.length);
      });
    }, 300);
  }

  function mostrarToastInsignia(total) {
    var toast = document.createElement('div');
    toast.className = 'badge-toast';
    toast.innerHTML =
      '<div class="badge-toast__icon">🏆</div>' +
      '<div>' +
        '<div style="font-weight: 700;">¡Logro desbloqueado!</div>' +
        '<div style="font-size: 0.85rem; color: #cbd5e1;">Has completado ' +
          total + ' capítulo' + (total > 1 ? 's' : '') + '</div>' +
      '</div>';
    document.body.appendChild(toast);
    setTimeout(function () { toast.classList.add('show'); }, 100);
    setTimeout(function () {
      toast.classList.remove('show');
      setTimeout(function () { toast.remove(); }, 400);
    }, 4000);
  }

  // ─────────────────────────────────────────────────────────
  // 2. DASHBOARD DE LOGROS
  // ─────────────────────────────────────────────────────────
  function initDashboard() {
    var dashboard = document.getElementById('achievements-dashboard');
    if (!dashboard || dashboard.dataset.init === 'true') return;
    dashboard.dataset.init = 'true';

    var completedChapters = JSON.parse(localStorage.getItem('completed_chapters') || '[]');
    var totalChapters = 38;
    var progress = Math.round((completedChapters.length / totalChapters) * 100);

    var html =
      '<div style="background: var(--md-default-bg-color); padding: 2rem; border-radius: 16px; border: 1px solid var(--md-default-fg-color--lightest); margin-bottom: 2rem;">' +
        '<h3 style="margin-top: 0; color: var(--md-primary-fg-color);">Tu Progreso</h3>' +
        '<div style="background: #e2e8f0; height: 20px; border-radius: 10px; overflow: hidden; margin: 1rem 0;">' +
          '<div style="background: linear-gradient(90deg, #a78bfa, #22d3ee); height: 100%; width: ' + progress + '%; transition: width 1s ease-out;"></div>' +
        '</div>' +
        '<p style="margin: 0; font-weight: 600; text-align: right;">' + progress + '% completado (' + completedChapters.length + '/' + totalChapters + ' capítulos)</p>' +
      '</div>' +
      '<h3>Capítulos Completados</h3>' +
      '<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 1rem; margin-top: 1rem;">';

    if (completedChapters.length === 0) {
      html += '<p>Aún no has completado ningún capítulo. ¡Empieza por el <a href="../capitulos/01-introduccion/">Capítulo 1</a>!</p>';
    } else {
      completedChapters.forEach(function (p) {
        var parts = p.split('/');
        var slug = parts[parts.length - 2] || parts[parts.length - 1];
        var nombre = slug.replace(/-/g, ' ').replace(/\b\w/g, function (l) { return l.toUpperCase(); });
        html +=
          '<div style="background: #dcfce7; color: #166534; padding: 1rem; border-radius: 8px; border: 1px solid #bbf7d0; font-weight: 600; display: flex; align-items: center; gap: 0.5rem;">' +
            '<span style="font-size: 1.2rem;">✅</span> ' + nombre +
          '</div>';
      });
    }
    html += '</div>';
    dashboard.innerHTML = html;
  }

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
  // 4. CALENDARIO (solo si existe #calendar y FullCalendar cargado)
  // ─────────────────────────────────────────────────────────
  function initCalendar() {
    var calendarEl = document.getElementById('calendar');
    if (!calendarEl || calendarEl.dataset.init === 'true') return;
    if (typeof FullCalendar === 'undefined') return;
    calendarEl.dataset.init = 'true';

    var eventosOficiales = [
      { title: 'Taller: Tu primer portfolio', date: '2026-11-15', color: '#a78bfa' },
      { title: 'Directo: Entrevistas técnicas', date: '2026-12-20', color: '#22d3ee' },
      { title: 'Charla: Introducción', date: '2026-10-01', color: '#16a34a' },
      { title: 'Reto Semanal #1', date: '2026-10-18', color: '#f59e0b' },
      { title: 'Reto Semanal #2', date: '2026-10-25', color: '#f59e0b' },
      { title: 'Reto Semanal #3', date: '2026-11-01', color: '#f59e0b' },
      { title: 'Reto Semanal #4', date: '2026-11-08', color: '#f59e0b' },
      { title: 'Reto Semanal #5', date: '2026-11-15', color: '#f59e0b' }
    ];

    var eventosUsuario = JSON.parse(localStorage.getItem('mis_eventos_urukais') || '[]');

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
  // 5. AI EXPLAIN en bloques de código (solo capítulos)
  //    Llama al Worker `urukais-ai-proxy` (Workers AI). El prompt del
  //    profesor lo construye el servidor: aquí solo se envía el código.
  // ─────────────────────────────────────────────────────────
  const AI_PROXY = 'https://urukais-ai-proxy.urukaisk.workers.dev/ia';
  const AI_MAX_CODE = 6000;
  const AI_MENSAJES = {
    demasiadas_peticiones: 'Has pedido muchas explicaciones seguidas. Espera un minuto y vuelve a intentarlo.',
    demasiado_largo: 'Este fragmento es muy largo para explicarlo de una vez. Copia solo la parte que te interesa.',
    ia_no_disponible: 'El profesor virtual no responde ahora mismo. Inténtalo en unos segundos.',
    sin_conexion: 'No hay conexión con el servicio de explicaciones. Comprueba tu red e inténtalo de nuevo.',
  };

  function initAiExplain() {
    if (window.location.pathname.indexOf('/capitulos/') === -1) return;

    document.querySelectorAll('.highlight').forEach(function (block) {
      if (block.querySelector('.ai-explain-btn')) return;

      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'ai-explain-btn';
      btn.textContent = '✨ Explícame';
      btn.title = 'Explicar este código con IA (gratis)';
      block.style.position = 'relative';
      block.appendChild(btn);

      // Panel de respuesta: se reutiliza uno por bloque, con aria-live para
      // que los lectores de pantalla anuncien la explicación.
      var panel = null;

      function mostrarPanel(texto, esError) {
        if (!panel) {
          panel = document.createElement('div');
          panel.className = 'ai-explain-panel';
          panel.setAttribute('aria-live', 'polite');
          block.insertAdjacentElement('afterend', panel);
        }
        panel.classList.toggle('is-error', !!esError);
        panel.textContent = texto;
        panel.hidden = false;
      }

      function restaurar() {
        btn.textContent = '✨ Explícame';
        btn.disabled = false;
        btn.removeAttribute('aria-busy');
      }

      btn.addEventListener('click', function () {
        var codeEl = block.querySelector('code');
        var codigo = codeEl ? codeEl.textContent : '';
        if (!codigo.trim()) return;

        if (codigo.length > AI_MAX_CODE) {
          mostrarPanel(AI_MENSAJES.demasiado_largo, true);
          return;
        }

        btn.textContent = '⏳ Pensando...';
        btn.disabled = true;
        btn.setAttribute('aria-busy', 'true');
        if (panel) panel.hidden = true;

        var lang = '';
        var codeClass = codeEl && codeEl.className ? codeEl.className : '';
        var match = codeClass.match(/language-([\w+#-]+)/);
        if (match) lang = match[1];

        fetch(AI_PROXY, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ code: codigo, lang: lang })
        })
          .then(function (res) {
            return res.json().catch(function () { return {}; }).then(function (data) {
              if (!res.ok) {
                var conocido = AI_MENSAJES[data && data.error];
                throw new Error(conocido || (data && data.mensaje) || 'No se pudo generar la explicación.');
              }
              return data;
            });
          })
          .then(function (data) {
            mostrarPanel(data.respuesta || 'No se recibió explicación.', false);
            restaurar();
          })
          .catch(function (error) {
            var mensaje = error && error.message ? error.message : AI_MENSAJES.sin_conexion;
            if (mensaje === 'Failed to fetch' || /network/i.test(mensaje)) {
              mensaje = AI_MENSAJES.sin_conexion;
            }
            mostrarPanel('❌ ' + mensaje, true);
            restaurar();
          });
      });
    });
  }

  // ─────────────────────────────────────────────────────────
  // 6. QUIZ
  // ─────────────────────────────────────────────────────────
  function initQuiz() {
    document.querySelectorAll('.quiz').forEach(function (quiz) {
      if (quiz.dataset.init === 'true') return;
      quiz.dataset.init = 'true';

      quiz.querySelectorAll('.quiz-question').forEach(function (q) {
        var answer = q.dataset.answer;
        if (!answer) return;
        q.querySelectorAll('.quiz-option').forEach(function (btn) {
          btn.addEventListener('click', function () {
            if (q.dataset.done) return;
            if (btn.dataset.opt === answer) {
              btn.classList.add('is-correct');
              q.dataset.done = '1';
            } else {
              btn.classList.add('is-wrong');
            }
          });
        });
      });
    });
  }

  // ─────────────────────────────────────────────────────────
  // 7. TASK LIST (solo en páginas con #form-tarea)
  // ─────────────────────────────────────────────────────────
  function initTaskList() {
    var formTarea = document.getElementById('form-tarea');
    if (!formTarea || formTarea.dataset.init === 'true') return;
    formTarea.dataset.init = 'true';

    var tareas = JSON.parse(localStorage.getItem('tareas') || '[]');
    var filtroActual = 'todas';

    function guardar() { localStorage.setItem('tareas', JSON.stringify(tareas)); }

    function render() {
      var lista = document.getElementById('lista-tareas');
      var contador = document.getElementById('contador');
      if (!lista) return;
      lista.innerHTML = '';

      var filtradas = tareas.filter(function (t) {
        if (filtroActual === 'pendientes') return !t.completada;
        if (filtroActual === 'completadas') return t.completada;
        return true;
      });

      filtradas.forEach(function (tarea) {
        var li = document.createElement('li');
        li.className = tarea.completada ? 'tarea tarea--completada' : 'tarea';
        li.dataset.id = tarea.id;
        li.innerHTML =
          '<input type="checkbox" ' + (tarea.completada ? 'checked' : '') + '>' +
          '<span>' + tarea.texto + '</span>' +
          '<button class="btn-eliminar" aria-label="Eliminar">🗑️</button>';
        lista.appendChild(li);
      });

      var pendientes = tareas.filter(function (t) { return !t.completada; }).length;
      if (contador) contador.textContent = 'Te quedan ' + pendientes + ' tarea' + (pendientes === 1 ? '' : 's');
    }

    formTarea.addEventListener('submit', function (e) {
      e.preventDefault();
      var input = document.getElementById('input-tarea');
      var texto = input.value.trim();
      if (!texto) return;
      tareas.push({ id: Date.now(), texto: texto, completada: false });
      input.value = '';
      guardar();
      render();
    });

    var lista = document.getElementById('lista-tareas');
    if (lista) {
      lista.addEventListener('click', function (e) {
        var li = e.target.closest('li');
        if (!li) return;
        var id = Number(li.dataset.id);

        if (e.target.matches('input[type="checkbox"]')) {
          var tarea = tareas.find(function (t) { return t.id === id; });
          if (tarea) { tarea.completada = !tarea.completada; guardar(); render(); }
        }
        if (e.target.matches('.btn-eliminar')) {
          tareas = tareas.filter(function (t) { return t.id !== id; });
          guardar();
          render();
        }
      });
    }

    document.querySelectorAll('[data-filtro]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        document.querySelectorAll('[data-filtro]').forEach(function (b) { b.classList.remove('activo'); });
        btn.classList.add('activo');
        filtroActual = btn.dataset.filtro;
        render();
      });
    });

    render();
  }

  // ─────────────────────────────────────────────────────────
  // PUNTO DE ENTRADA ÚNICO
  // ─────────────────────────────────────────────────────────
  function runAll() {
    initChapterComplete();
    initDashboard();
    initFadeIn();
    initCalendar();
    initAiExplain();
    initQuiz();
    initTaskList();
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(runAll);
  } else {
    document.addEventListener('DOMContentLoaded', runAll);
  }
})();