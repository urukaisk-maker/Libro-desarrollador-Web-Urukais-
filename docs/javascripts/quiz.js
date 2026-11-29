// Quiz interactivo para el Libro del Desarrollador Web
// Compatible con navigation.instant de Material: se reinicializa en cada página.
(function () {
  'use strict';

  function initQuizzes() {
    const quizzes = document.querySelectorAll('.quiz:not([data-quiz-init])');

    quizzes.forEach(function (quiz) {
      quiz.setAttribute('data-quiz-init', 'true');
      const questions = quiz.querySelectorAll('.quiz-question');

      questions.forEach(function (question) {
        // La respuesta no viaja en el HTML. Se pedía con `data-answer`, pero
        // inspeccionar la página y leer «data-answer=b» resuelve el quiz sin
        // pensar; y no es un secreto que haga falta proteger fuera del
        // navegador, es solo que el texto no tiene por qué estar ahí.
        // Se deduce de la propia opción marcada con `data-correct`.
        const opcionCorrecta = question.querySelector('.quiz-option[data-correct]');
        const correct = opcionCorrecta ? opcionCorrecta.getAttribute('data-opt') : null;
        const options = question.querySelectorAll('.quiz-option');

        options.forEach(function (option) {
          option.addEventListener('click', function () {
            // Si ya está respondida, no hacer nada
            if (question.classList.contains('answered')) return;
            question.classList.add('answered');

            const chosen = option.getAttribute('data-opt');

            if (chosen === correct) {
              option.classList.add('is-correct');
            } else {
              option.classList.add('is-wrong');
              // Marcar la correcta
              options.forEach(function (opt) {
                if (opt.getAttribute('data-opt') === correct) {
                  opt.classList.add('is-correct');
                }
              });
            }
          });
        });
      });
    });
  }

  if (typeof document$ !== 'undefined') {
    // Material con navigation.instant
    document$.subscribe(initQuizzes);
  }
  // Además, una pasada inmediata: si el documento ya está cargado cuando se
  // evalúa el script, `document$` ya emitió y no volvería a hacerlo hasta la
  // siguiente navegación. Sin esto, el quiz de la primera página se queda mudo.
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initQuizzes);
  } else {
    initQuizzes();
  }
})();
