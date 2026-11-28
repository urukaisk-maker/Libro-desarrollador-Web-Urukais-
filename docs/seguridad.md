# 🔒 Seguridad del sitio

!!! quote "Transparencia, no marketing"
    Este sitio se toma en serio la privacidad y la seguridad de quien lo lee.
    Aquí tienes qué se ha hecho, por qué y cómo comprobarlo tú mismo.

Este documento explica **cómo se protege** el Libro del Desarrollador Web, qué
decisiones se han tomado y cómo verificar que siguen en pie. Está pensado para
que cualquier persona pueda auditar el sitio sin preguntar.

---

## Cómo reportar una vulnerabilidad

No abras un issue público con el detalle del fallo. Escribe a **urukaisk@gmail.com**
con el asunto `[SEGURIDAD] Libro del Desarrollador Web` e incluye:

- Qué componente afecta (sitio, capítulo, JS, Service Worker…).
- Pasos para reproducirlo y navegador utilizado.
- Impacto que crees que tiene.

Recibirás respuesta en **72 horas**. Si el fallo es real, se corrige y se
menciona tu nombre en el `changelog.md` (salvo que prefieras el anonimato).

---

## Modelo de amenaza

El sitio es **estático** (`mkdocs build` + GitHub Pages), así que no hay base de
datos ni servidor propio. Eso reduce mucho la superficie, pero quedan riesgos
reales:

| Riesgo | Vector | Mitigación actual |
| :--- | :--- | :--- |
| **XSS** por datos de terceros | Buscador de música (iTunes), progreso en `localStorage` | DOM API (`textContent`) en lugar de `innerHTML`; validación de URLs de carátula |
| **Tabnabbing** | Enlaces externos con `target="_blank"` | `rel="noopener noreferrer"` en el Markdown **y** en `external-links.js` |
| **Ejecución de código del playground** | Código del propio lector | `<iframe sandbox="allow-scripts allow-modals allow-forms">` **sin** `allow-same-origin` |
| **Terceros cargados sin permiso** | Google Analytics, Giscus | Banner de consentimiento de Material; GA y Giscus solo cargan con aceptación |
| **Contenido obsoleto servido por caché** | Service Worker | Network First para HTML, cache limitada al propio origen y a respuestas `ok` |
| **Suplantación / contenido mixto** | Enlaces `http://` | Regla `mixed-content` de la auditoría + `upgrade-insecure-requests` en la CSP |
| **Cadena de suministro** | Paquetes Python de `requirements.txt` | Versiones acotadas; CI instala y compila en cada PR |

Lo que **no** cubre: un atacante con control del repositorio o de la cuenta de
GitHub. Para eso, activa 2FA y protege `master` con revisión obligatoria.

---

## Qué hay implementado

### 1. Cabeceras de seguridad reales (CSP con hashes)

`hooks/csp_headers.py` se ejecuta en cada build y escribe:

- `site/_headers` → cabeceras listas para **Netlify / Cloudflare Pages**.
- `site/_headers.json` → la misma política en JSON (para auditorías).
- `security/headers.json` → copia versionada en el repositorio.

```text
Content-Security-Policy: default-src 'self'; base-uri 'self'; object-src 'none';
  script-src 'self' sha256-… https://giscus.app https://www.googletagmanager.com;
  style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; …
  frame-ancestors 'self'; upgrade-insecure-requests
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(), microphone=(), geolocation=(), …
```

**Por qué hashes:** GitHub Pages no permite cabeceras HTTP ni nonces dinámicos.
Los hashes `sha256-…` se calculan sobre el HTML ya compilado, así que siguen
siendo válidos con el plugin `minify` y bloquean cualquier script inyectado.

!!! warning "GitHub Pages no aplica estas cabeceras"
    `_headers` solo lo leen Netlify/Cloudflare Pages. En GitHub Pages la CSP no
    se aplica todavía: el fichero queda listo para cuando el sitio se sirva
    desde Cloudflare Pages (ver **[Desplegar en Cloudflare](despliegue-cloudflare.md)**).
    Mientras tanto, el resto de defensas (DOM seguro, consentimiento, iframe
    aislado) sí están activas.

!!! info "El proxy de IA y audio es un Worker aparte"
    `workers/urukais-ai-proxy/` contiene el Worker de Cloudflare que explica el
    código con Workers AI, busca en iTunes y sirve los previews de audio. Tiene
    su propia lista blanca de orígenes, límite de peticiones por IP y tope de
    tamaño de prompt, y 20 tests automáticos. No comparte código ni secretos con
    el sitio estático.

### 2. Auditoría automática

```bash
python scripts/security-audit.py            # informe legible
python scripts/security-audit.py --strict   # falla con avisos (CI)
python scripts/security-audit.py --json     # salida máquina
```

Comprueba: `target=_blank` sin `noopener`, `innerHTML` dinámico, `eval`,
`document.write`, `postMessage`, contenido mixto, recursos de terceros sin SRI,
uso de `localStorage` y coherencia de la CSP. Se ejecuta en **cada PR** y antes
de **cada despliegue**.

Estado actual: **0 errores, 0 avisos**.

### 3. Consentimiento de cookies

Se usa el sistema nativo de Material (`extra.consent`). Hasta que el visitante
acepta:

- **Google Analytics** no se ejecuta.
- **Giscus** no se carga (y se muestra un aviso con un botón para cambiar de
  opinión).

Los botones de compartir no usan terceros: `navigator.share` en móvil y, si no,
enlaces directos que solo se abren al pulsarlos.

### 4. Service Worker endurecido

`javascripts/service-worker.js` es la **fuente única** (el hook `copy_sw.py` la
publica en `site/sw.js`). Reglas:

- Solo cachea respuestas del **mismo origen** con `response.ok` (nunca `opaque`).
- Ignora peticiones `Range` (streaming de audio) y no-GET.
- HTML con **Network First** (contenido siempre fresco).
- Actualizaciones con aviso accesible, no con `confirm()`.

### 5. Playground aislado

El código que escribe el lector se ejecuta en un `<iframe sandbox>` sin
`allow-same-origin`: no puede leer el DOM del libro, ni `localStorage`, ni las
cookies del sitio.

---

## Verificación manual recomendada

1. **CSP** (cuando se sirva con `_headers`): abre DevTools → Console y comprueba
   que no hay errores de *Content Security Policy*.
2. **Cabeceras**: [securityheaders.com](https://securityheaders.com) sobre el
   dominio.
3. **Enlaces**: `python scripts/security-audit.py`.
4. **Dependencias**: `pip list --outdated` y revisar los avisos de GitHub
   Dependabot en el repositorio.
5. **Consentimiento**: con una ventana privada, rechaza las cookies y comprueba
   en la pestaña Red que `googletagmanager.com` y `giscus.app` **no** aparecen.
6. **Código**: `innerHTML` solo debe usarse con cadenas literales propias; los
   datos externos (API, `localStorage`) se pintan con `textContent`.

---

## Rutina de mantenimiento

| Cuándo | Qué |
| :--- | :--- |
| Cada PR | CI ejecuta build estricto, auditoría y tests |
| Cada domingo | Workflow de enlaces externos (Lychee) |
| Cada mes | Revisar `requirements.txt` y avisos de Dependabot |
| Cada release | Repasar este documento y el `changelog.md` |
