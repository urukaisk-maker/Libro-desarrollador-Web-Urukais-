---
description: "Vídeos para aprender desarrollo web: abre los cursos en una ventana del libro o pega un enlace de YouTube."
---
# 🎬 Vídeos para aprender

Una pequeña selección de recursos para acompañar el libro. Abre un vídeo sin salir de la página o pega el enlace de otro que quieras ver.

!!! info "Antes de reproducir"
    Al abrir un vídeo se conecta con YouTube, que puede recibir información sobre tu visita y aplicar sus propias políticas. No se carga el reproductor hasta que lo solicitas. Si un vídeo no permite su inserción o no está disponible en tu región, puedes abrirlo directamente en YouTube.

<div class="videos-pagina" id="videos-pagina">
  <div class="videos-cabecera">
    <div>
      <span class="videos-etiqueta">TU ESPACIO DE APRENDIZAJE</span>
      <h2>Aprende a tu ritmo<span aria-hidden="true">.</span></h2>
      <p>Elige una clase, ponte cómodo y vuelve al libro cuando quieras.</p>
    </div>
    <span class="videos-cabecera__icono" aria-hidden="true">▶</span>
  </div>

  <section class="videos-seccion" aria-labelledby="videos-seleccion-titulo">
    <div class="videos-seccion__titulo">
      <div><span class="videos-etiqueta">PARA EMPEZAR</span><h2 id="videos-seleccion-titulo">Selección de vídeos</h2></div>
      <p>Recursos de otros creadores, seleccionados para aprender los fundamentos.</p>
    </div>
    <div class="videos-grid">
      <article class="video-grupo">
      <a class="video-tarjeta" href="https://www.youtube.com/watch?v=XqFR2lqBYPs">
        <span class="video-tarjeta__portada video-tarjeta__portada--html"><span class="video-tarjeta__codigo" aria-hidden="true">&lt;/&gt;</span><span class="video-tarjeta__play" aria-hidden="true">▶</span><span class="video-tarjeta__tema">01 / HTML</span></span>
        <span class="video-tarjeta__contenido"><span class="video-tarjeta__nivel">FUNDAMENTOS · HTML</span><strong class="video-tarjeta__titulo">Aprende HTML y CSS desde cero</strong><span class="video-tarjeta__descripcion">Curso de freeCodeCamp Español: estructura de páginas y primeros estilos.</span><span class="video-tarjeta__accion">Ver vídeo <span aria-hidden="true">↗</span></span></span>
      </a>
      <a class="video-capitulo-enlace" href="../capitulos/02-html-basico/">Leer capítulo de HTML →</a>
      </article>
      <article class="video-grupo">
      <a class="video-tarjeta" href="https://www.youtube.com/watch?v=kIkWatH_ZxU">
        <span class="video-tarjeta__portada video-tarjeta__portada--css"><span class="video-tarjeta__codigo" aria-hidden="true">{ }</span><span class="video-tarjeta__play" aria-hidden="true">▶</span><span class="video-tarjeta__tema">02 / CSS</span></span>
        <span class="video-tarjeta__contenido"><span class="video-tarjeta__nivel">FUNDAMENTOS · CSS</span><strong class="video-tarjeta__titulo">CSS: curso completo desde cero</strong><span class="video-tarjeta__descripcion">Aprende a dar estilo y construir diseños para la web.</span><span class="video-tarjeta__accion">Ver vídeo <span aria-hidden="true">↗</span></span></span>
      </a>
      <a class="video-capitulo-enlace" href="../capitulos/03-css-basico/">Leer capítulo de CSS →</a>
      </article>
      <article class="video-grupo">
      <a class="video-tarjeta" href="https://www.youtube.com/watch?v=1glVfFxj8a4">
        <span class="video-tarjeta__portada video-tarjeta__portada--js"><span class="video-tarjeta__codigo" aria-hidden="true">JS</span><span class="video-tarjeta__play" aria-hidden="true">▶</span><span class="video-tarjeta__tema">03 / JAVASCRIPT</span></span>
        <span class="video-tarjeta__contenido"><span class="video-tarjeta__nivel">FUNDAMENTOS · JAVASCRIPT</span><strong class="video-tarjeta__titulo">JavaScript desde cero para principiantes</strong><span class="video-tarjeta__descripcion">Da los primeros pasos con la lógica y la interacción.</span><span class="video-tarjeta__accion">Ver vídeo <span aria-hidden="true">↗</span></span></span>
      </a>
      <a class="video-capitulo-enlace" href="../capitulos/04-javascript/">Leer capítulo de JavaScript →</a>
      </article>
    </div>
  </section>

  <section class="videos-enlace" id="videos-enlace" aria-labelledby="videos-enlace-titulo" hidden>
    <div><span class="videos-etiqueta">TU PROPIA LISTA</span><h2 id="videos-enlace-titulo">¿Tienes otro vídeo en mente?</h2><p>Pega un enlace de YouTube para abrirlo aquí. El enlace no se guarda.</p></div>
    <form id="videos-formulario" novalidate>
      <label for="videos-url">Enlace del vídeo de YouTube</label>
      <div class="videos-enlace__controles"><input id="videos-url" type="url" inputmode="url" placeholder="https://www.youtube.com/watch?v=…" aria-describedby="videos-error" required><button type="submit">Abrir vídeo <span aria-hidden="true">↗</span></button></div>
      <p id="videos-error" class="videos-error" role="alert"></p>
    </form>
  </section>

  <dialog class="videos-dialogo" id="videos-dialogo" aria-labelledby="videos-dialogo-titulo">
    <div class="videos-dialogo__cabecera"><div><span class="videos-etiqueta">REPRODUCIENDO EN YOUTUBE</span><h2 id="videos-dialogo-titulo">Vídeo de YouTube</h2></div><button class="videos-dialogo__cerrar" id="videos-cerrar" type="button" aria-label="Cerrar vídeo">×</button></div>
    <div class="videos-dialogo__pantalla" id="videos-reproductor"></div>
    <div class="videos-dialogo__pie"><span>¿No se reproduce? Algunos vídeos no permiten su inserción.</span><a id="videos-original" href="https://www.youtube.com/" target="_blank" rel="noopener noreferrer">Abrir en YouTube ↗</a></div>
  </dialog>
</div>

---

¿Prefieres aprender leyendo? Empieza por la [introducción](introduccion.md) o consulta los [recursos por nivel](recursos.md).
