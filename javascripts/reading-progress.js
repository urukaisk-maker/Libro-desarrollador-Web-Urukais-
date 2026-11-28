/**
 * Reading Progress Bar
 * Barra de progreso de lectura en la parte superior
 */

(function () {
  'use strict';

  const bar = document.getElementById('readingProgress');
  if (!bar) return;

  function updateProgress() {
    const docHeight = document.documentElement.scrollHeight - window.innerHeight;
    const scrollTop = window.scrollY;
    const progress = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;
    bar.style.width = progress + '%';
  }

  let ticking = false;
  function onScroll() {
    if (!ticking) {
      requestAnimationFrame(() => {
        updateProgress();
        ticking = false;
      });
      ticking = true;
    }
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', updateProgress);

  // Initial
  updateProgress();

  // Re-init on instant navigation
  if (typeof document$ !== 'undefined') {
    document$.subscribe(updateProgress);
  }
})();