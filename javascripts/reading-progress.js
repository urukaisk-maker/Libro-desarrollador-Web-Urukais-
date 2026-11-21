// reading-progress.js — Barra de progreso de lectura (top)
// Compatible con Material for MkDocs navigation.instant

(function () {
  'use strict';

  var listenerAttached = false;

  function getOrCreateBar() {
    var bar = document.getElementById('reading-progress-bar');
    if (bar) return bar;
    bar = document.createElement('div');
    bar.id = 'reading-progress-bar';
    bar.className = 'reading-progress';
    document.body.appendChild(bar);
    return bar;
  }

  function updateProgress() {
    var bar = document.getElementById('reading-progress-bar');
    if (!bar) return;
    var scrollTop = window.scrollY || document.documentElement.scrollTop;
    var docHeight = document.documentElement.scrollHeight - window.innerHeight;
    var progress = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;
    bar.style.width = Math.min(progress, 100) + '%';
  }

  function ensureListener() {
    if (listenerAttached) return;
    window.addEventListener('scroll', updateProgress, { passive: true });
    window.addEventListener('resize', updateProgress, { passive: true });
    listenerAttached = true;
  }

  function bootstrap() {
    var content = document.querySelector('.md-content__inner');
    if (!content) {
      var bar = document.getElementById('reading-progress-bar');
      if (bar) bar.style.width = '0%';
      return;
    }
    getOrCreateBar();
    ensureListener();
    updateProgress();
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(bootstrap);
  } else {
    document.addEventListener('DOMContentLoaded', bootstrap);
  }
})();