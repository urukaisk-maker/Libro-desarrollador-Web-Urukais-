/**
 * progreso.js — la ÚNICA fuente de verdad del progreso del lector.
 *
 * Antes había dos sistemas que no se hablaban:
 *   - custom.js escribía rutas ('/capitulos/08-apis/') en 'completed_chapters'
 *   - logros.js y certificado.js leían números (1..38) de 'urukais_cap_completados'
 * Resultado: marcabas un capítulo y el dashboard seguía a 0.
 *
 * Además se regalaba progreso: logros.js marcaba el capítulo, el ejercicio y el
 * reto como completados SOLO por visitarlos. Eso vaciaba de sentido el
 * certificado, que exige 38/38.
 *
 * Este módulo centraliza lectura/escritura y no marca nada por su cuenta: solo
 * responde a un botón que pulsa la persona.
 *
 * Claves (se conservan los nombres históricos para no perder progreso):
 *   urukais_cap_completados        [1, 2, ...]       números de capítulo
 *   urukais_ejercicios_completados [1, 2, ...]
 *   urukais_retos_completados      [1, 2, ...]
 *   urukais_logros                 ['primer-paso', ...]
 */
(function () {
  'use strict';

  var KEY_CAPITULOS = 'urukais_cap_completados';
  var KEY_EJERCICIOS = 'urukais_ejercicios_completados';
  var KEY_RETOS = 'urukais_retos_completados';
  var CLAVE_VIEJA = 'completed_chapters'; // formato antiguo: rutas

  var TOTAL_CAPITULOS = 38;

  // ── utilidades ────────────────────────────────────────────

  function leer(clave) {
    try {
      var datos = JSON.parse(window.localStorage.getItem(clave));
      return Array.isArray(datos) ? datos : [];
    } catch (e) {
      return [];
    }
  }

  function guardar(clave, lista) {
    try {
      window.localStorage.setItem(clave, JSON.stringify(lista));
      return true;
    } catch (e) {
      return false; // modo privado o almacenamiento lleno
    }
  }

  /** Número de capítulo (1..38) a partir del pathname, o null. */
  function numeroDeCapitulo(path) {
    var m = String(path || '').match(/capitulos\/0?(\d+)/);
    return m && m[1] ? parseInt(m[1], 10) : null;
  }

  function numeroDeEjercicio(path) {
    var m = String(path || '').match(/ejercicios\/0?(\d+)/);
    return m && m[1] ? parseInt(m[1], 10) : null;
  }

  function numeroDeReto(path) {
    var m = String(path || '').match(/retos\/reto-?(\d+)/);
    return m && m[1] ? parseInt(m[1], 10) : null;
  }

  // ── migración del formato antiguo ─────────────────────────

  /**
   * Pasa 'completed_chapters' (rutas) a 'urukais_cap_completados' (números).
   * es-ES nunca tuvo progreso real, pero si alguien lo tiene, no se pierde.
   */
  function migrarFormatoAntiguo() {
    var viejas = leer(CLAVE_VIEJA);
    if (!viejas.length) return;

    var actuales = leer(KEY_CAPITULOS);
    var antes = actuales.length;

    viejas.forEach(function (ruta) {
      var n = numeroDeCapitulo(ruta);
      if (n && actuales.indexOf(n) === -1) actuales.push(n);
    });

    if (actuales.length > antes) {
      guardar(KEY_CAPITULOS, actuales);
    }
    // La clave vieja se borra: ya no la lee nadie y deja de confundir.
    try {
      window.localStorage.removeItem(CLAVE_VIEJA);
    } catch (e) {
      /* nada que hacer */
    }
  }

  // ── API pública ───────────────────────────────────────────

  function capitulos() {
    return leer(KEY_CAPITULOS).slice().sort(function (a, b) { return a - b; });
  }

  function ejercicios() {
    return leer(KEY_EJERCICIOS).slice().sort(function (a, b) { return a - b; });
  }

  function retos() {
    return leer(KEY_RETOS).slice().sort(function (a, b) { return a - b; });
  }

  function logros() {
    return leer('urukais_logros');
  }

  function estaCapitulo(n) {
    return leer(KEY_CAPITULOS).indexOf(parseInt(n, 10)) !== -1;
  }

  /**
   * Marca/desmarca y devuelve el estado resultante.
   * tipo: 'capitulo' | 'ejercicio' | 'reto'
   */
  function alternar(tipo, n) {
    n = parseInt(n, 10);
    if (!n) return false;

    var clave =
      tipo === 'ejercicio' ? KEY_EJERCICIOS :
      tipo === 'reto' ? KEY_RETOS :
      KEY_CAPITULOS;

    var lista = leer(clave);
    var i = lista.indexOf(n);
    var ahora;

    if (i === -1) {
      lista.push(n);
      ahora = true;
    } else {
      lista.splice(i, 1);
      ahora = false;
    }
    guardar(clave, lista);

    // Avisar al resto de la página (anillo, contadores) sin acoplar módulos.
    try {
      window.dispatchEvent(new CustomEvent('urukais:progreso', {
        detail: { tipo: tipo, numero: n, completado: ahora }
      }));
    } catch (e) {
      /* navegadores sin CustomEvent: el resto se actualiza igual al navegar */
    }
    return ahora;
  }

  // ── arranque ──────────────────────────────────────────────

  migrarFormatoAntiguo();

  window.Progreso = {
    TOTAL_CAPITULOS: TOTAL_CAPITULOS,
    capitulos: capitulos,
    ejercicios: ejercicios,
    retos: retos,
    logros: logros,
    estaCapitulo: estaCapitulo,
    numeroDeCapitulo: numeroDeCapitulo,
    numeroDeEjercicio: numeroDeEjercicio,
    numeroDeReto: numeroDeReto,
    alternar: alternar,
    leer: leer,
    guardar: guardar,
    CLAVES: {
      capitulos: KEY_CAPITULOS,
      ejercicios: KEY_EJERCICIOS,
      retos: KEY_RETOS
    }
  };
})();
