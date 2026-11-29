# 🎵 Música para programar

!!! quote "La banda sonora del desarrollador"
    Programar con música es una práctica muy común. Hay quien prefiere silencio absoluto, pero muchos encontramos en ciertos géneros el **foco perfecto** para entrar en estado de flow.

---

## 🔍 Buscar música (preview 30s)

Escribe el nombre de una canción o artista y pulsa **▶** para escuchar un preview de 30 segundos.

!!! info "De dónde sale la música"
    Los previews vienen de **iTunes**, **Deezer** y **Openverse** (música con licencia Creative Commons). Son fragmentos de 30 segundos con fines de escucha: no se descarga nada y no hace falta cuenta ni clave de API. Si una fuente no responde, el buscador prueba la siguiente y te dice cuál ha usado.

<div id="music-search-widget" class="music-widget">

<div class="music-buscador">
  <label class="music-buscador__label" for="music-search-input">Busca una canción o un artista</label>
  <div class="music-buscador__campo">
    <span class="music-buscador__icono" aria-hidden="true">🔍</span>
    <input type="search" id="music-search-input" placeholder="Daft Punk, Rosalía, lo-fi…" class="music-search-input" autocomplete="off" enterkeyhint="search">
  </div>
  <p class="music-buscador__ayuda">Previews de 30 segundos. Se buscan primero en iTunes, luego en Deezer y, si fallan, en música libre de Openverse.</p>
</div>

<div id="music-history" class="music-history"></div>

<div id="music-search-results" class="music-results"></div>

<div class="music-player" id="music-player">
  <div class="music-player__artwork">
    <img id="player-artwork" src="" alt="" width="64" height="64" hidden>
    <span class="music-player__nota" aria-hidden="true">♪</span>
  </div>

  <div class="music-player__info">
    <strong id="player-title">Sin reproducción</strong>
    <span id="player-artist">Busca una canción para empezar</span>
  </div>

  <div class="music-player__equalizer" id="player-equalizer" aria-hidden="true">
    <span></span><span></span><span></span><span></span><span></span>
  </div>

  <div class="music-player__controls">
    <button type="button" id="player-prev" class="music-player__btn" aria-label="Anterior">⏮</button>
    <button type="button" id="player-play" class="music-player__btn music-player__btn--play" aria-label="Reproducir">▶</button>
    <button type="button" id="player-next" class="music-player__btn" aria-label="Siguiente">⏭</button>
  </div>

  <div class="music-player__progress">
    <span id="player-current">0:00</span>
    <input type="range" id="player-seek" min="0" max="30" value="0" step="0.1" aria-label="Posición de la canción">
    <span id="player-duration">0:30</span>
  </div>

  <audio id="music-search-player" crossorigin="anonymous" preload="none"></audio>
</div>

</div>

---

## 🎯 ¿Qué música elegir según la tarea?

| Tarea | Género recomendado |
| :--- | :--- |
| **Escribir código nuevo** | Lo-fi hip hop, jazz |
| **Refactorizar** | Synthwave, electrónica |
| **Depurar errores** | Silencio o ruido blanco |
| **Leer documentación** | Clásica, ambient |
| **Diseñar** | Bandas sonoras de videojuegos |
| **Estudiar** | Lo-fi, piano suave |

!!! tip "El truco del flow"
    La música con **letra** distrae cuando estás leyendo o escribiendo código. Para tareas que requieren concentración profunda, elige música **instrumental**.

---

## 🎧 Playlists de la comunidad

¿Tienes una playlist que te funciona? Compártela en los [Retos de la comunidad](retos-comunidad.md) o abre un [issue en GitHub](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues).

---

## 📚 Recursos

- [Music for Programming (web)](https://musicforprogramming.net/)
- [Focus at Will (ciencia del focus)](https://www.focusatwill.com/)
- [Lofi Girl (YouTube)](https://www.youtube.com/@LofiGirl)
- [Synthwave Radio (YouTube)](https://www.youtube.com/@ThePrimeThanatos)

---

## 🧠 Quiz

!!! question "Comprueba lo aprendido"

??? success "1. ¿Qué tipo de música es mejor para concentrarse?"
    Música **instrumental** (sin letra). La letra distrae cuando estás leyendo o escribiendo código.

??? success "2. ¿Por qué las bandas sonoras de videojuegos son buenas para programar?"
    Porque están **diseñadas para no distraer** al jugador, que debe concentrarse en la tarea principal. Eso las hace perfectas para el trabajo cognitivo.

??? success "3. ¿Qué género es el más popular para programar?"
    El **lo-fi hip hop**. Ritmo constante, sin voces, y hay infinitas horas de contenido.

---

➡️ Volver a la [portada](index.md)
<script src="../javascripts/music-search.js"></script>