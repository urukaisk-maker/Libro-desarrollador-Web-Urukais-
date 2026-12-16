# Publicar `urukais.com`

La fuente de la portada independiente está en `deploy/urukais.com/index.html`.
Conserva el retrato original en `assets/retrato.webp` y muestra una ilustración
conceptual servida desde `https://libro.urukais.com/assets/ilustracion-portada.webp`.
La misma ilustración se guarda también en `deploy/urukais.com/assets/` como fuente.
Las tres imágenes conceptuales de proyectos también se sirven desde `docs/assets/`
del libro; sus nombres empiezan por `proyecto-`.
Las imágenes no se incrustan en el HTML. El libro y la portada se publican en
repositorios de GitHub Pages diferentes.

| Qué | Dónde |
| :-- | :-- |
| Fuente y pruebas | `deploy/urukais.com/index.html` y `tests/test_deploy_urukais.py` en este repositorio |
| Sitio publicado | [`urukaisk-maker/urukaisk-maker.github.io`](https://github.com/urukaisk-maker/urukaisk-maker.github.io), con `CNAME urukais.com` |
| Sincronización real | El workflow `sync.yml` del sitio descarga el **HTML** de `master`; su versión actual no copia imágenes. `deploy/sitio/sync.yml` es solo una referencia y no coincide con él. |

Tras fusionar cambios, espera primero a que se publique el libro si cambia la
ilustración alojada allí. Después ejecuta *Actions → Sincronizar portada → Run
workflow* en el repositorio del sitio. Comprueba el resultado en `urukais.com`.
Si cambia el retrato local, sincronizar el HTML por sí solo **no** lo actualizará:
hay que actualizar el workflow real o copiar la imagen por un procedimiento
revisado en el repositorio del sitio. El cron de sincronización no es puntual.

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
2. Al fusionar en `master`, **lanza tú la sincronización**: en el sitio, *Actions →
   Sincronizar portada → Run workflow*. Tiene un cron cada 15 minutos, pero el cron de
   GitHub va «según disponibilidad» y en este repo apenas corre (2 veces en dos días,
   comprobado el 2 de diciembre de 2026): no esperes a que la recoja solo.
3. Compruébalo con `python3 scripts/estado-dominio.py` (DNS y qué sirve `https://urukais.com/`).
   Y ábrela en un navegador: `curl` y un `200` no bastan (ver abajo, «sale en blanco»).

## Si algo no funciona

| Síntoma | Causa probable |
| :-- | :-- |
| `https://urukais.com/` enseña «Site en construction» de OVH | La zona DNS sigue apuntando a `213.186.33.5`, o no ha propagado todavía (TTL 1 h). |
| El navegador avisa de certificado | Pages aún no ha emitido el certificado: en el sitio, *Settings → Pages → Custom domain* debe decir `urukais.com` sin errores. |
| Cambias la portada y la web no cambia | Mira la última ejecución de *Sincronizar portada* en el sitio, y luego su pestaña *Deployments* (Pages tarda ~1 min tras el commit). |
| `urukaisk-maker.github.io` enseña la portada vieja | El workflow descarga de `master`: ¿se ha fusionado el PR? |
| La portada sale **en blanco** en el navegador, pero `curl` da 200 y el HTML entero | Falta un cierre (`</style>` o `</script>`): el navegador lee el resto del documento como CSS o JS y no pinta nada; `curl` no interpreta, por eso no lo ve. Pasó el 2 de diciembre de 2026. `tests/test_deploy_urukais.py` lo detecta en la CI y `sync.yml` no publica una portada sin `</style>`. Para ver lo que se sirve: `curl -s https://urukais.com/ \| grep -c '</style>'` (debe dar `1`). |
| El repo del sitio tiene la portada nueva, pero la web sigue con la vieja | Pages no reconstruyó: un push hecho por un workflow con `GITHUB_TOKEN` no siempre dispara la publicación (por eso `sync.yml` la pide de forma explícita). En *Settings → Pages* mira la hora del último despliegue. Arreglo inmediato: un commit cualquiera desde la web en el sitio (p. ej. editar `rebuild.txt`). Con [`sitio/sync.yml`](sitio/sync.yml) instalado en el sitio basta con lanzar *Sincronizar portada* a mano: pide la publicación aunque no haya cambios. **No** uses *Re-run* en una ejecución vieja de *pages build and deployment*: vuelve a publicar aquel commit. |

## Lo que esta página no hace

- No tiene analítica. No hay cookies, ni GA, ni píxeles.
- No tiene formulario propio: el correo es `mailto:` y el formulario real vive en el libro.
- No se publica a mano: no hay FTP ni subidas desde un ordenador. Si `index.html` o las
  imágenes de `assets/` cambian en `master`, cambia la web.

## Si publicas a mano (sin el workflow)

Los dos clones en el mismo ordenador lo dejan en un paso:

```fish
cp ~/Libro-desarrollador-Web-Urukais-/deploy/urukais.com/index.html ~/urukaisk-maker.github.io/
mkdir -p ~/urukaisk-maker.github.io/assets
cp ~/Libro-desarrollador-Web-Urukais-/deploy/urukais.com/assets/*.webp ~/urukaisk-maker.github.io/assets/
cd ~/urukaisk-maker.github.io && git add -A && git commit -m "portada" && git push
```

Si solo copias `index.html`, la página sale sin las dos fotos.
