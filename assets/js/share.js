/**
 * Share Buttons
 * Botones de compartir para redes sociales
 */

(function () {
  'use strict';

  function initShareButtons() {
    const box = document.querySelector('.share-buttons');
    if (!box || box.dataset.init === 'true') return;
    box.dataset.init = 'true';

    const url = encodeURIComponent(window.location.href);
    const title = encodeURIComponent(document.title);
    const prefix = 'Mira este capítulo del Libro del Desarrollador Web: ';
    const text = encodeURIComponent(prefix + document.title);

    const links = {
      '.share-twitter': 'https://twitter.com/intent/tweet?text=' + text + '&url=' + url,
      '.share-linkedin': 'https://www.linkedin.com/sharing/share-offsite/?url=' + url,
      '.share-whatsapp': 'https://api.whatsapp.com/send?text=' + text + '%20' + url,
      '.share-reddit': 'https://www.reddit.com/submit?url=' + url + '&title=' + title,
      '.share-email': 'mailto:?subject=' + title + '&body=' + text + '%20' + url,
    };

    Object.keys(links).forEach((sel) => {
      const btn = box.querySelector(sel);
      if (btn) {
        btn.addEventListener('click', () => {
          window.open(links[sel], '_blank', 'noopener,noreferrer,width=600,height=500');
        });
      }
    });

    const copy = box.querySelector('.share-copy');
    if (copy) {
      copy.addEventListener('click', async () => {
        if (!navigator.clipboard || !navigator.clipboard.writeText) return;
        try {
          await navigator.clipboard.writeText(window.location.href);
          const orig = copy.textContent;
          copy.textContent = '✅ Copiado';
          copy.classList.add('copied');
          setTimeout(() => {
            copy.textContent = orig;
            copy.classList.remove('copied');
          }, 2000);
        } catch (e) {
          console.warn('Share: copy failed', e);
        }
      });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initShareButtons);
  } else {
    initShareButtons();
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(initShareButtons);
  }
})();