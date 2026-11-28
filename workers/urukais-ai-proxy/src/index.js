// src/index.js — urukais-ai-proxy
//
// Cloudflare Worker con tres rutas:
//   GET|HEAD /audio-proxy?url=…   -> proxy de previews de audio de iTunes
//   GET      /itunes-search?term= -> búsqueda en la API de iTunes (con caché)
//   POST     /ia                  -> explicación de código con Workers AI
//
// Decisiones de seguridad (cada una tiene su porqué):
//   · CORS por lista blanca: solo se refleja el Origin si está permitido.
//   · Allowlist de hosts para el audio: nunca se convierte en un proxy abierto.
//   · Tamaño máximo de cuerpo y de prompt: evita abuso y facturas sorpresa.
//   · Límite de peticiones opcional por IP (binding RATE_LIMITER, ver wrangler.toml).
//   · Los mensajes de error del usuario son cortos y en español; los detalles
//     técnicos se quedan en los logs (console.error), nunca en la respuesta.
//   · El prompt del sistema NO es configurable por el cliente.
//
// Compatibilidad: se mantiene `{ respuesta }` en la respuesta de /ia y el
// endpoint raíz POST / (por si hay versiones antiguas del libro en caché).

// ---------------------------------------------------------------------------
// Configuración
// ---------------------------------------------------------------------------

const DEFAULT_ORIGINS = [
  'https://libro.urukais.com',
  'https://libro-urukais.pages.dev',
  'http://127.0.0.1:8000',
  'http://localhost:8000',
];

// Hosts de audio permitidos. iTunes sirve los previews desde varios subdominios;
// se listan explícitamente para que el proxy no pueda apuntar a otro sitio.
const AUDIO_HOSTS = new Set([
  'audio-ssl.itunes.apple.com',
  'audio.itunes.apple.com',
  'audio-ssl.mzstatic.com',
]);

const LIMITS = {
  maxBodyBytes: 24 * 1024,     // 24 KB: un prompt docente nunca es mayor
  maxPromptChars: 4000,
  maxCodeChars: 6000,
  maxTermChars: 80,
  minTermChars: 2,
  audioTimeoutMs: 15000,
  aiTimeoutMs: 30000,
  searchCacheSeconds: 3600,
};

const DEFAULT_MODEL = '@cf/meta/llama-3.3-70b-instruct-fp8-fast';

const SYSTEM_PROMPT = [
  'Eres un profesor de desarrollo web que enseña en español de España.',
  'Explicas código de forma clara, breve y con tuteo.',
  'Estructura: 1) qué hace el código en una frase, 2) las 2-3 ideas clave,',
  '3) un error típico o consejo práctico. Máximo 180 palabras.',
  'No inventes APIs ni atributos que no existan. Si el código está incompleto, dilo.',
].join(' ');

// ---------------------------------------------------------------------------
// Utilidades HTTP
// ---------------------------------------------------------------------------

function allowedOrigins(env) {
  const raw = env && env.ALLOWED_ORIGINS;
  if (!raw) return DEFAULT_ORIGINS;
  return String(raw)
    .split(',')
    .map((o) => o.trim().replace(/\/$/, ''))
    .filter(Boolean);
}

function corsHeaders(request, env) {
  const origin = request.headers.get('Origin') || '';
  const list = allowedOrigins(env);
  const allow = list.includes(origin) ? origin : list[0];
  return {
    'Access-Control-Allow-Origin': allow,
    'Access-Control-Allow-Methods': 'GET, HEAD, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, Range',
    'Access-Control-Expose-Headers': 'Content-Length, Content-Range, Accept-Ranges, X-Cache',
    'Access-Control-Max-Age': '86400',
    Vary: 'Origin',
  };
}

function json(body, status, extraHeaders) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      ...extraHeaders,
    },
  });
}

function errorResponse(code, mensaje, status, extraHeaders) {
  return json({ error: code, mensaje }, status, extraHeaders);
}

function methodNotAllowed(allow, extraHeaders) {
  return new Response(JSON.stringify({ error: 'metodo_no_permitido', mensaje: 'Método no permitido.' }), {
    status: 405,
    headers: { 'Content-Type': 'application/json; charset=utf-8', Allow: allow, ...extraHeaders },
  });
}

function withCors(response, cors) {
  const headers = new Headers(response.headers);
  Object.entries(cors).forEach(([k, v]) => headers.set(k, v));
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

function tooLarge(request) {
  const length = Number(request.headers.get('Content-Length') || 0);
  return length > LIMITS.maxBodyBytes;
}

// ---------------------------------------------------------------------------
// Ruta: /audio-proxy
// ---------------------------------------------------------------------------

function validateAudioUrl(raw) {
  if (!raw) return null;
  let parsed;
  try {
    parsed = new URL(raw);
  } catch {
    return null;
  }
  if (parsed.protocol !== 'https:') return null;
  if (!AUDIO_HOSTS.has(parsed.hostname)) return null;
  return parsed.toString();
}

async function handleAudio(request, url, cors) {
  if (request.method !== 'GET' && request.method !== 'HEAD') {
    return methodNotAllowed('GET, HEAD, OPTIONS', cors);
  }

  const audioUrl = validateAudioUrl(url.searchParams.get('url'));
  if (!audioUrl) {
    return errorResponse(
      'url_no_permitida',
      'La URL de audio no es válida o el dominio no está permitido.',
      400,
      cors
    );
  }

  // Reenviar el Range es lo que permite avanzar dentro del audio (<audio> hace
  // peticiones parciales). Si no se reenvía, el reproductor no puede buscar.
  const upstreamHeaders = {};
  const range = request.headers.get('Range');
  if (range) upstreamHeaders.Range = range;

  let upstream;
  try {
    upstream = await fetch(audioUrl, {
      headers: upstreamHeaders,
      signal: AbortSignal.timeout(LIMITS.audioTimeoutMs),
      cf: { cacheEverything: true, cacheTtl: 86400 },
    });
  } catch (error) {
    console.error('[audio-proxy] fallo al solicitar el audio:', error && error.message);
    return errorResponse('audio_no_disponible', 'No se pudo obtener el audio. Inténtalo de nuevo.', 502, cors);
  }

  if (!upstream.ok && upstream.status !== 206) {
    return errorResponse('audio_no_disponible', 'El servicio de audio no responde.', 502, cors);
  }

  const headers = new Headers();
  // Apple suele devolver `binary/octet-stream`: forzamos un tipo de audio real.
  const upstreamType = upstream.headers.get('Content-Type') || '';
  headers.set('Content-Type', upstreamType.startsWith('audio/') ? upstreamType : 'audio/mp4');
  headers.set('Accept-Ranges', 'bytes');
  headers.set('Cache-Control', 'public, max-age=86400, immutable');

  // Reenviar las cabeceras que necesita el reproductor para el seek.
  for (const name of ['Content-Length', 'Content-Range', 'ETag', 'Last-Modified']) {
    const value = upstream.headers.get(name);
    if (value) headers.set(name, value);
  }

  Object.entries(cors).forEach(([k, v]) => headers.set(k, v));

  // HEAD no lleva cuerpo, pero las cabeceras son las mismas.
  const body = request.method === 'HEAD' ? null : upstream.body;
  return new Response(body, { status: upstream.status, headers });
}

// ---------------------------------------------------------------------------
// Ruta: /itunes-search
// ---------------------------------------------------------------------------

function normalizarTermino(raw) {
  const term = String(raw || '')
    .replace(/[\u0000-\u001f\u007f]/g, ' ') // caracteres de control
    .replace(/\s+/g, ' ')
    .trim();
  if (term.length < LIMITS.minTermChars || term.length > LIMITS.maxTermChars) return null;
  return term;
}

async function handleItunesSearch(request, url, cors, ctx) {
  if (request.method !== 'GET' && request.method !== 'HEAD') {
    return methodNotAllowed('GET, HEAD, OPTIONS', cors);
  }

  const term = normalizarTermino(url.searchParams.get('term'));
  if (!term) {
    return errorResponse(
      'termino_no_valido',
      `La búsqueda debe tener entre ${LIMITS.minTermChars} y ${LIMITS.maxTermChars} caracteres.`,
      400,
      cors
    );
  }

  // Los parámetros de la API de iTunes los fija el servidor: el cliente solo
  // elige el término. Así nadie puede usar el proxy para otros fines.
  const api = new URL('https://itunes.apple.com/search');
  api.searchParams.set('term', term);
  api.searchParams.set('media', 'music');
  api.searchParams.set('entity', 'song');
  api.searchParams.set('limit', '8');
  api.searchParams.set('country', 'ES');

  // La Cache API existe en Workers; en tests locales (Node) puede no estar.
  const cache = typeof caches !== 'undefined' && caches.default ? caches.default : null;
  const cacheKey = new Request(api.toString(), { method: 'GET' });
  if (cache) {
    const cached = await cache.match(cacheKey);
    if (cached) return withCors(cached, { ...cors, 'X-Cache': 'HIT' });
  }

  let upstream;
  try {
    upstream = await fetch(api.toString(), { signal: AbortSignal.timeout(LIMITS.audioTimeoutMs) });
  } catch (error) {
    console.error('[itunes-search] fallo:', error && error.message);
    return errorResponse('busqueda_no_disponible', 'El buscador no responde ahora mismo.', 502, cors);
  }

  if (!upstream.ok) {
    return errorResponse('busqueda_no_disponible', 'El buscador devolvió un error.', 502, cors);
  }

  // Se reduce la respuesta a los campos que usa el libro: menos bytes y menos
  // superficie (no se reenvía al navegador el JSON completo de Apple).
  let data;
  try {
    data = await upstream.json();
  } catch {
    return errorResponse('busqueda_no_disponible', 'Respuesta inesperada del buscador.', 502, cors);
  }

  const results = (Array.isArray(data.results) ? data.results : [])
    .filter((t) => t && t.previewUrl)
    .map((t) => ({
      trackName: String(t.trackName || 'Sin título'),
      artistName: String(t.artistName || 'Artista desconocido'),
      previewUrl: String(t.previewUrl),
      artworkUrl60: String(t.artworkUrl60 || t.artworkUrl100 || ''),
      artworkUrl100: String(t.artworkUrl100 || t.artworkUrl60 || ''),
    }));

  const payload = new Response(JSON.stringify({ resultCount: results.length, results }), {
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': `public, max-age=${LIMITS.searchCacheSeconds}`,
      ...cors,
      'X-Cache': 'MISS',
    },
  });

  if (cache && ctx && typeof ctx.waitUntil === 'function') {
    ctx.waitUntil(cache.put(cacheKey, payload.clone()));
  }
  return payload;
}

// ---------------------------------------------------------------------------
// Ruta: /ia
// ---------------------------------------------------------------------------

async function leerCuerpoJson(request, cors) {
  if (tooLarge(request)) {
    return { error: errorResponse('cuerpo_demasiado_grande', 'La petición es demasiado grande.', 413, cors) };
  }
  const type = (request.headers.get('Content-Type') || '').toLowerCase();
  if (!type.includes('application/json')) {
    return { error: errorResponse('tipo_no_soportado', 'Se esperaba Content-Type: application/json.', 415, cors) };
  }
  try {
    const body = await request.json();
    if (!body || typeof body !== 'object' || Array.isArray(body)) {
      return { error: errorResponse('json_invalido', 'El cuerpo debe ser un objeto JSON.', 400, cors) };
    }
    return { body };
  } catch {
    return { error: errorResponse('json_invalido', 'El cuerpo no es JSON válido.', 400, cors) };
  }
}

function construirPrompt(body) {
  const code = typeof body.code === 'string' ? body.code.trim() : '';
  const prompt = typeof body.prompt === 'string' ? body.prompt.trim() : '';
  const lang = typeof body.lang === 'string' ? body.lang.slice(0, 20).replace(/[^\w+#.-]/g, '') : '';

  if (!code && !prompt) {
    return { error: 'falta_contenido' };
  }
  if (code.length > LIMITS.maxCodeChars || prompt.length > LIMITS.maxPromptChars) {
    return { error: 'demasiado_largo' };
  }

  // El prompt del profesor lo construye el servidor: el cliente solo aporta el
  // fragmento de código, nunca instrucciones para el modelo.
  if (code) {
    const etiqueta = lang ? ` (lenguaje: ${lang})` : '';
    return {
      payload: `Explica este código${etiqueta}:\n\n\`\`\`\n${code}\n\`\`\`\n\n` +
        (prompt ? `La duda concreta del lector es: ${prompt}` : ''),
    };
  }
  return { payload: prompt };
}

async function limitar(env, request) {
  const limiter = env && env.RATE_LIMITER;
  if (!limiter || typeof limiter.limit !== 'function') return null;
  const ip = request.headers.get('CF-Connecting-IP') || 'sin-ip';
  try {
    const { success } = await limiter.limit({ key: ip });
    return success ? null : true;
  } catch (error) {
    console.error('[rate-limit] fallo:', error && error.message);
    return null; // si el limitador falla, no bloqueamos el servicio
  }
}

async function handleIA(request, env, cors) {
  if (request.method !== 'POST') {
    return methodNotAllowed('POST, OPTIONS', cors);
  }

  const limitado = await limitar(env, request);
  if (limitado) {
    return errorResponse(
      'demasiadas_peticiones',
      'Has pedido muchas explicaciones seguidas. Espera un minuto y vuelve a intentarlo.',
      429,
      { ...cors, 'Retry-After': '60' }
    );
  }

  const parsed = await leerCuerpoJson(request, cors);
  if (parsed.error) return parsed.error;

  const { payload, error } = construirPrompt(parsed.body);
  if (error === 'falta_contenido') {
    return errorResponse('falta_contenido', 'Falta el código o la pregunta que quieres explicar.', 400, cors);
  }
  if (error === 'demasiado_largo') {
    return errorResponse(
      'demasiado_largo',
      `El texto es demasiado largo (máximo ${LIMITS.maxCodeChars} caracteres de código).`,
      413,
      cors
    );
  }

  if (!env || !env.AI || typeof env.AI.run !== 'function') {
    console.error('[ia] falta el binding AI (Workers AI no está configurado)');
    return errorResponse('servicio_no_configurado', 'La explicación con IA no está disponible ahora mismo.', 503, cors);
  }

  const model = (env && env.AI_MODEL) || DEFAULT_MODEL;
  const maxTokens = Math.min(Number((env && env.MAX_TOKENS) || 400) || 400, 800);
  const temperatureRaw = Number((env && env.TEMPERATURE) || 0.6);
  const temperature = Number.isFinite(temperatureRaw) ? Math.min(Math.max(temperatureRaw, 0), 1) : 0.6;

  let result;
  try {
    result = await env.AI.run(model, {
      messages: [
        { role: 'system', content: SYSTEM_PROMPT },
        { role: 'user', content: payload },
      ],
      max_tokens: maxTokens,
      temperature,
    }, { signal: AbortSignal.timeout(LIMITS.aiTimeoutMs) });
  } catch (err) {
    console.error('[ia] fallo del modelo:', err && err.message);
    return errorResponse('ia_no_disponible', 'El profesor virtual no responde. Inténtalo en unos segundos.', 502, cors);
  }

  const respuesta = (result && (result.response || result.result || result.text)) || '';
  if (!respuesta || typeof respuesta !== 'string') {
    console.error('[ia] respuesta vacía del modelo');
    return errorResponse('ia_sin_respuesta', 'No se ha podido generar la explicación.', 502, cors);
  }

  return json({ respuesta: respuesta.trim(), modelo: model }, 200, cors);
}

// ---------------------------------------------------------------------------
// Router
// ---------------------------------------------------------------------------

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const cors = corsHeaders(request, env);

    // Preflight común a todas las rutas.
    if (request.method === 'OPTIONS') {
      return new Response(null, { status: 204, headers: cors });
    }

    let response;

    switch (url.pathname) {
      case '/audio-proxy':
        response = await handleAudio(request, url, cors);
        break;

      case '/itunes-search':
        response = await handleItunesSearch(request, url, cors, ctx);
        break;

      case '/ia':
      case '/':
        // La raíz se mantiene por compatibilidad con el cliente antiguo (POST /).
        response = await handleIA(request, env, cors);
        break;

      case '/salud':
      case '/health':
        response = json(
          {
            estado: 'ok',
            rutas: ['/audio-proxy', '/itunes-search', '/ia'],
            modelo: (env && env.AI_MODEL) || DEFAULT_MODEL,
          },
          200,
          cors
        );
        break;

      default:
        response = errorResponse(
          'ruta_no_encontrada',
          'Ruta no encontrada. Consulta /salud para ver las rutas disponibles.',
          404,
          cors
        );
    }

    return response;
  },
};
