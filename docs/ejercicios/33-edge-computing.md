---
description: "Ejercicio resuelto 33: un middleware en el edge que redirige según el país y añade cabeceras de caché. Con el plan B para cuando el edge falla. Libro del Desarrollador Web."
---
# 33 — Edge Computing

!!! quote "Ejercicio resuelto"
    Redirige a los visitantes a su idioma sin backend, y que la página siga cargando rápido si el edge se cae.

---

## 🎯 Objetivo

1. Un middleware edge que lea el país del visitante y lo redirija a `/es`, `/en` o `/fr`.
2. Si el país no está en la lista, que se quede donde está: **nada de redirigir a ciegas**.
3. Añadir una cabecera `Cache-Control` propia en la respuesta.
4. Que el middleware no haga trabajo pesado: el edge tiene un presupuesto de CPU y si te pasas, devuelve un 500.

---

## 💡 Solución

```javascript
// middleware.js  (Next.js; en Cloudflare sería una función `export default { fetch }`)
import { NextResponse } from 'next/server';

const IDIOMAS = { ES: 'es', MX: 'es', AR: 'es', US: 'en', GB: 'en', FR: 'fr' };
const SOPORTADOS = new Set(['es', 'en', 'fr']);

export function middleware(request) {
  const { pathname } = request.nextUrl;

  // 1. No tocar lo que no es una página: assets, API, imágenes.
  if (
    pathname.startsWith('/_next') ||
    pathname.startsWith('/api') ||
    pathname.startsWith('/imagenes') ||
    /\.[a-z0-9]+$/i.test(pathname)
  ) {
    return NextResponse.next();
  }

  // 2. Si ya hay idioma en la URL, respetarlo. La elección del usuario manda.
  const primero = pathname.split('/')[1];
  if (SOPORTADOS.has(primero)) {
    const res = NextResponse.next();
    res.headers.set('Cache-Control', 'public, max-age=0, s-maxage=60, stale-while-revalidate=600');
    return res;
  }

  // 3. País desde la cabecera del proveedor. Nunca de la IP a mano: cuesta CPU.
  const pais = request.headers.get('x-vercel-ip-country') ??
               request.headers.get('cf-ipcountry');
  const idioma = IDIOMAS[pais];

  if (!idioma) {
    // País desconocido: servimos el original. Un 307 a la nada es peor que nada.
    return NextResponse.next();
  }

  const url = request.nextUrl.clone();
  url.pathname = `/${idioma}${pathname}`;
  const res = NextResponse.redirect(url, 307);
  res.headers.set('Vary', 'x-vercel-ip-country, cf-ipcountry');
  return res;
}

// Que no entre en el resto de rutas: cada ejecución cuesta.
export const config = {
  matcher: ['/((?!_next/static|_next/image|favicon.ico).*)'],
};
```

Qué **no** hacer en el edge, y por qué:

```javascript
// ❌ MAL: leer el cuerpo de la petición y parsear un JSON grande
const cuerpo = await request.json();   // CPU y memoria limitadas

// ❌ MAL: llamar a una API externa para saber el idioma
await fetch('https://api.geo.dev/...'); // dos viajes de red en la ruta crítica

// ✅ BIEN: usar lo que el proveedor ya te da en la cabecera
const pais = request.headers.get('cf-ipcountry');
```

Y la prueba de que no se come las rutas equivocadas:

```bash
# Con el servidor en marcha: los assets no deben redirigir.
curl -I http://localhost:3000/imagenes/logo.svg | grep -i "HTTP/"
# Esperado: 200, no 307

curl -I -H "cf-ipcountry: FR" http://localhost:3000/precios | grep -i "location"
# Esperado: location: /fr/precios
```

---

## 🧠 Conceptos clave

- **El edge está cerca del usuario, no libre de coste**: cada petición que pasa por el middleware se cobra en latencia y a veces en dinero.
- **Cabeceras del proveedor > geolocalización casera**: `cf-ipcountry` y `x-vercel-ip-country` ya vienen resueltas.
- **`Vary`** evita que la caché sirva una respuesta redirigida a alguien que no toca.
- **`stale-while-revalidate`** es la cabecera que hace que el usuario note la velocidad: se sirve lo viejo mientras se refresca.
- Si el país es desconocido, **servir el original** es la decisión correcta. La redirección es una mejora, no un requisito.

---

## 🚀 Retos extra

- [ ] Añade una cookie `idioma` y dale prioridad sobre la cabecera de país.
- [ ] Devuelve `410 Gone` para `/precios-2019` desde el middleware. Una línea, cero código muerto en la app.
- [ ] Mide cuánto tarda el middleware con `performance.now()` y loguéalo (ojo: el log del edge tarda en llegar).
- [ ] Escribe el mismo middleware para Cloudflare Workers y compara qué cabeceras cambian.

---

[← Ejercicio 32](32-server-components.md){ .md-button }
[Ir al ejercicio 34 →](34-docker.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Error 1:** no excluir los assets del matcher. Cada imagen pasa por el middleware y el TTFB se multiplica.
- **Error 2:** redirigir siempre, incluso cuando el país no se conoce, generando bucles de redirección entre `/` y `/es/`.
- **Error 3:** meter una llamada `fetch` externa en el middleware. El edge tiene presupuesto de CPU y la petición tiene un timeout corto.

**Reto adicional:** escribe un test con `curl` (o con Playwright) que compruebe la matriz completa: país conocido, país desconocido, idioma ya en la URL y un asset. Cuatro casos, cuatro aserciones. Es lo que evita que un cambio en el matcher abra un bucle de redirecciones en producción.
