// music-search.js — Buscador de música con iTunes + proxy + reproductor custom
// + ecualizador + historial de búsquedas
document.addEventListener('DOMContentLoaded', () => {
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

  const PROXY_BASE = 'https://urukais-ai-proxy.urukaisk.workers.dev';
  const AUDIO_PROXY = PROXY_BASE + '/audio-proxy';
  const SEARCH_PROXY = PROXY_BASE + '/itunes-search';
  const HISTORY_KEY = 'uru-music-history';
  const HISTORY_MAX = 6;

  let timeout = null;
  let playlist = [];
  let currentIndex = -1;

  // ---------- Historial de búsquedas ----------
  function getHistory() {
    try {
      const raw = localStorage.getItem(HISTORY_KEY);
      return raw ? JSON.parse(raw) : [];
    } catch { return []; }
  }

  function saveHistory(query) {
    const q = query.trim();
    if (!q) return;
    const history = getHistory().filter(item => item.toLowerCase() !== q.toLowerCase());
    history.unshift(q);
    localStorage.setItem(HISTORY_KEY, JSON.stringify(history.slice(0, HISTORY_MAX)));
    renderHistory();
  }

  function clearHistory() {
    localStorage.removeItem(HISTORY_KEY);
    renderHistory();
  }

  function renderHistory() {
    if (!historyEl) return;
    const history = getHistory();
    historyEl.replaceChildren();
    if (!history.length) return;

    const label = document.createElement('span');
    label.className = 'music-history__label';
    label.textContent = 'Recientes:';
    historyEl.appendChild(label);

    history.forEach((q) => {
      const chip = document.createElement('button');
      chip.type = 'button';
      chip.className = 'music-history__chip';
      chip.dataset.history = q;          // dataset escapa solo; no hay HTML
      chip.textContent = q;              // texto, nunca interpretado como HTML
      historyEl.appendChild(chip);
    });

    const clear = document.createElement('button');
    clear.type = 'button';
    clear.className = 'music-history__clear';
    clear.dataset.clearHistory = '';
    clear.textContent = 'Limpiar';
    historyEl.appendChild(clear);
  }

  if (historyEl) {
    historyEl.addEventListener('click', (e) => {
      const chip = e.target.closest('[data-history]');
      if (chip) {
        input.value = chip.dataset.history;
        input.dispatchEvent(new Event('input'));
        return;
      }
      if (e.target.closest('[data-clear-history]')) {
        clearHistory();
      }
    });
    renderHistory();
  }

  // ---------- Utilidades ----------
  // Solo aceptamos carátulas https de dominios de iTunes/Apple: una URL
  // maliciosa en artworkUrl podría cargar contenido de un tercero.
  const ALLOWED_ARTWORK_HOST = /(^|\.)(mzstatic\.com|apple\.com)$/i;

  function safeArtwork(url) {
    try {
      const parsed = new URL(String(url), window.location.href);
      if (parsed.protocol !== 'https:') return 'assets/favicon.svg';
      if (!ALLOWED_ARTWORK_HOST.test(parsed.hostname)) return 'assets/favicon.svg';
      return parsed.href;
    } catch {
      return 'assets/favicon.svg';
    }
  }

  const fmt = (s) => {
    if (!isFinite(s) || s < 0) return '0:00';
    const m = Math.floor(s / 60);
    const sec = Math.floor(s % 60).toString().padStart(2, '0');
    return `${m}:${sec}`;
  };

  // ---------- Buscar ----------
  input.addEventListener('input', () => {
    clearTimeout(timeout);
    const q = input.value.trim();
    if (q.length < 2) {
      results.innerHTML = '';
      playlist = [];
      currentIndex = -1;
      return;
    }
    timeout = setTimeout(() => searchiTunes(q), 400);
  });

  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      clearTimeout(timeout);
      const q = input.value.trim();
      if (q.length >= 2) {
        saveHistory(q);
        searchiTunes(q);
      }
    }
  });

  async function searchiTunes(query) {
    results.innerHTML = '<p>Buscando…</p>';
    try {
      // La búsqueda pasa por el Worker propio: fija los parámetros, cachea una
      // hora y devuelve solo los campos que se usan (sin exponer al navegador
      // a la API de Apple ni a sus cabeceras CORS cambiantes).
      const res = await fetch(`${SEARCH_PROXY}?term=${encodeURIComponent(query)}`);
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data && data.mensaje ? data.mensaje : `búsqueda ${res.status}`);
      if (!data || !Array.isArray(data.results)) throw new Error('respuesta inesperada');
      const tracks = data.results.filter(t => t.previewUrl);
      if (!tracks.length) {
        results.innerHTML = '<p>Sin resultados con preview disponible.</p>';
        playlist = [];
        currentIndex = -1;
        return;
      }

      playlist = tracks.map(t => ({
        preview: `${AUDIO_PROXY}?url=${encodeURIComponent(t.previewUrl)}`,
        title: String(t.trackName || 'Sin título'),
        artist: String(t.artistName || 'Artista desconocido'),
        artwork: safeArtwork(t.artworkUrl100 || t.artworkUrl60)
      }));
      currentIndex = -1;

      // Pintamos con DOM API: los nombres de canción/artista vienen de una API
      // externa y NUNCA deben interpretarse como HTML (riesgo de XSS).
      const fragment = document.createDocumentFragment();
      playlist.forEach((track, i) => {
        const row = document.createElement('div');
        row.className = 'music-result';
        row.dataset.trackIndex = String(i);

        const img = document.createElement('img');
        img.src = track.artwork;
        img.alt = '';                     // decorativa: el título está al lado
        img.width = 40;
        img.height = 40;
        img.loading = 'lazy';
        img.decoding = 'async';
        img.className = 'music-result__art';

        const info = document.createElement('div');
        info.className = 'music-result__info';
        const strong = document.createElement('strong');
        strong.textContent = track.title;
        const span = document.createElement('span');
        span.textContent = track.artist;
        info.append(strong, span);

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'md-button md-button--primary';
        btn.dataset.index = String(i);
        btn.textContent = '▶ Escuchar';
        btn.setAttribute('aria-label', `Escuchar ${track.title} de ${track.artist}`);

        row.append(img, info, btn);
        fragment.appendChild(row);
      });
      results.replaceChildren(fragment);
    } catch (e) {
      console.error('[music] error búsqueda:', e);
      results.innerHTML = '<p>Error al buscar. Inténtalo de nuevo.</p>';
    }
  }

  // ---------- Reproducir ----------
  function playTrack(index) {
    if (index < 0 || index >= playlist.length) return;
    currentIndex = index;
    const track = playlist[index];

    player.src = track.preview;
    player.load();
    player.play().catch(err => {
      console.error('[music] error reproducción:', err);
    });

    title.textContent = track.title;
    artist.textContent = track.artist;
    artwork.src = track.artwork;
    artwork.alt = track.title;
    playerBox.classList.add('is-playing');
    highlightTrack(index);
  }

  function highlightTrack(index) {
    document.querySelectorAll('.music-result').forEach((el, i) => {
      el.classList.toggle('is-playing', i === index);
    });
  }

  // ---------- Controles ----------
  btnPlay.addEventListener('click', () => {
    if (currentIndex === -1 && playlist.length) {
      playTrack(0);
      return;
    }
    if (player.paused) player.play();
    else player.pause();
  });

  btnPrev.addEventListener('click', () => {
    if (currentIndex > 0) playTrack(currentIndex - 1);
    else if (currentIndex === 0) playTrack(0);
  });

  btnNext.addEventListener('click', () => {
    if (currentIndex < playlist.length - 1) playTrack(currentIndex + 1);
  });

  // ---------- Eventos del <audio> ----------
  player.addEventListener('play', () => {
    btnPlay.textContent = '⏸';
    playerBox.classList.add('is-playing');
  });

  player.addEventListener('pause', () => {
    btnPlay.textContent = '▶';
    playerBox.classList.remove('is-playing');
  });

  player.addEventListener('loadedmetadata', () => {
    timeDuration.textContent = fmt(player.duration);
    seek.max = player.duration || 100;
  });

  player.addEventListener('timeupdate', () => {
    timeCurrent.textContent = fmt(player.currentTime);
    if (!seek.matches(':active')) {
      seek.value = player.currentTime;
    }
  });

  player.addEventListener('ended', () => {
    const next = currentIndex + 1;
    if (next < playlist.length) playTrack(next);
    else {
      highlightTrack(-1);
      currentIndex = -1;
      btnPlay.textContent = '▶';
      playerBox.classList.remove('is-playing');
    }
  });

  // Seek
  seek.addEventListener('input', () => {
    if (player.duration) player.currentTime = parseFloat(seek.value);
  });

  // Click en resultado
  results.addEventListener('click', (e) => {
    const btn = e.target.closest('button[data-index]');
    if (!btn) return;
    const index = parseInt(btn.dataset.index, 10);
    if (!isNaN(index)) playTrack(index);
  });
});