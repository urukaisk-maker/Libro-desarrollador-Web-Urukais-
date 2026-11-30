# Publicar `urukais.com`

La portada de `urukais.com` es un solo fichero (`urukais.com/index.html`, ~50 KB, sin
dependencias locales: tipografía, color, CSS, un pequeño motor Web Audio y canvas
inline, y la imagen de perfil incrustada como data URI) y se sirve desde **GitHub Pages**,
como el libro. Pero no desde este repositorio:
GitHub Pages sirve un sitio por repo y el de aquí es el libro (`libro.urukais.com`).
La portada vive en un sitio aparte.

| Qué | Dónde |
| :-- | :-- |
| Fuente (lo que se edita y se revisa) | `deploy/urukais.com/index.html` en este repo |
| Sitio publicado | [`urukaisk-maker/urukaisk-maker.github.io`](https://github.com/urukaisk-maker/urukaisk-maker.github.io) (sitio de usuario, `CNAME urukais.com`) |
| Quién la lleva allí | `sync.yml` en el sitio: cada 15 minutos (o a mano) descarga este fichero de `master` y lo commitea si ha cambiado |
| Quién vigila que todo apunte bien | `python3 scripts/estado-dominio.py` |

## Por qué no el hosting de OVH

Antes esto se subía por FTP al alojamiento gratuito de OVH. Resultó que OVH **no ofrece**
ese alojamiento cuando el dominio ya tiene un MX Plan (el correo), y el plan de pago más
barato cuesta unos 87 €/año con IVA por una página de 24 KB. GitHub Pages lo hace gratis,
con HTTPS automático y sin subir nada a mano.

## DNS (zona de `urukais.com` en OVH)

| Tipo | Subdominio | Valor |
| :-- | :-- | :-- |
| A | *(vacío, la raíz)* | `185.199.108.153` |
| A | *(vacío)* | `185.199.109.153` |
| A | *(vacío)* | `185.199.110.153` |
| A | *(vacío)* | `185.199.111.153` |
| CNAME | `www` | `urukaisk-maker.github.io.` (con el punto final) |

Nada más se toca: `libro` (CNAME a GitHub Pages), los MX, SPF/DKIM/DMARC y la verificación
de Google se quedan como están. La raíz de un dominio no admite CNAME, por eso son cuatro
A; `www` sí es un CNAME. El certificado HTTPS lo emite GitHub en cuanto ve el dominio
apuntar (minutos, a lo sumo unas horas); `www` redirige a la raíz solo.

## Cambiar la portada

1. Edita `deploy/urukais.com/index.html` en una rama y abre PR, como siempre. Los tests
   de `tests/test_deploy_urukais.py` la miran en la CI.
2. Al fusionar en `master`, en unos 15 minutos el sitio la recoge y Pages la reconstruye.
   Si no puedes esperar: en el sitio, *Actions → Sincronizar portada → Run workflow*.
3. Compruébalo con `python3 scripts/estado-dominio.py` (DNS y qué sirve `https://urukais.com/`).

## Si algo no funciona

| Síntoma | Causa probable |
| :-- | :-- |
| `https://urukais.com/` enseña «Site en construction» de OVH | La zona DNS sigue apuntando a `213.186.33.5`, o no ha propagado todavía (TTL 1 h). |
| El navegador avisa de certificado | Pages aún no ha emitido el certificado: en el sitio, *Settings → Pages → Custom domain* debe decir `urukais.com` sin errores. |
| Cambias la portada y la web no cambia | Mira la última ejecución de *Sincronizar portada* en el sitio, y luego su pestaña *Deployments* (Pages tarda ~1 min tras el commit). |
| `urukaisk-maker.github.io` enseña la portada vieja | El workflow descarga de `master`: ¿se ha fusionado el PR? |

## Lo que esta página no hace

- No tiene analítica. No hay cookies, ni GA, ni píxeles.
- No tiene formulario propio: el correo es `mailto:` y el formulario real vive en el libro.
- No se publica a mano: no hay FTP ni subidas desde un ordenador. Si `index.html` cambia
  en `master`, cambia la web.
