---
description: "Ejercicio resuelto 38: endurecer una app con CSP sin unsafe-inline, auditoría de dependencias y detección de SSRF. Cierre del Libro del Desarrollador Web."
---
# 38 — Seguridad avanzada

!!! quote "Ejercicio resuelto"
    Endurece una app real: CSP que no se pueda saltar, dependencias auditadas y un servidor que no hace peticiones a donde le manden.

---

## 🎯 Objetivo

1. Una **CSP** con nonce, sin `unsafe-inline` ni `unsafe-eval`.
2. Detectar el XSS que la CSP bloqueó con `report-to`, sin romper nada para el usuario.
3. Una auditoría de dependencias reproducible en CI.
4. Un proxy que **no** sea un SSRF con patas: lista blanca de destinos, no lista negra.

---

## 💡 Solución

**CSP con nonce.** El nonce se genera en cada petición, así que un atacante no puede adivinarlo:

```javascript
// middleware.js
import { randomBytes } from 'node:crypto';

export function middleware(request) {
  const nonce = randomBytes(16).toString('base64');
  const res = NextResponse.next();
  res.headers.set('x-nonce', nonce);

  res.headers.set(
    'Content-Security-Policy',
    [
      `default-src 'self'`,
      `script-src 'self' 'nonce-${nonce}' 'strict-dynamic'`,
      `style-src 'self' 'nonce-${nonce}'`,
      `img-src 'self' data: https:`,
      `connect-src 'self' https://api.tienda.dev`,
      `frame-ancestors 'none'`,
      `base-uri 'none'`,
      `form-action 'self'`,
      `report-to csp-endpoint`,
    ].join('; ')
  );

  res.headers.set('Reporting-Endpoints', 'csp-endpoint="/api/csp"');
  res.headers.set('X-Content-Type-Options', 'nosniff');
  res.headers.set('Referrer-Policy', 'strict-origin-when-cross-origin');
  return res;
}
```

```javascript
// api/csp.js — lo que llega aquí es oro: son intentos de ejecución bloqueados.
export default async function handler(req, res) {
  const informe = await req.json();
  for (const intento of informe) {
    console.warn('[CSP]', {
      directiva: intento.effectiveDirective,
      bloqueado: intento.blockedURL,
      documento: intento.documentURL,
    });
  }
  res.status(204).end();
}
```

**SSRF bien hecho.** La diferencia entre un proxy útil y una puerta trasera es la lista blanca:

```javascript
// api/proxy.js
const PERMITIDOS = new Set(['api.tienda.dev', 'cdn.tienda.dev']);

export default async function handler(req, res) {
  const destino = new URL(req.query.url ?? '');

  // 1. Solo https.
  if (destino.protocol !== 'https:') {
    return res.status(400).json({ error: 'solo https' });
  }

  // 2. Lista blanca de hosts. Comprobar el string completo, no un includes():
  //    "api.tienda.dev.evil.com" pasaría un includes('api.tienda.dev').
  if (!PERMITIDOS.has(destino.hostname)) {
    return res.status(403).json({ error: 'destino no permitido' });
  }

  // 3. No seguir redirecciones: el 302 puede llevar a 169.254.169.254.
  const respuesta = await fetch(destino, { redirect: 'error' });
  const datos = await respuesta.text();

  // 4. Cortar el tamaño: un ZIP bomba o un JSON de 2 GB tumba el proceso.
  if (datos.length > 1_000_000) {
    return res.status(413).json({ error: 'respuesta demasiado grande' });
  }

  res.setHeader('Content-Type', 'application/json');
  res.send(datos);
}
```

**Auditoría en CI**, con el umbral que de verdad se mira:

```bash
# Falla solo si aparece una vulnerabilidad alta o crítica.
npm audit --audit-level=high

# Alternativa que entiende lo que de verdad usas:
npx osv-scanner --lockfile=package-lock.json

# Y el secreto que alguien dejó en un commit de hace un año:
npx gitleaks detect --no-git -v
```

---

## 🧠 Conceptos clave

- **`'strict-dynamic'` + nonce** es lo que permite cargar scripts sin `unsafe-inline` y sin listar cada CDN.
- **`frame-ancestors 'none'`** sustituye a `X-Frame-Options` y funciona de verdad en navegadores modernos.
- **`report-to` sin endpoint que lea** es una CSP a medias: te enteras del ataque solo si lo miras.
- **Lista blanca, nunca lista negra.** Bloquear `localhost` y `169.254.169.254` deja pasar el siguiente truco: `127.0.0.1`, `[::1]`, un `dns` que resuelve a esos.
- **`redirect: 'error'`** cierra la puerta del SSRF con redirección, que es el vector más habitual.

---

## 🚀 Retos extra

- [ ] Rompe tu propia CSP a propósito (un `<script>` inline) y comprueba que el informe llega a `/api/csp`.
- [ ] Añade SRI (`integrity`) a una etiqueta `<script>` de un CDN y explica qué pasa si cambia el fichero.
- [ ] Monta `prototype pollution`: intenta `JSON.parse('{"__proto__":{"admin":true}}')` y comprueba si tu validación lo corta.
- [ ] Revisa tus cabeceras con `curl -I https://libro.urukais.com` y apunta cuáles faltan.

---

[← Ejercicio 37](37-ia-generativa.md){ .md-button }
[Volver al índice](index.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Error 1:** añadir una CSP con `unsafe-inline` «para que funcione». No protege de nada: el XSS sigue entrando.
- **Error 2:** comprobar el SSRF con `url.includes('mi-api.com')`. `mi-api.com.atacante.net` la pasa.
- **Error 3:** hacer `npm audit fix --force` sin leer. Rompe dos dependencias y arregla una que no usabas.
- **Error 4:** guardar secretos en variables `NEXT_PUBLIC_` o `VITE_`. Van al navegador en el build.

**Reto adicional:** escribe un test que intente, en este orden, un XSS, una carga de script de otro dominio, un iframe de tu propia web y una petición a `http://169.254.169.254/latest/meta-data/`. Los cuatro deben fallar. Si alguno pasa, tienes el informe de lo que te falta antes de dormir tranquilo.
