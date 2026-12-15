/**
 * scripts/verifica-navegador.mjs
 * Comprueba el sitio construido como lo haría una persona con el navegador:
 * pulsando botones y mirando si pasa algo.
 *
 * Por qué existe
 * --------------
 * Los tests de Python revisan el HTML y los enlaces, y no ven nada de esto:
 *
 *   - 82 botones «Copiar enlace» con su `data-copy-url` y sin un solo listener.
 *     Se pulsaban y no ocurría nada. El CSS incluso tenía ya `.copied`.
 *   - La respuesta del quiz escrita en el HTML (`data-answer="b"`).
 *   - `quiz.js` suscrito sólo a `document$`: si el script se evalúa con el
 *     documento ya cargado, el quiz de la primera página no arranca nunca.
 *
 * Los tres pasaron revisiones y build --strict. Los tres se ven en diez
 * segundos abriendo la página. Esto último es lo que no se automatizaba.
 *
 * Cómo lo hace
 * ------------
 * Sin navegador real (en esta imagen no hay): jsdom carga el HTML construido,
 * ejecuta los scripts del sitio y se simulan los clics. No prueba el CSS ni el
 * pintado; prueba el cableado, que es donde estaban los fallos.
 *
 * Uso
 * ---
 *   node scripts/verifica-navegador.mjs            # todo
 *   node scripts/verifica-navegador.mjs --verboso
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SITE = path.join(RAIZ, 'site');
const VERBOSO = process.argv.includes('--verboso');

/* ── Carga de jsdom con un mensaje útil si falta ─────────────────────────── */
// Ojo: `import('jsdom')` de ESM NO mira NODE_PATH. Con createRequire sí, que es
// lo que permite apuntar a unos node_modules sueltos sin instalar nada aquí.
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);

let JSDOM;
try {
  ({ JSDOM } = require('jsdom'));
} catch {
  console.error(
    `✗ Falta jsdom (Node ${process.version}).\n` +
      '  jsdom 31 necesita Node >= 22.22. Con Node 20 no se instala.\n' +
      '  Instálalo donde el proyecto lo espera:\n' +
      '    npm install        (lee package.json)\n' +
      '  O suelta el enlace global:\n' +
      '    NODE_PATH=/ruta/a/node_modules node scripts/verifica-navegador.mjs'
  );
  process.exit(2);
}

if (!fs.existsSync(SITE)) {
  console.error('✗ No existe site/. Ejecuta antes: mkdocs build');
  process.exit(2);
}

/* ── Utilidades ──────────────────────────────────────────────────────────── */

const resultados = [];
let grupo = '';

function nuevaSeccion(titulo) {
  grupo = titulo;
  if (VERBOSO) console.log(`\n${titulo}`);
}

/** Registra una comprobación. `detalle` sólo se enseña si falla o si --verboso. */
function comprueba(nombre, ok, detalle = '') {
  resultados.push({ grupo, nombre, ok: Boolean(ok), detalle });
  if (VERBOSO || !ok) {
    const marca = ok ? '  ✓' : '  ✗';
    console.log(`${marca} ${nombre}${detalle && !ok ? `\n      → ${detalle}` : ''}`);
  }
}

function paginas(patron = '**/*.html') {
  const salida = [];
  (function recorre(dir) {
    for (const entrada of fs.readdirSync(dir, { withFileTypes: true })) {
      const completo = path.join(dir, entrada.name);
      if (entrada.isDirectory()) recorre(completo);
      else if (entrada.name.endsWith('.html')) salida.push(completo);
    }
  })(SITE);
  return salida.sort();
}

/** Scripts de terceros: se cargan en el navegador, pero aquí no se evalúan. */
const TERCEROS = /bundle[.a-z0-9]*\.min\.js$|glightbox|mermaid|katex|mathjax/i;

/**
 * Traduce el `src` de un <script> a un fichero de `site/`.
 * Los `../` se dejan tal cual: `path.resolve` los resuelve solo. Quitarlos a
 * mano (lo primero que hice) apunta a una carpeta que no existe y el arnés se
 * queda sin scripts, con todo el sitio «roto» por culpa de la prueba.
 */
function ficheroDelScript(rutaHtml, src) {
  if (src.startsWith('/')) return path.join(SITE, src);
  return path.resolve(path.dirname(rutaHtml), src);
}

/**
 * Monta una página con sus scripts.
 *
 * Carga los <script src> locales en orden, como el navegador. Los externos
 * (CDN) se saltan: aquí no hay red y ninguno de los fallos que buscamos
 * dependía de ellos.
 */
function monta(rutaHtml, { url, preparar } = {}) {
  const html = fs.readFileSync(rutaHtml, 'utf8');
  const dom = new JSDOM(html, {
    runScripts: 'outside-only',
    pretendToBeVisual: true,
    url: url || `https://libro.urukais.com/${path.relative(SITE, rutaHtml)}`.replace(/index\.html$/, ''),
  });
  const { window } = dom;

  // localStorage puede no existir si la URL es opaca; los scripts lo toleran,
  // pero dejamos uno en memoria para que el progreso funcione igual.
  if (!window.localStorage) {
    const almacen = new Map();
    Object.defineProperty(window, 'localStorage', {
      value: {
        getItem: (k) => (almacen.has(k) ? almacen.get(k) : null),
        setItem: (k, v) => almacen.set(k, String(v)),
        removeItem: (k) => almacen.delete(k),
        clear: () => almacen.clear(),
      },
      configurable: true,
    });
  }

  // Los errores se recogen desde el principio: el sustituto de `document$`
  // también puede fallar, y ese fallo aborta el script que se estaba evaluando.
  const erroresJs = [];
  // En el navegador, Material define `document$` y `matchMedia` antes de que
  // corran los scripts del sitio. Sin este apaño, cualquier script que use
  // `document$.subscribe` aquí parecería roto sin estarlo.
  if (typeof window.matchMedia !== 'function') {
    window.matchMedia = () => ({
      matches: false,
      media: '',
      addEventListener() {},
      removeEventListener() {},
      addListener() {},
      removeListener() {},
    });
  }
  if (typeof window.document$ === 'undefined') {
    const observadores = [];
    window.document$ = {
      subscribe(fn) {
        observadores.push(fn);
        try { fn(window.document); } catch (e) { erroresJs.push(`document$: ${e.message}`); }
        return { unsubscribe() {} };
      },
      next(v) { for (const fn of observadores) fn(v); },
    };
  }
  if (typeof window.IntersectionObserver !== 'function') {
    window.IntersectionObserver = class {
      constructor(cb) { this.cb = cb; }
      observe(el) { this.cb([{ target: el, isIntersecting: true, intersectionRatio: 1 }], this); }
      unobserve() {}
      disconnect() {}
      takeRecords() { return []; }
    };
  }
  if (typeof window.location$ === 'undefined') {
    window.location$ = { subscribe() { return { unsubscribe() {} }; } };
  }

  window.addEventListener('error', (e) => erroresJs.push(e.message || String(e.error)));

  // Los scripts del sitio escriben en consola («[DD] Loaded…»). Aquí se traga:
  // la salida de la suite es el informe, no el log de la página. Los errores sí
  // se guardan, que es lo que se comprueba.
  window.console = {
    log() {}, info() {}, warn() {}, debug() {},
    error: (...args) => erroresJs.push(args.map(String).join(' ')),
  };

  if (preparar) preparar(window);

  for (const script of window.document.querySelectorAll('script[src]')) {
    const src = script.getAttribute('src');
    if (!src || /^https?:|^\/\//.test(src)) continue;
    // Material trae su propio código (bundle.min.js) y no corre aquí: pide
    // `IntersectionObserver`, `__md_get` y media decena más que jsdom no tiene.
    // Se salta a propósito. Sus `data-*` (pestañas, etc.) también quedan fuera
    // del detector de ganchos, porque no son nuestros.
    if (TERCEROS.test(src)) continue;
    const destino = ficheroDelScript(rutaHtml, src);
    if (!fs.existsSync(destino)) continue;
    try {
      window.eval(fs.readFileSync(destino, 'utf8'));
    } catch (e) {
      erroresJs.push(`${src}: ${e.message}`);
    }
  }

  return { dom, window, erroresJs };
}

const espera = (ms = 30) => new Promise((r) => setTimeout(r, ms));

/* ══════════════════════════════════════════════════════════════════════════
   1. Botones «Copiar enlace»: tienen que copiar y confirmarlo
   ══════════════════════════════════════════════════════════════════════════ */
nuevaSeccion('1. Botones «Copiar enlace»');

{
  const conBoton = paginas().filter((p) => fs.readFileSync(p, 'utf8').includes('data-copy-url'));
  comprueba('Hay páginas con botón de copiar', conBoton.length > 0, `${conBoton.length} páginas`);

  // Una muestra variada: portada, un capítulo, el certificado.
  const muestra = [
    path.join(SITE, 'certificado', 'index.html'),
    path.join(SITE, 'capitulos', '01-introduccion', 'index.html'),
    path.join(SITE, 'apoya', 'index.html'),
  ].filter((p) => fs.existsSync(p));

  for (const ruta of muestra) {
    const { window, erroresJs } = monta(ruta);
    const boton = window.document.querySelector('.share-btn--copy');
    if (!boton) {
      comprueba(`Hay botón en ${path.relative(SITE, ruta)}`, false, 'no se encuentra');
      continue;
    }

    let copiado = null;
    window.navigator.clipboard = {
      writeText: (texto) => {
        copiado = texto;
        return Promise.resolve();
      },
    };
    window.isSecureContext = true;

    // Reenganchar: el script ya se evaluó antes de existir navigator.clipboard,
    // así que volvemos a lanzarlo, que es lo que haría una navegación nueva.
    montaScriptsDeCopia(window, ruta);

    boton.dispatchEvent(new window.MouseEvent('click', { bubbles: true, cancelable: true }));
    await espera(40);

    const nombre = path.relative(SITE, ruta);
    comprueba(`Copia el enlace en ${nombre}`, copiado !== null, 'el clic no copió nada');
    comprueba(
      `Confirma al usuario en ${nombre}`,
      /copiado/i.test(boton.textContent),
      `el botón sigue diciendo «${boton.textContent.trim()}»`
    );
    comprueba(`No lanza errores JS en ${nombre}`, erroresJs.length === 0, erroresJs.join(' | '));
  }
}

/** Reevalúa los scripts que tocan el portapapeles en una ventana ya montada. */
function montaScriptsDeCopia(window, rutaHtml) {
  for (const script of window.document.querySelectorAll('script[src]')) {
    const src = script.getAttribute('src') || '';
    if (!/copiar-enlace/.test(src) && !/share\.js/.test(src)) continue;
    const destino = ficheroDelScript(rutaHtml, src);
    if (fs.existsSync(destino)) window.eval(fs.readFileSync(destino, 'utf8'));
  }
}

/* ══════════════════════════════════════════════════════════════════════════
   2. Quiz: arranca al cargar y no revela la respuesta en el HTML
   ══════════════════════════════════════════════════════════════════════════ */
nuevaSeccion('2. Quiz');

{
  const capitulos = paginas().filter((p) => p.includes('/capitulos/'));
  let probados = 0;

  for (const ruta of capitulos) {
    const html = fs.readFileSync(ruta, 'utf8');
    if (!html.includes('quiz-question')) continue;
    probados += 1;

    comprueba(
      `Sin data-answer en ${path.basename(path.dirname(ruta))}`,
      !html.includes('data-answer'),
      'la respuesta correcta está escrita en el HTML'
    );

    // Arranque: se pulsa la primera opción y algo tiene que pasar.
    const { window, erroresJs } = monta(ruta);
    const pregunta = window.document.querySelector('.quiz-question');
    const opciones = pregunta ? [...pregunta.querySelectorAll('.quiz-option')] : [];
    if (!opciones.length) {
      comprueba(`Tiene opciones ${path.basename(path.dirname(ruta))}`, false);
      continue;
    }
    opciones[0].dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    await espera(0);
    const respondidas = pregunta.classList.contains('answered');
    comprueba(
      `Responde al primer clic en ${path.basename(path.dirname(ruta))}`,
      respondidas,
      'el quiz no se inicializó (¿document$ sin pasada inmediata?)'
    );
    comprueba(
      `Marca la correcta en ${path.basename(path.dirname(ruta))}`,
      Boolean(pregunta.querySelector('.quiz-option.is-correct')),
      'ninguna opción quedó marcada como correcta'
    );
    comprueba(
      `No lanza errores JS en ${path.basename(path.dirname(ruta))}`,
      erroresJs.length === 0,
      erroresJs.join(' | ')
    );
  }
  comprueba('Hay capítulos con quiz', probados > 30, `sólo ${probados}`);
}

/* ══════════════════════════════════════════════════════════════════════════
   3. Filtros de la galería de proyectos: pulsar esconde, no «no pasa nada»
   ══════════════════════════════════════════════════════════════════════════ */
nuevaSeccion('3. Filtros de la galería de proyectos');

{
  const ruta = path.join(SITE, 'proyectos-lectores', 'index.html');
  if (!fs.existsSync(ruta)) {
    comprueba('Existe la página de proyectos', false);
  } else {
    const { window, erroresJs } = monta(ruta);
    const botones = [...window.document.querySelectorAll('.proyecto-filtro[data-nivel]')];
    const tarjetas = [...window.document.querySelectorAll('.proyecto-card')];
    comprueba('Hay filtros en la página', botones.length >= 2, `${botones.length} botones`);
    comprueba('Hay tarjetas que filtrar', tarjetas.length > 0, `${tarjetas.length} tarjetas`);

    const visibles = () => tarjetas.filter((c) => !c.hidden).length;
    const todos = botones.find((b) => b.getAttribute('data-nivel') === 'todos');

    // El nivel se deduce del texto de la tarjeta, igual que en el script real.
    const niveles = tarjetas.map((c) =>
      (c.querySelector('.proyecto-card__nivel')?.textContent || '')
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '')
        .toLowerCase()
        .replace(/[^a-z]/g, '')
    );
    // Un filtro que tenga al menos una tarjeta detrás: así «esconde el resto»
    // significa algo de verdad.
    const elegido = botones.find(
      (b) =>
        b.getAttribute('data-nivel') !== 'todos' && niveles.includes(b.getAttribute('data-nivel'))
    );

    if (!todos || !elegido) {
      comprueba(
        'Hay un filtro con tarjetas detrás',
        false,
        'todos los botones filtran a vacío: se pulsan y desaparece la galería'
      );
    } else {
      elegido.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
      comprueba(
        'Filtrar por un nivel esconde el resto',
        visibles() > 0 && visibles() < tarjetas.length,
        `siguen visibles ${visibles()} de ${tarjetas.length}`
      );
      comprueba(
        'El filtro pulsado queda marcado',
        elegido.classList.contains('is-active') && elegido.getAttribute('aria-pressed') === 'true',
        'sin .is-active o sin aria-pressed=true'
      );
      comprueba(
        'Se anuncia cuántos quedan',
        /proyecto/i.test(window.document.getElementById('proyectos-filtro-aviso')?.textContent || ''),
        'el aviso sigue vacío: el filtro esconde sin decirlo'
      );

      todos.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
      comprueba(
        '«Todos» vuelve a enseñarlas todas',
        visibles() === tarjetas.length,
        `visibles ${visibles()} de ${tarjetas.length}`
      );
    }
    comprueba('Filtrar no lanza errores JS', erroresJs.length === 0, erroresJs.join(' | '));
  }
}

/* ══════════════════════════════════════════════════════════════════════════
   4. Consentimiento de analítica: Google no carga hasta que se acepta
   ══════════════════════════════════════════════════════════════════════════ */
nuevaSeccion('4. Consentimiento de analítica');

{
  const ruta = path.join(SITE, 'index.html');
  const scriptsDeGoogle = (w) =>
    [...w.document.querySelectorAll('script[src]')].filter((s) =>
      (s.getAttribute('src') || '').includes('googletagmanager')
    ).length;

  // 4a. En el HTML construido: nada inyectado por Material.
  const html = fs.readFileSync(ruta, 'utf8');
  comprueba(
    'El HTML no trae el script de Google inyectado',
    !/googletagmanager/.test(html),
    'Material lo está inyectando antes de preguntar: revisa analytics.provider'
  );

  const { window } = monta(ruta);
  const banner = window.document.getElementById('cookieBanner');
  const aceptar = window.document.getElementById('acceptCookies');
  const rechazar = window.document.getElementById('rejectCookies');

  comprueba('El aviso tiene «Aceptar» y «Rechazar»', Boolean(aceptar && rechazar));
  if (aceptar && rechazar) {
    comprueba(
      'Al llegar no se ha cargado Google',
      scriptsDeGoogle(window) === 0,
      'se carga analítica antes de que el lector diga nada'
    );
    comprueba('El aviso se ve', banner.classList.contains('cookie-banner--visible'));

    // 4b. Rechazar: ni carga ni se le vuelve a preguntar.
    rechazar.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    comprueba(
      'Rechazar no carga Google',
      scriptsDeGoogle(window) === 0,
      'rechazar tiene que dejar el sitio sin analítica'
    );
    comprueba(
      'Rechazar cierra el aviso',
      !banner.classList.contains('cookie-banner--visible')
    );

    // 4c. Aceptar (en una página limpia): carga una sola vez.
    const limpia = monta(ruta);
    limpia.window.document
      .getElementById('acceptCookies')
      .dispatchEvent(new limpia.window.MouseEvent('click', { bubbles: true }));
    comprueba(
      'Aceptar carga Google una vez',
      scriptsDeGoogle(limpia.window) === 1,
      `se han cargado ${scriptsDeGoogle(limpia.window)} scripts`
    );
  }
}

/* ══════════════════════════════════════════════════════════════════════════
   5. Los scripts del sitio no revientan al cargar
   ══════════════════════════════════════════════════════════════════════════ */
nuevaSeccion('5. Errores de JavaScript al cargar');

{
  // Un error de sintaxis o una excepción al evaluar deja una función muerta
  // sin que salte ningún test de HTML. Se prueban las páginas que cargan más
  // scripts distintos.
  const candidatas = [
    path.join(SITE, 'index.html'),
    path.join(SITE, 'logros', 'index.html'),
    path.join(SITE, 'certificado', 'index.html'),
    path.join(SITE, 'playground', 'index.html'),
    path.join(SITE, 'ejercicios-playground', 'index.html'),
  ].filter((p) => fs.existsSync(p));

  for (const ruta of candidatas) {
    const { window, erroresJs } = monta(ruta);
    // Los scripts pueden quejarse de APIs que jsdom no tiene (canvas, audio).
    // Filtramos sólo lo que indica un fallo real del propio guion.
    const propios = erroresJs.filter(
      (e) => !/not implemented|Cannot read properties of null \(reading 'getContext'\)/i.test(e)
    );
    comprueba(
      `Carga limpia en ${path.relative(SITE, ruta)}`,
      propios.length === 0,
      propios.join(' | ')
    );
    void window;
  }
}

/* ══════════════════════════════════════════════════════════════════════════
   6. Ganchos sin nadie que los use
   ══════════════════════════════════════════════════════════════════════════ */

/**
 * Registro de los `data-*` propios del sitio.
 *
 * Antes esto era una heurística abierta («¿algún .js menciona el atributo?») y
 * daba más ruido que señal: marcaba como muertos media docena de atributos que
 * sí se usan, sólo que no desde un .js (selectores CSS, el bundle de Material,
 * un guion dentro de un .md). Un test que grita cuando todo va bien se acaba
 * ignorando, y entonces no protege de nada.
 *
 * Ahora la lista es cerrada y cada entrada dice quién lo lee o por qué no hace
 * falta. Un `data-*` nuevo que no esté aquí hace fallar la suite: así una
 * próxima «pantalla que no hace nada» no pasa desapercibida.
 */
const GANCHOS = {
  'data-copy-url': { lee: 'copiar-enlace.js' },
  'data-correct': { lee: 'quiz.js' },
  'data-opt': { lee: 'quiz.js' },
  'data-logro': { lee: 'logros.js' },
  'data-nivel': { lee: 'filtros-proyectos.js' },
  'data-quiz': { inerte: 'identifica cada quiz para depuración; quiz.js selecciona por clase .quiz' },
  'data-run': { lee: 'playground.js' },
  'data-output': { lee: 'playground.js' },
  'data-milestone': { lee: 'custom.css', nota: 'posición de los hitos del anillo, por selector' },
  'data-tabs': { tercero: 'bundle de Material (pestañas)' },
  'data-theme': { tercero: 'comentarios de Material', lee: 'comments.html' },
  'data-state': { tercero: 'Material, para sus pestañas' },
  'data-slide': { inerte: 'el guion de presentacion.html navega por la clase .slide' },
  'data-estado': { inerte: 'logros.js busca .logro-card__estado por clase; el atributo documenta el estado' },
  'data-ejercicio': { inerte: 'marca el ejercicio para lectores y depuración; nadie lo lee por diseño' },
};

/** Atributos que inyecta una dependencia al construir el sitio, no este repo. */
const AJENOS = new Set([
  'data-width',
  'data-height',
  'data-type',
  'data-title',
  'data-desc-position',
  'data-toc-depth',
  // El botón de copiar de los bloques de código: lo pinta y lo atiende el
  // bundle de Material (`data-clipboard` y sus estados `data-attached` /
  // `data-loaded`). El nuestro es `data-copy-url`, en la sección 1.
  'data-clipboard',
  'data-clipboard-text',
  'data-attached',
  'data-loaded',
  // Ejemplos de código que muestran atributos `data-*` de verdad, no los usan.
  'data-lang',
]);

nuevaSeccion('6. Ganchos de datos sin nadie que los escuche');

{
  // Todo lo que puede leer un atributo: JS, CSS, plantillas e incluso el guion
  // escrito dentro de un .md, que es donde vive el de la presentación.
  const fuentes = [];
  const dirs = [
    path.join(RAIZ, 'docs', 'javascripts'),
    path.join(RAIZ, 'docs', 'assets', 'js'),
    path.join(RAIZ, 'docs', 'assets', 'css'),
    path.join(RAIZ, 'overrides'),
  ];
  for (const dir of dirs) {
    if (!fs.existsSync(dir)) continue;
    for (const f of fs.readdirSync(dir)) {
      if (/\.(js|html|css)$/.test(f)) {
        fuentes.push({ nombre: f, texto: fs.readFileSync(path.join(dir, f), 'utf8') });
      }
    }
  }
  for (const f of fs.readdirSync(path.join(RAIZ, 'docs'))) {
    if (!/\.(md|html)$/.test(f)) continue;
    const texto = fs.readFileSync(path.join(RAIZ, 'docs', f), 'utf8');
    if (/<script|<style/.test(texto)) fuentes.push({ nombre: f, texto });
  }

  // Sólo miramos los del proyecto. Los `data-md-*` son de Material y los
  // `data-width`/`data-title`/`data-type` los pone el plugin de lightbox en
  // tiempo de construcción: ni son nuestros ni los pinta nuestro CSS.
  const html = paginas().map((q) => fs.readFileSync(q, 'utf8')).join('\n');
  const presentes = new Set();
  for (const m of html.matchAll(/\b(data-[a-z][a-z-]{2,})\s*=/g)) presentes.add(m[1]);

  for (const atributo of [...presentes].sort()) {
    if (/^data-md-/.test(atributo)) continue;
    if (AJENOS.has(atributo)) continue;

    const ficha = GANCHOS[atributo];
    if (!ficha) {
      comprueba(
        `«${atributo}» está registrado`,
        false,
        'aparece en el HTML y nadie lo ha declarado: revisa si tiene quien lo lea ' +
          'o añádelo a GANCHOS con su motivo'
      );
      continue;
    }
    if (ficha.tercero) {
      comprueba(`«${atributo}» es de un tercero`, true, ficha.tercero);
      continue;
    }
    if (ficha.inerte) {
      comprueba(`«${atributo}» no necesita quien lo lea`, true, ficha.inerte);
      continue;
    }
    const lectores = fuentes.filter((f) => f.texto.includes(atributo)).map((f) => f.nombre);
    comprueba(
      `«${atributo}» lo lee ${ficha.lee}`,
      lectores.includes(ficha.lee),
      lectores.length ? `lo leen: ${lectores.join(', ')}` : 'ningún fichero lo menciona'
    );
  }

  // Al revés: fichas de ganchos que ya no están en el HTML. Si se retiró la
  // funcionalidad, la ficha debe irse con ella.
  for (const [atributo, ficha] of Object.entries(GANCHOS)) {
    if (ficha.tercero || ficha.inerte) continue;
    comprueba(
      `«${atributo}» sigue en el HTML`,
      presentes.has(atributo),
      'un script lo busca y ya no hay nada que lo use: código muerto'
    );
  }
}

/* ══════════════════════════════════════════════════════════════════════════
   Paleta de comandos: el texto de navegación se inserta como texto, no HTML
   ══════════════════════════════════════════════════════════════════════════ */
nuevaSeccion('Paleta de comandos');

{
  const dom = new JSDOM('<!doctype html><body></body>', {
    runScripts: 'outside-only',
    url: 'https://libro.urukais.com/',
  });
  const { window } = dom;
  const link = window.document.createElement('a');
  link.className = 'md-nav__link';
  link.href = '/capitulos/prueba/';
  const etiquetaHostil = 'Capítulo <img src=x onerror="alert(1)">';
  link.textContent = etiquetaHostil;
  window.document.body.appendChild(link);
  window.document$ = { subscribe: (callback) => callback(window.document) };

  try {
    window.eval(fs.readFileSync(path.join(RAIZ, 'docs', 'javascripts', 'command-palette.js'), 'utf8'));
    const lista = window.document.querySelector('.command-list');
    comprueba(
      'La etiqueta de navegación se trata como texto',
      Boolean(lista) && !lista.querySelector('img') && lista.textContent.includes(etiquetaHostil),
      'el título de navegación se convirtió en markup activo'
    );
  } catch (error) {
    comprueba('La paleta tolera etiquetas de navegación', false, error.message);
  }
  dom.window.close();
}

/* ══════════════════════════════════════════════════════════════════════════
   Vídeos: reproducción bajo demanda y cierre de la ventana
   ══════════════════════════════════════════════════════════════════════════ */
nuevaSeccion('Agenda: listas y calendario');
{
  const { window, erroresJs } = monta(path.join(SITE, 'agenda', 'index.html'), {
    preparar(w) {
      const FechaReal = w.Date;
      w.Date = class extends FechaReal {
        constructor(...args) { super(...(args.length ? args : [2026, 11, 15, 12])); }
        static now() { return new FechaReal(2026, 11, 15, 12).getTime(); }
      };
      w.localStorage.setItem('mis_eventos_urukais', JSON.stringify([{ id: 'user_1', title: 'Recordatorio personal', start: '2026-12-16' }]));
      w.calendariosDePrueba = [];
      w.FullCalendar = { Calendar: class {
        constructor(elemento, config) { this.config = config; w.calendariosDePrueba.push(config); }
        render() {}
        getEvents() { return []; }
        addEvent() {}
      } };
    },
  });
  const doc = window.document;
  const proximos = doc.querySelector('#agenda-proximos');
  const pasados = doc.querySelector('#agenda-pasados');
  const calendario = doc.querySelector('#agenda-calendario');
  comprueba('Las fechas heredadas no verificadas no se publican', proximos.textContent.includes('No hay eventos confirmados') && pasados.textContent.includes('No hay eventos anteriores confirmados'));
  comprueba('Los recordatorios personales permanecen en el calendario', window.calendariosDePrueba[0].events.length === 1 && window.calendariosDePrueba[0].events[0].id === 'user_1');
  window.URUKAIS_AGENDA_EVENTOS = [
    { title: 'Futuro', date: '2026-12-20', confirmado: true },
    { title: 'Hoy', date: '2026-12-15', confirmado: true },
    { title: 'Pasado', date: '2026-12-14', confirmado: true },
    { title: 'Sin verificar', date: '2026-12-18', confirmado: false },
    { title: 'Fecha imposible', date: '2026-02-30', confirmado: true },
    { title: '<img src=x onerror=alert(1)>', date: '2026-12-21', confirmado: true },
  ];
  delete calendario.dataset.init;
  window.document$.next(doc);
  const titulares = [...proximos.querySelectorAll('strong')].map((el) => el.textContent);
  const titulosPasados = [...pasados.querySelectorAll('strong')].map((el) => el.textContent);
  const config = window.calendariosDePrueba.at(-1);
  comprueba('Hoy y los eventos futuros aparecen ordenados', titulares.join('|') === 'Hoy|Futuro|<img src=x onerror=alert(1)>');
  comprueba('Los anteriores se separan de los próximos', titulosPasados.join('|') === 'Pasado');
  comprueba('No se publican fechas inválidas ni eventos sin confirmar', !doc.querySelector('#agenda-proximos').textContent.includes('Sin verificar') && !config.events.some((e) => e.title === 'Fecha imposible'));
  comprueba('El calendario y las listas usan los mismos eventos oficiales', config.events.filter((e) => e.confirmado === true).length === 4 && config.events.some((e) => e.id === 'user_1'));
  comprueba('Los títulos se insertan como texto, no como HTML', !proximos.querySelector('img') && proximos.textContent.includes('<img src=x onerror=alert(1)>'));
  window.document$.next(doc);
  comprueba('Reinicializar no duplica las listas', proximos.querySelectorAll('li').length === 3 && pasados.querySelectorAll('li').length === 1);
  comprueba('La agenda carga sin errores JS', erroresJs.length === 0, erroresJs.join('; '));
  window.close();
}

nuevaSeccion('Acceso a vídeos desde el menú');
{
  const { window, erroresJs } = monta(path.join(SITE, 'index.html'));
  const doc = window.document;
  const trigger = doc.querySelector('.uru-menu-trigger');
  const menu = doc.querySelector('#uruProjectMenu');
  const enlace = [...menu.querySelectorAll('.uru-pm__link')].find((a) => a.href.endsWith('/videos/'));
  comprueba('El menú ofrece un acceso a los vídeos', Boolean(trigger && enlace));
  if (trigger && enlace) {
    trigger.click();
    comprueba('El menú se abre', menu.classList.contains('is-open') && menu.getAttribute('aria-hidden') === 'false');
    enlace.addEventListener('click', (e) => e.preventDefault());
    enlace.click();
    comprueba('El menú se cierra al elegir vídeos', !menu.classList.contains('is-open') && menu.getAttribute('aria-hidden') === 'true' && trigger.getAttribute('aria-expanded') === 'false');
  }
  comprueba('El menú no produce errores JS', erroresJs.length === 0, erroresJs.join('; '));
  window.close();
}

nuevaSeccion('Vídeos de YouTube');
{
  const { dom, window, erroresJs } = monta(path.join(SITE, 'videos', 'index.html'), {
    preparar(w) {
      // jsdom todavía no implementa el diálogo modal del navegador.
      w.HTMLDialogElement.prototype.showModal = function () { this.setAttribute('open', ''); };
      w.HTMLDialogElement.prototype.close = function () {
        this.removeAttribute('open');
        this.dispatchEvent(new w.Event('close'));
      };
    },
  });
  const doc = window.document;
  const tarjeta = doc.querySelector('.video-tarjeta');
  const dialogo = doc.querySelector('#videos-dialogo');
  const entrada = doc.querySelector('#videos-url');
  const formulario = doc.querySelector('#videos-formulario');
  const reproductor = doc.querySelector('#videos-reproductor');
  const error = doc.querySelector('#videos-error');
  comprueba('La página no carga YouTube antes de pulsar', !reproductor.querySelector('iframe'));
  comprueba('La sección permite pegar enlaces', !doc.querySelector('#videos-enlace').hidden);
  window.document$.next(doc); // La navegación instantánea no duplica los listeners.
  tarjeta.click();
  let marco = reproductor.querySelector('iframe');
  comprueba('La tarjeta abre el diálogo con el vídeo correcto', dialogo.hasAttribute('open') && marco?.src === 'https://www.youtube-nocookie.com/embed/kN1XP-Bef7w');
  comprueba('El iframe tiene título accesible y opción de abrir el original', Boolean(marco?.title) && doc.querySelector('#videos-original').href === tarjeta.href);
  doc.querySelector('#videos-cerrar').click();
  comprueba('Cerrar detiene el vídeo y devuelve el foco', !dialogo.hasAttribute('open') && !reproductor.querySelector('iframe') && doc.activeElement === tarjeta);
  entrada.value = 'https://youtube.com.ejemplo.com/watch?v=kN1XP-Bef7w';
  formulario.dispatchEvent(new window.Event('submit', { bubbles: true, cancelable: true }));
  comprueba('Un dominio ajeno se rechaza sin abrir el diálogo', !dialogo.hasAttribute('open') && Boolean(error.textContent) && entrada.getAttribute('aria-invalid') === 'true');
  entrada.value = 'https://youtu.be/1glVfFxj8a4?t=20';
  formulario.dispatchEvent(new window.Event('submit', { bubbles: true, cancelable: true }));
  marco = reproductor.querySelector('iframe');
  comprueba('Un enlace corto válido se reproduce en modo de privacidad', dialogo.hasAttribute('open') && marco?.src === 'https://www.youtube-nocookie.com/embed/1glVfFxj8a4' && !error.textContent);
  dialogo.close();
  comprueba('El formulario recupera el foco al cerrar', doc.activeElement === entrada);
  comprueba('La página de vídeos no produce errores JS', erroresJs.length === 0, erroresJs.join('; '));
  window.close();
}

nuevaSeccion('Vídeos relacionados en capítulos');
for (const [capitulo, id] of [
  ['02-html-basico', 'kN1XP-Bef7w'],
  ['03-css-basico', 'kIkWatH_ZxU'],
  ['04-javascript', '1glVfFxj8a4'],
]) {
  const { window, erroresJs } = monta(path.join(SITE, 'capitulos', capitulo, 'index.html'), {
    preparar(w) {
      w.HTMLDialogElement.prototype.showModal = function () { this.setAttribute('open', ''); };
      w.HTMLDialogElement.prototype.close = function () {
        this.removeAttribute('open');
        this.dispatchEvent(new w.Event('close'));
      };
    },
  });
  const doc = window.document;
  const enlace = doc.querySelector('a.video-capitulo');
  const dialogo = doc.querySelector('#videos-dialogo');
  comprueba(`${capitulo}: enlace directo y sin iframe previo`, Boolean(enlace && enlace.href.endsWith('v=' + id) && dialogo && !dialogo.querySelector('iframe')));
  if (enlace && dialogo) {
    window.document$.next(doc);
    enlace.click();
    const marco = dialogo.querySelector('iframe');
    comprueba(`${capitulo}: abre el vídeo correspondiente`, dialogo.hasAttribute('open') && marco?.src === 'https://www.youtube-nocookie.com/embed/' + id);
    doc.querySelector('#videos-cerrar').click();
    comprueba(`${capitulo}: cierra, detiene y devuelve el foco`, !dialogo.querySelector('iframe') && doc.activeElement === enlace);
  }
  comprueba(`${capitulo}: sin errores JS`, erroresJs.length === 0, erroresJs.join('; '));
  window.close();
}

nuevaSeccion('Retos: pistas y soluciones ejecutables');
for (let numero = 1; numero <= 5; numero++) {
  const pagina = new JSDOM(fs.readFileSync(path.join(SITE, 'retos', `reto-${numero}`, 'index.html'), 'utf8'));
  const doc = pagina.window.document;
  const detalles = [...doc.querySelectorAll('details')];
  const pistas = detalles.filter((d) => d.querySelector('summary')?.textContent.includes('Pista'));
  const solucion = detalles.find((d) => d.querySelector('summary')?.textContent.includes('Solución'));
  const html = doc.querySelector('.playground-ejercicio textarea[data-lang="html"]')?.value;
  const codigo = solucion?.querySelector('pre code')?.textContent;
  comprueba(`Reto ${numero}: tres pistas cerradas antes de la solución`, Boolean(solucion) && pistas.length === 3 && pistas.every((p) => !p.open && (p.compareDocumentPosition(solucion) & pagina.window.Node.DOCUMENT_POSITION_FOLLOWING)) && !solucion.open);
  comprueba(`Reto ${numero}: solución y editor disponibles`, Boolean(html && codigo));
  if (!html || !codigo) { pagina.window.close(); continue; }
  const ejecucion = new JSDOM(html, { url: 'https://prueba.example/', runScripts: 'outside-only', pretendToBeVisual: true });
  const w = ejecucion.window;
  const d = w.document;
  let alerta = '';
  w.alert = (mensaje) => { alerta = mensaje; };
  w.HTMLDialogElement.prototype.showModal = function () { this.setAttribute('open', ''); };
  w.HTMLDialogElement.prototype.close = function () { this.removeAttribute('open'); this.dispatchEvent(new w.Event('close')); };
  try {
    w.eval(codigo);
    if (numero === 1) {
      d.querySelector('#camaleon').click(); d.querySelector('#camaleon').click();
      comprueba('Reto 1: cuenta las pulsaciones', d.querySelector('#contador').textContent.includes('2'));
    } else if (numero === 2) {
      d.querySelector('#tema').click();
      comprueba('Reto 2: alterna tema y estado accesible', d.body.classList.contains('dark') && d.querySelector('#tema').getAttribute('aria-pressed') === 'true');
    } else if (numero === 3) {
      d.querySelector('#menos').click(); d.querySelector('#mas').click();
      comprueba('Reto 3: respeta el mínimo y guarda el valor', d.querySelector('#numero').textContent === '1' && w.localStorage.getItem('reto-contador') === '1');
      d.querySelector('#reset').click();
      comprueba('Reto 3: reinicia y guarda cero', d.querySelector('#numero').textContent === '0' && w.localStorage.getItem('reto-contador') === '0');
      const aislado = new JSDOM(html, { url: 'https://prueba.example/', runScripts: 'outside-only' });
      Object.defineProperty(aislado.window, 'localStorage', { get() { throw new Error('Sin almacenamiento'); } });
      aislado.window.eval(codigo);
      aislado.window.document.querySelector('#mas').click();
      comprueba('Reto 3: funciona sin almacenamiento en el iframe aislado', aislado.window.document.querySelector('#numero').textContent === '1' && aislado.window.document.querySelector('#estado-guardado').textContent.includes('Sin almacenamiento'));
      aislado.window.close();
    } else if (numero === 4) {
      const miniaturas = [...d.querySelectorAll('.galeria img')];
      // srcdoc hereda la URL base de la página que lo contiene, también bajo
      // un subdirectorio de despliegue; su origen sigue siendo opaco.
      const base = 'https://prueba.example/libro/retos/reto-4/';
      const validas = miniaturas.length === 6 && miniaturas.every((img) => {
        const url = new URL(img.getAttribute('src'), base);
        const prefijo = '/libro/';
        return url.origin === 'https://prueba.example' && url.pathname.startsWith(prefijo + 'img/') &&
          fs.existsSync(path.join(SITE, url.pathname.slice(prefijo.length))) && img.alt.startsWith('Ilustración');
      });
      comprueba('Reto 4: ilustraciones locales y rutas válidas bajo un subdirectorio', validas);
      const imagen = d.querySelector('.galeria img');
      imagen.dispatchEvent(new w.KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }));
      const dialogo = d.querySelector('dialog');
      comprueba('Reto 4: abre la imagen con teclado', dialogo?.hasAttribute('open') && dialogo.querySelector('img').src === imagen.src);
      dialogo.querySelector('button').click();
      comprueba('Reto 4: cierra y devuelve el foco', !dialogo.hasAttribute('open') && d.activeElement === imagen);
    } else if (numero === 5) {
      const form = d.querySelector('#registro');
      const enviar = () => form.dispatchEvent(new w.Event('submit', { bubbles: true, cancelable: true }));
      enviar();
      comprueba('Reto 5: muestra todos los errores al enviar vacío', ['email', 'password', 'confirmar'].every((id) => d.querySelector('#' + id).getAttribute('aria-invalid') === 'true') && !alerta);
      d.querySelector('#email').value = 'hola@example.com';
      d.querySelector('#password').value = '12345678';
      d.querySelector('#confirmar').value = 'otra-clave';
      enviar();
      comprueba('Reto 5: rechaza contraseñas diferentes', d.querySelector('#confirmar-error').textContent.includes('no coinciden') && !alerta);
      d.querySelector('#confirmar').value = '12345678';
      enviar();
      comprueba('Reto 5: acepta datos válidos sin enviarlos', alerta.includes('no se ha enviado') && d.querySelector('#confirmar').getAttribute('aria-invalid') === 'false');
    }
  } catch (error) {
    comprueba(`Reto ${numero}: la solución se ejecuta`, false, error.message);
  }
  w.close();
  pagina.window.close();
}

/* ── Ejemplos ejecutables de formularios y accesibilidad ────────────────── */
nuevaSeccion('Ejemplos de formularios y accesibilidad');
{
  const obtenerBloque = (documento, contiene) => [...documento.querySelectorAll('pre code')]
    .map((bloque) => bloque.textContent).find((texto) => texto.includes(contiene));
  const leerCapitulo = (nombre) => new JSDOM(
    fs.readFileSync(path.join(SITE, 'capitulos', nombre, 'index.html'), 'utf8')
  );
  const pagina = leerCapitulo('06-formularios');
  const codigo = obtenerBloque(pagina.window.document, 'function actualizarMensaje()');
  comprueba('Formulario: existe el ejemplo de mensaje personalizado', Boolean(codigo));
  if (codigo) {
    const ejemplo = new JSDOM('<form><input id="email" type="email" required></form>', { runScripts: 'outside-only' });
    try {
      ejemplo.window.eval(codigo);
      const campo = ejemplo.window.document.querySelector('#email');
      campo.checkValidity();
      comprueba('Formulario: detecta un correo vacío', campo.validity.customError && campo.validationMessage.includes('Introduce'));
      campo.value = 'invalido';
      campo.dispatchEvent(new ejemplo.window.Event('input'));
      comprueba('Formulario: detecta un formato incorrecto', campo.validity.customError && campo.validationMessage.includes('formato'));
      campo.value = 'hola@example.com';
      campo.dispatchEvent(new ejemplo.window.Event('input'));
      comprueba('Formulario: limpia el error al corregir', campo.checkValidity() && !campo.validity.customError);
    } catch (error) {
      comprueba('Formulario: se ejecuta el ejemplo', false, error.message);
    } finally { ejemplo.window.close(); }
  }
  pagina.window.close();

  const paginaA11y = leerCapitulo('14-accesibilidad');
  const html = obtenerBloque(paginaA11y.window.document, '<form id="contact-form">');
  const js = obtenerBloque(paginaA11y.window.document, "const form = document.getElementById('contact-form')");
  comprueba('Accesibilidad: están el formulario y su ejemplo', Boolean(html && js));
  if (html && js) {
    const ejemplo = new JSDOM(html, { runScripts: 'outside-only', pretendToBeVisual: true });
    try {
      const w = ejemplo.window;
      const d = w.document;
      const form = d.querySelector('#contact-form');
      comprueba('Accesibilidad: validación nativa disponible sin JavaScript', !form.noValidate);
      w.eval(js);
      const enviar = () => form.dispatchEvent(new w.Event('submit', { bubbles: true, cancelable: true }));
      const nombre = d.querySelector('#name');
      const correo = d.querySelector('#email');
      enviar();
      comprueba('Accesibilidad: errores y foco en el primer campo', nombre.getAttribute('aria-invalid') === 'true' && correo.getAttribute('aria-invalid') === 'true' && d.activeElement === nombre);
      nombre.value = 'Ana'; nombre.dispatchEvent(new w.Event('input'));
      correo.value = 'ana@example.com'; correo.dispatchEvent(new w.Event('input'));
      comprueba('Accesibilidad: elimina los errores corregidos', !nombre.hasAttribute('aria-invalid') && !correo.hasAttribute('aria-invalid') && !d.querySelector('#name-error').textContent && !d.querySelector('#email-error').textContent);
      enviar();
      comprueba('Accesibilidad: informa de que no se envían datos', d.querySelector('#contact-status').textContent.includes('no envía'));
    } catch (error) {
      comprueba('Accesibilidad: se ejecuta el ejemplo', false, error.message);
    } finally { ejemplo.window.close(); }
  }
  paginaA11y.window.close();
}

/* ══════════════════════════════════════════════════════════════════════════
   Resumen
   ══════════════════════════════════════════════════════════════════════════ */

const fallos = resultados.filter((r) => !r.ok);
const total = resultados.length;

if (!VERBOSO) {
  const porGrupo = new Map();
  for (const r of resultados) {
    const g = porGrupo.get(r.grupo) || { ok: 0, mal: 0 };
    r.ok ? g.ok++ : g.mal++;
    porGrupo.set(r.grupo, g);
  }
  for (const [g, { ok, mal }] of porGrupo) {
    console.log(`${mal ? '✗' : '✓'} ${g}: ${ok} correctas, ${mal} fallidas`);
  }
}

console.log(`\n${fallos.length ? '✗' : '✓'} ${total - fallos.length}/${total} comprobaciones`);

if (fallos.length) {
  console.log(`\n${fallos.length} fallo(s):`);
  for (const f of fallos) console.log(`  · [${f.grupo}] ${f.nombre}${f.detalle ? ` — ${f.detalle}` : ''}`);
  process.exit(1);
}
