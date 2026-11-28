// quiz.js — Quizzes interactivos de los capítulos
//
// Cada quiz es un bloque .quiz con preguntas .quiz-question[data-answer="b"]
// y opciones .quiz-option[data-opt="a"|"b"|...]. Se apoya en delegación de
// eventos y ARIA para que funcione con teclado y lectores de pantalla.
//
// Accesibilidad: las opciones se convierten en botones reales con role="radio"
// dentro de un role="radiogroup", y el resultado se anuncia con aria-live.

(function () {
  'use strict';

  function buildOption(option, group) {
    var letter = (option.getAttribute('data-opt') || '').toLowerCase();
    var label = option.textContent.trim();

    // Elemento clicable real: <button>, para que funcione con teclado.
    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'quiz-option';
    button.setAttribute('data-opt', letter);
    button.setAttribute('role', 'radio');
    button.setAttribute('aria-checked', 'false');
    button.tabIndex = -1;
    button.textContent = label;

    // Mantén el contenido original si tenía marcado enriquecido (negritas).
    if (option.children.length) {
      button.replaceChildren.apply(button, Array.prototype.slice.call(option.childNodes));
    }

    group.appendChild(button);
    return button;
  }

  function initQuiz(quiz) {
    if (quiz.dataset.quizInit === 'true') return;
    quiz.dataset.quizInit = 'true';

    var questions = quiz.querySelectorAll('.quiz-question');
    if (!questions.length) return;

    quiz.setAttribute('role', 'group');
    quiz.setAttribute('aria-label', 'Quiz de autoevaluación');

    questions.forEach(function (question, qIndex) {
      var correct = (question.getAttribute('data-answer') || '').toLowerCase().trim();
      var rawOptions = Array.prototype.slice.call(question.querySelectorAll('.quiz-option'));
      if (!rawOptions.length) return;

      var group = document.createElement('div');
      group.className = 'quiz-options';
      group.setAttribute('role', 'radiogroup');

      var feedbackId = 'quiz-feedback-' + Math.random().toString(36).slice(2, 8);
      var feedback = document.createElement('p');
      feedback.className = 'quiz-feedback';
      feedback.id = feedbackId;
      feedback.setAttribute('aria-live', 'polite');
      feedback.hidden = true;

      var buttons = rawOptions.map(function (opt) {
        // Quitamos el original y dejamos el botón accesible en su lugar.
        opt.parentNode.removeChild(opt);
        return buildOption(opt, group);
      });

      question.appendChild(group);
      question.appendChild(feedback);

      var answered = false;

      function select(button) {
        if (answered) return;
        answered = true;
        question.classList.add('answered');
        question.dataset.respuesta = button.getAttribute('data-opt');

        buttons.forEach(function (b) {
          b.disabled = true;
          b.tabIndex = -1;
          b.setAttribute('aria-checked', String(b === button));
        });

        var isCorrect = button.getAttribute('data-opt') === correct;
        button.classList.add(isCorrect ? 'is-correct' : 'is-wrong');
        group.setAttribute('aria-describedby', feedbackId);

        if (!isCorrect) {
          var right = buttons.filter(function (b) {
            return b.getAttribute('data-opt') === correct;
          })[0];
          if (right) {
            right.classList.add('is-correct');
            button.setAttribute(
              'aria-label',
              button.textContent.trim() + '. Respuesta incorrecta. La correcta es ' + right.textContent.trim()
            );
          }
        }

        feedback.hidden = false;
        feedback.classList.add(isCorrect ? 'is-correct' : 'is-wrong');
        feedback.textContent = isCorrect
          ? '✅ ¡Correcto!'
          : '❌ No es la respuesta correcta. Revisa la opción marcada en verde.';
      }

      buttons.forEach(function (button) {
        button.addEventListener('click', function () {
          select(button);
        });

        button.addEventListener('keydown', function (event) {
          var index = buttons.indexOf(button);
          var next = null;
          if (event.key === 'ArrowDown' || event.key === 'ArrowRight') {
            next = buttons[(index + 1) % buttons.length];
          } else if (event.key === 'ArrowUp' || event.key === 'ArrowLeft') {
            next = buttons[(index - 1 + buttons.length) % buttons.length];
          } else if (event.key === ' ' || event.key === 'Enter') {
            event.preventDefault();
            select(button);
            return;
          }
          if (next) {
            event.preventDefault();
            next.focus();
          }
        });
      });

      // Añadimos el número de pregunta si no existe ya.
      if (!question.querySelector('.quiz-question__number')) {
        var number = document.createElement('span');
        number.className = 'quiz-question__number';
        number.textContent = 'Pregunta ' + (qIndex + 1);
        question.insertBefore(number, question.firstChild);
      }

      // aria-label del grupo: el enunciado completo de la pregunta (no solo el
      // número), para que quien use lector de pantalla sepa qué está eligiendo.
      var enunciado = question.querySelector('p, h3');
      var textoEnunciado = enunciado ? enunciado.textContent.trim().replace(/\s+/g, ' ') : '';
      textoEnunciado = textoEnunciado.replace(/^(\d+\.\s*)/, '');
      group.setAttribute(
        'aria-label',
        'Pregunta ' + (qIndex + 1) + (textoEnunciado ? ': ' + textoEnunciado : '')
      );

    });
  }

  function initAll() {
    document.querySelectorAll('.quiz').forEach(initQuiz);
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(initAll);
  } else if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAll);
  } else {
    initAll();
  }
})();
