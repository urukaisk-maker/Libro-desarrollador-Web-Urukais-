/* Reproductor bajo demanda: YouTube solo se carga tras una acción del lector. */
(function () {
  'use strict';

  function idDeYoutube(valor) {
    let url;
    try { url = new URL(valor.trim()); } catch (_) { return null; }
    if (url.protocol !== 'https:' || url.username || url.password || url.port) return null;
    const host = url.hostname.toLowerCase();
    let id = '';
    if (host === 'youtu.be') {
      const partes = url.pathname.split('/').filter(Boolean);
      if (partes.length === 1) id = partes[0];
    } else if (['youtube.com', 'www.youtube.com', 'm.youtube.com', 'www.youtube-nocookie.com'].includes(host)) {
      if (url.pathname === '/watch') id = url.searchParams.get('v') || '';
      else {
        const coincidencia = url.pathname.match(/^\/(?:embed|shorts|live)\/([A-Za-z0-9_-]{11})\/?$/);
        if (coincidencia) id = coincidencia[1];
      }
    }
    return /^[A-Za-z0-9_-]{11}$/.test(id) ? id : null;
  }

  // En los capítulos el diálogo se crea solo cuando existe un enlace a vídeo.
  // Sus textos son constantes: los títulos de los enlaces se insertan con textContent.
  function crearDialogo() {
    const contenedor = document.createElement('div');
    contenedor.className = 'videos-pagina videos-capitulo-contenedor';
    contenedor.innerHTML = '<dialog class="videos-dialogo" id="videos-dialogo" aria-labelledby="videos-dialogo-titulo">' +
      '<div class="videos-dialogo__cabecera"><div><span class="videos-etiqueta">REPRODUCIENDO EN YOUTUBE</span>' +
      '<h2 id="videos-dialogo-titulo">Vídeo de YouTube</h2></div>' +
      '<button class="videos-dialogo__cerrar" id="videos-cerrar" type="button" aria-label="Cerrar vídeo">×</button></div>' +
      '<div class="videos-dialogo__pantalla" id="videos-reproductor"></div>' +
      '<div class="videos-dialogo__pie"><span>¿No se reproduce? Algunos vídeos no permiten su inserción.</span>' +
      '<a id="videos-original" href="https://www.youtube.com/" target="_blank" rel="noopener noreferrer">Abrir en YouTube ↗</a></div></dialog>';
    document.body.appendChild(contenedor);
    return contenedor.querySelector('dialog');
  }

  function iniciarVideos() {
    const pagina = document.getElementById('videos-pagina');
    const enlacesCapitulo = document.querySelectorAll('a.video-capitulo');
    if (!pagina && !enlacesCapitulo.length) return;
    let dialogo = document.getElementById('videos-dialogo');
    if (!dialogo && enlacesCapitulo.length) {
      // Sin soporte modal los enlaces siguen funcionando directamente en YouTube.
      if (typeof HTMLDialogElement === 'undefined' || typeof HTMLDialogElement.prototype.showModal !== 'function') return;
      dialogo = crearDialogo();
    }
    if (!dialogo || typeof dialogo.showModal !== 'function') return;
    const reproductor = dialogo.querySelector('#videos-reproductor');
    const titulo = dialogo.querySelector('#videos-dialogo-titulo');
    const original = dialogo.querySelector('#videos-original');
    const cerrar = dialogo.querySelector('#videos-cerrar');

    if (!dialogo.classList.contains('videos-inicializado')) {
      dialogo.classList.add('videos-inicializado');
      cerrar.addEventListener('click', function () { dialogo.close(); });
      dialogo.addEventListener('click', function (evento) {
        if (evento.target === dialogo) dialogo.close();
      });
      dialogo.addEventListener('close', function () {
        reproductor.replaceChildren(); // Detiene la reproducción y la conexión con el iframe.
        if (dialogo.activadorVideos && dialogo.activadorVideos.isConnected) dialogo.activadorVideos.focus();
        dialogo.activadorVideos = null;
      });
    }

    function abrir(id, nombre, origen) {
      dialogo.activadorVideos = origen;
      titulo.textContent = nombre;
      original.href = 'https://www.youtube.com/watch?v=' + id;
      const marco = document.createElement('iframe');
      marco.title = nombre;
      marco.src = 'https://www.youtube-nocookie.com/embed/' + id;
      marco.allow = 'accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      marco.allowFullscreen = true;
      marco.referrerPolicy = 'strict-origin-when-cross-origin';
      reproductor.replaceChildren(marco);
      dialogo.showModal();
      cerrar.focus();
    }

    document.querySelectorAll('a.video-tarjeta, a.video-capitulo').forEach(function (enlace) {
      if (enlace.classList.contains('video-vinculado')) return;
      enlace.classList.add('video-vinculado');
      enlace.addEventListener('click', function (evento) {
        if (evento.button !== 0 || evento.metaKey || evento.ctrlKey || evento.shiftKey || evento.altKey) return;
        const id = idDeYoutube(enlace.href);
        if (!id) return;
        evento.preventDefault();
        const etiqueta = enlace.querySelector('.video-tarjeta__titulo');
        abrir(id, etiqueta ? etiqueta.textContent : enlace.textContent.trim(), enlace);
      });
    });

    if (!pagina || pagina.classList.contains('videos-inicializado')) return;
    pagina.classList.add('videos-inicializado');
    const formulario = pagina.querySelector('#videos-formulario');
    const entrada = pagina.querySelector('#videos-url');
    const error = pagina.querySelector('#videos-error');
    pagina.querySelector('#videos-enlace').hidden = false;
    formulario.addEventListener('submit', function (evento) {
      evento.preventDefault();
      const id = idDeYoutube(entrada.value);
      if (!id) {
        error.textContent = 'Introduce un enlace válido de un vídeo de YouTube (no una lista o un canal).';
        entrada.setAttribute('aria-invalid', 'true');
        entrada.focus();
        return;
      }
      error.textContent = '';
      entrada.removeAttribute('aria-invalid');
      abrir(id, 'Vídeo de YouTube', entrada);
    });
    entrada.addEventListener('input', function () {
      error.textContent = '';
      entrada.removeAttribute('aria-invalid');
    });
  }

  if (typeof document$ !== 'undefined') document$.subscribe(iniciarVideos);
  else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciarVideos);
  else iniciarVideos();
})();
