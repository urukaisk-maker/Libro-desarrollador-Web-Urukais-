# 🚀 Desplegar en Cloudflare Pages

!!! quote "Por qué cambiar de hosting"
    GitHub Pages es gratis y cómodo, pero **no permite enviar cabeceras HTTP**.
    Cloudflare Pages es igual de gratis para este tráfico y sí aplica el
    `_headers` que ya generamos: CSP, HSTS, `nosniff`, `Referrer-Policy`…

El sitio ya está preparado: `wrangler.toml` en la raíz, `site/_headers`
generado en cada build y un `robots.txt` distinto para las URLs de preview.

---

## 1. Crear el proyecto (panel de Cloudflare)

1. Entra en **Workers & Pages → Create → Pages → Connect to Git**.
2. Elige el repositorio `urukaisk-maker/Libro-desarrollador-Web-Urukais-`.
3. Configura la build:

   | Ajuste | Valor |
   | :--- | :--- |
   | Framework preset | *None* |
   | Build command | `pip install -r requirements.txt && mkdocs build` |
   | Build output directory | `site` |
   | Variable de entorno | `PYTHON_VERSION = 3.12` |
   | Variable de entorno | `CI = true` |

4. **Save and Deploy**. La primera build tarda unos minutos.

!!! tip "Mientras pruebas, no toques el DNS"
    La URL `libro-urukais.pages.dev` funciona desde el primer despliegue.
    Deja `libro.urukais.com` apuntando a GitHub Pages hasta que todo esté
    comprobado; cambiar el DNS es el último paso.

---

## 2. Comprobar que las cabeceras llegan

```bash
curl -sI https://libro-urukais.pages.dev/ | grep -iE "content-security|strict-transport|x-content-type|referrer"
```

Deberías ver la CSP con sus hashes `sha256-…` y el resto de cabeceras. En
GitHub Pages esas líneas no existen.

!!! warning "Cada cabecera de `_headers` tiene un tope de 2.000 caracteres"
    Nuestra CSP ocupa ~1.750, así que cabe. El hook `hooks/csp_headers.py`
    avisa por consola si se acerca al límite y da error si lo supera. Si algún
    día se pasa, la solución recomendada por Cloudflare es mover esa cabecera a
    un Pages Function.

---

## 3. Mover el dominio (cuando ya esté verificado)

1. **Pages → Custom domains → Set up a domain** → `libro.urukais.com`.
2. Cloudflare te da un registro **CNAME**. Si el dominio ya está en Cloudflare,
   se crea solo con un botón.
3. Cuando el certificado esté activo, **desactiva GitHub Pages** en
   *Settings → Pages* del repositorio (o deja el workflow `deploy.yml`
   desactivado) para no publicar dos veces el mismo sitio.

!!! danger "No mantengas los dos hosting activos con el mismo dominio"
    Si GitHub Pages sigue sirviendo el dominio y Cloudflare también, Google verá
    contenido duplicado y el `canonical` de las páginas apuntará al mismo sitio
    desde dos IPs. Elige uno.

---

## 4. El Worker del proxy (aparte del sitio)

El sitio llama a `urukais-ai-proxy.urukaisk.workers.dev` para tres cosas:
explicar código con IA, buscar en iTunes y servir los previews de audio. Se
despliega por separado:

```bash
cd workers/urukais-ai-proxy
npm install
npx wrangler login          # solo la primera vez
npm test                    # 20 tests de seguridad y compatibilidad
npx wrangler deploy
```

Comprobación rápida:

```bash
curl -s https://urukais-ai-proxy.urukaisk.workers.dev/salud
curl -s "https://urukais-ai-proxy.urukaisk.workers.dev/itunes-search?term=daft%20punk" | head -c 300
```

!!! info "Alternativa: mismo dominio con una Pages Function"
    Si prefieres `libro.urukais.com/api/...` en vez de `*.workers.dev`, se puede
    montar el Worker como *advanced mode* (`_worker.js`) dentro del proyecto de
    Pages. Es más elegante (una sola URL, sin CORS), pero mezcla el sitio
    estático con código de servidor y complica el `_headers`, porque las
    respuestas de Functions **no** heredan las cabeceras del fichero. Por eso
    aquí se mantienen separados: sitio estático + Worker independiente.

---

## 5. Caché y Service Worker tras la migración

- El Service Worker del libro guarda el HTML con *Network First*: la primera
  visita después del cambio traerá la versión de Cloudflare sin problema.
- `_headers` marca `/assets/*` como `immutable` durante un año. Los nombres de
  los assets de MkDocs llevan hash, así que es seguro.
- Si alguna vez hay que invalidar todo: sube `CACHE_VERSION` en
  `javascripts/service-worker.js` (el aviso de "versión nueva" aparece solo).

---

## 6. Checklist final

- [ ] `curl -sI` muestra la CSP y las cabeceras de seguridad.
- [ ] `/robots.txt` en `*.pages.dev` dice `Disallow: /`.
- [ ] `/robots.txt` en el dominio real apunta al `sitemap.xml`.
- [ ] El buscador de música encuentra canciones y suena el preview.
- [ ] El botón **✨ Explícame** devuelve una explicación en un panel (no `alert`).
- [ ] Rechazar cookies deja GA y Giscus sin cargar.
- [ ] Modo oscuro/claro conmuta y la animación no rompe nada.
- [ ] `securityheaders.com` da una nota decente en el dominio nuevo.
