// Tests del Worker con el runner nativo de Node (sin dependencias).
//
//   cd workers/urukais-ai-proxy && npm test
//
// Se simulan `fetch` y los bindings de Cloudflare para comprobar el
// comportamiento de seguridad y de compatibilidad sin desplegar nada.

import { test } from 'node:test';
import assert from 'node:assert/strict';

import worker from '../src/index.js';

const ORIGIN = 'https://libro.urukais.com';

// --- Dobles de binding -----------------------------------------------------

function makeEnv(overrides = {}) {
  const calls = { ai: [], fetch: [] };
  const env = {
    ALLOWED_ORIGINS: `${ORIGIN},https://libro-urukais.pages.dev`,
    AI_MODEL: '@cf/meta/llama-test',
    AI: {
      async run(model, payload) {
        calls.ai.push({ model, payload });
        return { response: '  El código pinta un botón y escucha clics.  ' };
      },
    },
    __calls: calls,
    ...overrides,
  };
  return env;
}

function makeCtx() {
  const waiting = [];
  return {
    waitUntil: (p) => waiting.push(p),
    passThroughOnException: () => {},
    __waiting: waiting,
  };
}

function stubFetch(handler) {
  const original = globalThis.fetch;
  globalThis.fetch = async (input, init) => {
    const url = typeof input === 'string' ? input : input.url;
    return handler(url, init);
  };
  return () => {
    globalThis.fetch = original;
  };
}

function req(path, init = {}) {
  return new Request(`https://proxy.test${path}`, init);
}

const postJson = (path, body, headers = {}) =>
  req(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Origin: ORIGIN, ...headers },
    body: JSON.stringify(body),
  });

// --- CORS ------------------------------------------------------------------

test('CORS refleja solo orígenes permitidos', async () => {
  const env = makeEnv();
  const ok = await worker.fetch(req('/salud', { headers: { Origin: ORIGIN } }), env, makeCtx());
  assert.equal(ok.headers.get('Access-Control-Allow-Origin'), ORIGIN);

  const evil = await worker.fetch(req('/salud', { headers: { Origin: 'https://evil.example' } }), env, makeCtx());
  assert.notEqual(evil.headers.get('Access-Control-Allow-Origin'), 'https://evil.example');
  assert.equal(evil.headers.get('Vary'), 'Origin');
});

test('El preflight responde 204 con los métodos permitidos', async () => {
  const res = await worker.fetch(req('/ia', { method: 'OPTIONS', headers: { Origin: ORIGIN } }), makeEnv(), makeCtx());
  assert.equal(res.status, 204);
  assert.match(res.headers.get('Access-Control-Allow-Methods'), /POST/);
});

// --- /ia -------------------------------------------------------------------

test('/ia devuelve { respuesta } (contrato que usa el libro)', async () => {
  const env = makeEnv();
  const res = await worker.fetch(postJson('/ia', { code: 'console.log(1)', lang: 'javascript' }), env, makeCtx());
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.respuesta, 'El código pinta un botón y escucha clics.');
  assert.ok(body.modelo);
});

test('POST / se mantiene por compatibilidad con el cliente antiguo', async () => {
  const env = makeEnv();
  const res = await worker.fetch(postJson('/', { prompt: '¿Qué es el DOM?' }), env, makeCtx());
  assert.equal(res.status, 200);
  assert.equal((await res.json()).respuesta.length > 0, true);
});

test('El prompt del sistema lo pone el servidor y el código va delimitado', async () => {
  const env = makeEnv();
  await worker.fetch(postJson('/ia', { code: 'let x = 1;', lang: 'js' }), env, makeCtx());
  const [{ payload }] = env.__calls.ai;
  assert.equal(payload.messages[0].role, 'system');
  assert.match(payload.messages[0].content, /profesor de desarrollo web/i);
  assert.match(payload.messages[1].content, /let x = 1;/);
  assert.equal(payload.temperature, 0.6);
});

test('/ia rechaza cuerpo demasiado grande (413)', async () => {
  const env = makeEnv();
  const res = await worker.fetch(postJson('/ia', { code: 'x'.repeat(7000) }), env, makeCtx());
  assert.equal(res.status, 413);
  assert.equal((await res.json()).error, 'demasiado_largo');
});

test('/ia rechaza Content-Type que no sea JSON (415)', async () => {
  const res = await worker.fetch(
    req('/ia', { method: 'POST', headers: { 'Content-Type': 'text/plain', Origin: ORIGIN }, body: 'hola' }),
    makeEnv(),
    makeCtx()
  );
  assert.equal(res.status, 415);
});

test('/ia rechaza JSON malformado sin filtrar detalles internos', async () => {
  const res = await worker.fetch(
    req('/ia', { method: 'POST', headers: { 'Content-Type': 'application/json', Origin: ORIGIN }, body: '{no-es-json' }),
    makeEnv(),
    makeCtx()
  );
  const body = await res.json();
  assert.equal(res.status, 400);
  assert.equal(body.error, 'json_invalido');
});

test('GET /ia no está permitido', async () => {
  const res = await worker.fetch(req('/ia', { headers: { Origin: ORIGIN } }), makeEnv(), makeCtx());
  assert.equal(res.status, 405);
  assert.match(res.headers.get('Allow'), /POST/);
});

test('/ia devuelve 503 (no 500) si falta el binding de IA', async () => {
  const env = makeEnv({ AI: undefined });
  const res = await worker.fetch(postJson('/ia', { code: 'a' }), env, makeCtx());
  assert.equal(res.status, 503);
  assert.equal((await res.json()).error, 'servicio_no_configurado');
});

test('/ia no expone el mensaje de error del modelo', async () => {
  const env = makeEnv({
    AI: {
      async run() {
        throw new Error('upstream secret token abc123');
      },
    },
  });
  const res = await worker.fetch(postJson('/ia', { code: 'a' }), env, makeCtx());
  const text = await res.text();
  assert.equal(res.status, 502);
  assert.ok(!text.includes('abc123'), 'no debe filtrar detalles internos');
  assert.match(text, /profesor virtual no responde/i);
});

test('/ia aplica el límite de peticiones y devuelve 429 con Retry-After', async () => {
  const env = makeEnv({ RATE_LIMITER: { async limit() { return { success: false }; } } });
  const res = await worker.fetch(postJson('/ia', { code: 'a' }), env, makeCtx());
  assert.equal(res.status, 429);
  assert.equal(res.headers.get('Retry-After'), '60');
});

// --- /audio-proxy ----------------------------------------------------------

test('/audio-proxy rechaza hosts que no sean de iTunes', async () => {
  for (const bad of [
    'https://evil.example/x.mp3',
    'http://audio-ssl.itunes.apple.com/x.mp3',
    'https://audio-ssl.itunes.apple.com.evil.example/x.mp3',
    '',
  ]) {
    const res = await worker.fetch(
      req(`/audio-proxy?url=${encodeURIComponent(bad)}`, { headers: { Origin: ORIGIN } }),
      makeEnv(),
      makeCtx()
    );
    assert.equal(res.status, 400, `debería rechazar: ${bad}`);
  }
});

test('/audio-proxy fuerza Content-Type de audio y reenvía el Range', async () => {
  const seen = {};
  const restore = stubFetch(async (url, init) => {
    seen.url = url;
    seen.range = init.headers.Range;
    return new Response('binary', {
      status: 206,
      headers: {
        'Content-Type': 'binary/octet-stream',
        'Content-Range': 'bytes 0-5/100',
        'Content-Length': '6',
      },
    });
  });

  try {
    const audio = 'https://audio-ssl.itunes.apple.com/apple-assets/x.m4a';
    const res = await worker.fetch(
      req(`/audio-proxy?url=${encodeURIComponent(audio)}`, { headers: { Origin: ORIGIN, Range: 'bytes=0-5' } }),
      makeEnv(),
      makeCtx()
    );
    assert.equal(res.status, 206);
    assert.equal(res.headers.get('Content-Type'), 'audio/mp4');
    assert.equal(res.headers.get('Content-Range'), 'bytes 0-5/100');
    assert.equal(res.headers.get('Access-Control-Allow-Origin'), ORIGIN);
    assert.equal(seen.range, 'bytes=0-5', 'debe reenviar el Range para permitir el seek');
  } finally {
    restore();
  }
});

test('/audio-proxy admite HEAD sin cuerpo', async () => {
  const restore = stubFetch(async () =>
    new Response('', { status: 200, headers: { 'Content-Type': 'audio/mp4', 'Content-Length': '1234' } })
  );
  try {
    const audio = 'https://audio-ssl.itunes.apple.com/a.m4a';
    const res = await worker.fetch(
      req(`/audio-proxy?url=${encodeURIComponent(audio)}`, { method: 'HEAD', headers: { Origin: ORIGIN } }),
      makeEnv(),
      makeCtx()
    );
    assert.equal(res.status, 200);
    assert.equal(res.headers.get('Content-Length'), '1234');
    assert.equal(await res.text(), '');
  } finally {
    restore();
  }
});

test('/audio-proxy devuelve 502 si el origen falla', async () => {
  const restore = stubFetch(async () => new Response('nope', { status: 500 }));
  try {
    const audio = 'https://audio-ssl.itunes.apple.com/a.m4a';
    const res = await worker.fetch(
      req(`/audio-proxy?url=${encodeURIComponent(audio)}`, { headers: { Origin: ORIGIN } }),
      makeEnv(),
      makeCtx()
    );
    assert.equal(res.status, 502);
  } finally {
    restore();
  }
});

// --- /itunes-search --------------------------------------------------------

test('/itunes-search valida el término', async () => {
  for (const term of ['', 'a', 'x'.repeat(81)]) {
    const res = await worker.fetch(
      req(`/itunes-search?term=${encodeURIComponent(term)}`, { headers: { Origin: ORIGIN } }),
      makeEnv(),
      makeCtx()
    );
    assert.equal(res.status, 400);
  }
});

test('/itunes-search fija los parámetros y reduce la respuesta', async () => {
  let calledUrl = '';
  const restore = stubFetch(async (url) => {
    calledUrl = url;
    return Response.json({
      resultCount: 1,
      results: [
        {
          trackName: 'Canción <b>peligrosa</b>',
          artistName: 'Artista',
          previewUrl: 'https://audio-ssl.itunes.apple.com/p.m4a',
          artworkUrl60: 'https://is1.mzstatic.com/a.jpg',
          extraSecretField: 'no debería salir',
        },
        { trackName: 'Sin preview' },
      ],
    });
  });

  try {
    const res = await worker.fetch(
      req('/itunes-search?term=daft%20punk', { headers: { Origin: ORIGIN } }),
      makeEnv(),
      makeCtx()
    );
    const body = await res.json();
    assert.equal(res.status, 200);
    assert.equal(body.resultCount, 1, 'descarta pistas sin preview');
    assert.ok(calledUrl.includes('media=music'));
    assert.ok(calledUrl.includes('entity=song'));
    assert.ok(calledUrl.includes('country=ES'));
    assert.equal(body.results[0].extraSecretField, undefined, 'no reenvía campos innecesarios');
    assert.equal(body.results[0].trackName, 'Canción <b>peligrosa</b>', 'el escapado es cosa del cliente');
  } finally {
    restore();
  }
});

// --- Router ----------------------------------------------------------------

test('Las rutas desconocidas devuelven 404 en JSON', async () => {
  const res = await worker.fetch(req('/nada', { headers: { Origin: ORIGIN } }), makeEnv(), makeCtx());
  assert.equal(res.status, 404);
  assert.equal((await res.json()).error, 'ruta_no_encontrada');
});

test('/salud informa del estado sin requerir autenticación', async () => {
  const res = await worker.fetch(req('/salud'), makeEnv(), makeCtx());
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.estado, 'ok');
  assert.deepEqual(body.rutas, ['/audio-proxy', '/itunes-search', '/ia']);
});
