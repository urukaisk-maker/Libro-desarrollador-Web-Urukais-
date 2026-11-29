/**
 * music-search.js — Buscador y reproductor de previews de 30 s.
 *
 * Estado anterior (roto): usaba la API de iTunes y un proxy propio en
 * Cloudflare Workers (`urukais-ai-proxy...`) que dejó de responder. La petición
 * fallaba y la página mostraba "Error al buscar" sin explicar nada.
 *
 * Ahora, tres fuentes públicas, sin proxy ni claves de API:
 *   1. iTunes Search   — previews de 30 s en AAC, la que mejor catálogo tiene.
 *   2. Deezer          — previews MP3 de 30 s. Sin clave para búsqueda simple.
 *   3. Openverse (CC)  — música con licencia Creative Commons, para quien
 *                        prefiera algo libre de derechos (documentación de audio).
 *
 * Cada fuente puede fallar por CORS o por caída; si una no responde, se prueba
 * la siguiente y se avisa al usuario de qué ha pasado.
 *
 * Compatible con `navigation.instant`: se reinicializa en cada navegación.
 */
(function () {
  'use strict';

  const HISTORY_KEY = 'uru-music-history';
  const HISTORY_MAX = 6;
  const MIN_CHARS = 2;

  // Deezer exige JSONP o proxy por CORS. Se intenta directo primero: si el
  // navegador lo bloquea, el catch pasa a la siguiente fuente y la página sigue
  // funcionando (no se rompe nada, solo se pierde esa fuente).
  const FUENTES = [
    {
      id: 'itunes',
      nombre: 'iTunes',
      buscar: async (q) => {
        const url = `https://itunes.apple.com/search?term=${encodeURIComponent(q)}&media=music&limit=8`;
        const res = await fetch(url);
        if (!res.ok) throw new Error(`iTunes ${res.status}`);
        const data = await res.json();
        return (data.results || [])
          .filter((t) => t.previewUrl)
          .map((t) => ({
            preview: t.previewUrl,
            title: t.trackName,
            artist: t.artistName,
            artwork: t.artworkUrl100 || t.artworkUrl60 || '',
            fuente: 'iTunes',
          }));
      },
    },
    {
      id: 'deezer',
      nombre: 'Deezer',
      buscar: async (q) => {
        const url = `https://api.deezer.com/search?q=${encodeURIComponent(q)}&limit=8`;
        const res = await fetch(url);
        if (!res.ok) throw new Error(`Deezer ${res.status}`);
        const data = await res.json();
        return (data.data || [])
          .filter((t) => t.preview)
          .map((t) => ({
            preview: t.preview,
            title: t.title,
            artist: t.artist && t.artist.name,
            artwork: t.album && t.album.cover_small,
            fuente: 'Deezer',
          }));
      },
    },
    {
      id: 'openverse',
      nombre: 'Openverse',
      buscar: async (q) => {
        const url = `https://api.openverse.org/v1/audio/?q=${encodeURIComponent(q)}&page_size=8`;
        const res = await fetch(url);
        if (!res.ok) throw new Error(`Openverse ${res.status}`);
        const data = await res.json();
        return (data.results || [])
          .filter((t) => t.url)
          .map((t) => ({
            preview: t.url,
            title: t.title,
            artist: t.creator || 'Desconocido',
            artwork: t.thumbnail || '',
            fuente: 'Openverse (CC)',
          }));
      },
    },
  ];

  function fmt(segundos) {
    if (!isFinite(segundos) || segundos < 0) return '0:00';
    const m = Math.floor(segundos / 60);
    const s = Math.floor(segundos % 60);
    return `${m}:${String(s).padStart(2, '0')}`;
  }

  function escapar(texto) {
    return String(texto == null ? '' : texto)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function initMusicSearch() {
    const input = document.getElementById('music-search-input');
    const results = document.getElementById('music-search-results');
    const player = document.getElementById('music-search-player');
    const playerBox = document.getElementById('music-player');
    const artwork = document.getElementById('player-artwork');
    const title = document.getElementById('player-title');
    const artist = document.getElementById('player-artist');
    const btnPrev = document.getElementById('player-prev');
    const btnPlay = document.getElementById('player-play');
    const btnNext = document.getElementById('player-next');
    const seek = document.getElementById('player-seek');
    const timeCurrent = document.getElementById('player-current');
    const timeDuration = document.getElementById('player-duration');
    const historyEl = document.getElementById('music-history');

    if (!input || !results || !player) return;

    // Evita listeners duplicados al volver a la página con navigation.instant
    if (input.dataset.musicListo === '1') return;
    input.dataset.musicListo = '1';

    let debounce = null;
    let peticion = 0; // descarta respuestas viejas si el usuario sigue escribiendo
    let playlist = [];
    let currentIndex = -1;

    /* ---------------- Historial de búsquedas ---------------- */

    function getHistory() {
      try {
        const raw = localStorage.getItem(HISTORY_KEY);
        return raw ? JSON.parse(raw) : [];
      } catch {
        return [];
      }
    }

    function saveHistory(query) {
      const q = query.trim();
      if (!q) return;
      const history = getHistory().filter((item) => item.toLowerCase() !== q.toLowerCase());
      history.unshift(q);
      try {
        localStorage.setItem(HISTORY_KEY, JSON.stringify(history.slice(0, HISTORY_MAX)));
      } catch {
        /* modo privado: el historial es opcional */
      }
      renderHistory();
    }

    function renderHistory() {
      if (!historyEl) return;
      const history = getHistory();
      if (!history.length) {
        historyEl.innerHTML = '';
        return;
      }
      historyEl.innerHTML = `
        <span class="music-history__label">Recientes</span>
        ${history.map((q) => `<button type="button" class="music-history__chip" data-history="${escapar(q)}">${escapar(q)}</button>`).join('')}
        <button type="button" class="music-history__clear" data-clear-history>Limpiar</button>
      `;
    }

    if (historyEl) {
      historyEl.addEventListener('click', (e) => {
        const chip = e.target.closest('[data-history]');
        if (chip) {
          input.value = chip.dataset.history;
          buscar(input.value);
          return;
        }
        if (e.target.closest('[data-clear-history]')) {
          try {
            localStorage.removeItem(HISTORY_KEY);
          } catch {
            /* sin historial guardado */
          }
          renderHistory();
        }
      });
    }

    /* ---------------- Búsqueda ---------------- */

    function mensaje(texto, tipo) {
      results.innerHTML = `<p class="music-estado music-estado--${tipo || 'info'}">${texto}</p>`;
    }

    async function buscar(query) {
      const q = String(query || '').trim();
      if (q.length < MIN_CHARS) {
        mensaje(`Escribe al menos ${MIN_CHARS} letras.`, 'info');
        return;
      }

      const miPeticion = ++peticion;
      mensaje('<span class="music-spinner" aria-hidden="true"></span> Buscando…', 'cargando');

      const fallos = [];
      for (const fuente of FUENTES) {
        try {
          const pistas = await fuente.buscar(q);
          if (miPeticion !== peticion) return; // llegó tarde: hay otra búsqueda
          if (pistas.length) {
            pintar(pistas, fuente);
            saveHistory(q);
            return;
          }
          fallos.push(`${fuente.nombre}: sin resultados`);
        } catch (error) {
          console.warn(`[music] ${fuente.nombre} no responde:`, error.message);
          fallos.push(`${fuente.nombre}: no disponible`);
        }
        if (miPeticion !== peticion) return;
      }

      mensaje(
        `No he encontrado «${escapar(q)}».<br><small>${escapar(fallos.join(' · '))}</small><br>` +
          'Prueba con otro nombre, o revisa si tu navegador o una extensión está bloqueando las peticiones.',
        'error'
      );
      playlist = [];
      currentIndex = -1;
    }

    function pintar(pistas, fuente) {
      playlist = pistas;
      currentIndex = -1;
      results.innerHTML =
        `<p class="music-fuente">${pistas.length} resultados · fuente: <strong>${escapar(fuente.nombre)}</strong></p>` +
        pistas
          .map(
            (t, i) => `
        <div class="music-result" data-track-index="${i}">
          ${
            t.artwork
              ? `<img src="${escapar(t.artwork)}" alt="" width="48" height="48" loading="lazy">`
              : '<span class="music-result__sinarte" aria-hidden="true">♪</span>'
          }
          <div class="music-result__info">
            <strong>${escapar(t.title)}</strong>
            <span>${escapar(t.artist)}</span>
          </div>
          <button type="button" class="music-result__btn" data-index="${i}" aria-label="Escuchar ${escapar(t.title)}">▶</button>
        </div>`
          )
          .join('');
    }

    /* ---------------- Reproductor ---------------- */

    function playTrack(index) {
      if (index < 0 || index >= playlist.length) return;
      currentIndex = index;
      const track = playlist[index];

      playerBox.classList.add('is-loading');
      player.src = track.preview;
      player.load();

      title.textContent = track.title;
      artist.textContent = track.artist;
      if (track.artwork) {
        artwork.src = track.artwork;
        artwork.alt = `${track.title}, de ${track.artist}`;
        artwork.hidden = false;
      } else {
        artwork.removeAttribute('src');
        artwork.hidden = true;
      }
      highlightTrack(index);

      player.play().catch((error) => {
        console.warn('[music] no se pudo reproducir:', error);
        playerBox.classList.remove('is-loading');
        artist.textContent = 'No se pudo reproducir el preview. Prueba con otra canción.';
      });
    }

    function highlightTrack(index) {
      results.querySelectorAll('.music-result').forEach((el, i) => {
        el.classList.toggle('is-playing', i === index);
      });
    }

    /* ---------------- Controles ---------------- */

    btnPlay.addEventListener('click', () => {
      if (currentIndex === -1 && playlist.length) {
        playTrack(0);
        return;
      }
      if (player.paused) player.play().catch(() => {});
      else player.pause();
    });

    btnPrev.addEventListener('click', () => {
      if (currentIndex > 0) playTrack(currentIndex - 1);
      else if (currentIndex === 0) playTrack(0);
    });

    btnNext.addEventListener('click', () => {
      if (currentIndex < playlist.length - 1) playTrack(currentIndex + 1);
    });

    /* ---------------- Eventos del <audio> ---------------- */

    player.addEventListener('playing', () => {
      playerBox.classList.remove('is-loading');
      playerBox.classList.add('is-playing');
      btnPlay.textContent = '⏸';
      btnPlay.setAttribute('aria-label', 'Pausar');
    });

    player.addEventListener('pause', () => {
      playerBox.classList.remove('is-playing');
      btnPlay.textContent = '▶';
      btnPlay.setAttribute('aria-label', 'Reproducir');
    });

    player.addEventListener('waiting', () => playerBox.classList.add('is-loading'));
    player.addEventListener('canplay', () => playerBox.classList.remove('is-loading'));

    player.addEventListener('loadedmetadata', () => {
      const duracion = Number.isFinite(player.duration) ? player.duration : 30;
      timeDuration.textContent = fmt(duracion);
      seek.max = duracion;
    });

    player.addEventListener('timeupdate', () => {
      timeCurrent.textContent = fmt(player.currentTime);
      if (!seek.matches(':active')) seek.value = player.currentTime;
    });

    player.addEventListener('error', () => {
      playerBox.classList.remove('is-playing', 'is-loading');
      btnPlay.textContent = '▶';
      if (currentIndex !== -1) {
        artist.textContent = 'Preview no disponible. Prueba con otra canción.';
      }
    });

    player.addEventListener('ended', () => {
      const siguiente = currentIndex + 1;
      if (siguiente < playlist.length) playTrack(siguiente);
      else {
        highlightTrack(-1);
        currentIndex = -1;
        btnPlay.textContent = '▶';
        playerBox.classList.remove('is-playing');
      }
    });

    seek.addEventListener('input', () => {
      if (player.duration) player.currentTime = parseFloat(seek.value);
    });

    results.addEventListener('click', (e) => {
      const btn = e.target.closest('button[data-index]');
      if (!btn) return;
      const index = parseInt(btn.dataset.index, 10);
      if (!isNaN(index)) playTrack(index);
    });

    /* ---------------- Entrada ---------------- */

    input.addEventListener('input', () => {
      clearTimeout(debounce);
      const q = input.value.trim();
      if (q.length < MIN_CHARS) {
        clearTimeout(debounce);
        if (!q) results.innerHTML = '';
        return;
      }
      debounce = setTimeout(() => buscar(q), 450);
    });

    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        e.preventDefault();
        clearTimeout(debounce);
        buscar(input.value);
      }
    });

    renderHistory();
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(initMusicSearch);
  } else {
    document.addEventListener('DOMContentLoaded', initMusicSearch);
  }
})();
