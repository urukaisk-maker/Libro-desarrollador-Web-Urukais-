# Publicar `urukais.com`

El alojamiento gratuito de OVH (100 MB, incluido con el dominio) no tiene Git ni
CI: se sube por FTP desde tu ordenador. Aquí está la portada y el script que la
sube.

## Qué hay

```
deploy/
├── urukais.com/index.html   ← la portada (un solo fichero, sin dependencias locales)
└── publicar.py              ← script de subida por FTP
```

La página no usa imágenes del repositorio a propósito: solo tipografía, color y
CSS. Son 24 KB, carga sin pedir nada a ningún servidor salvo una fuente de Google
(que si falla, se ignora: hay fuentes del sistema de reserva).

## Antes de subir: dos datos

- **Host FTP**: viene en el correo de activación de OVH, tipo
  `ftp.cluster0XX.hosting.ovh.net`. También en el panel:
  *Web Cloud → Alojamientos → tu alojamiento → FTP-SSH*.
- **Usuario**: suele terminar en `-ovh`.

Si el hosting gratuito no está activado: en el panel del dominio, *Alojamiento
gratuito* → activar. Tarda unos minutos y no cuesta nada.

## Subir

Primero en seco, para ver qué va a pasar (no sube nada):

```bash
python3 deploy/publicar.py --host ftp.cluster0XX.hosting.ovh.net --usuario TU_LOGIN --seco
```

Y luego de verdad (pide la contraseña por consola, no la guarda):

```bash
python3 deploy/publicar.py --host ftp.cluster0XX.hosting.ovh.net --usuario TU_LOGIN
```

Comprueba en <https://urukais.com/>.

## Si algo no funciona

| Síntoma | Causa probable |
| :-- | :-- |
| `530 Login authentication failed` | Es la contraseña del panel, no la del FTP. |
| `Name or service not known` | Host mal copiado; fíjate en el número de clúster. |
| Sube pero sigue la página vieja | El manifiesto del alojamiento tarda ~1 min. No es tu caché. |
| La raíz sirve un listado de ficheros | El destino correcto no es `www` sino la raíz: prueba `--destino .` |
| `ECONNREFUSED` en el puerto 21 | OVH a veces bloquea FTP desde algunas redes; usa FTPS o el gestor de ficheros del panel. |

## Actualizar el contenido después

La portada es un fichero estático: edita `deploy/urukais.com/index.html`, vuelve
a lanzar el script, y listo. Si el proyecto crece y quieres dejar de subir a mano,
la alternativa es un despliegue automático desde GitHub Pages con un dominio
propio — pero eso pide mover el DNS de `www` y de la raíz, y aquí no hace falta
para una sola página.

## Lo que esta página no hace

- No tiene analítica. No hay cookies, ni GA, ni píxeles.
- No tiene formulario propio: el correo es `mailto:` y el formulario real vive en
  el libro. Menos superficie que mantener y menos datos personales que custodiar.
