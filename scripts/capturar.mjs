/**
 * Capturas del sitio renderizado, en un navegador de verdad.
 *
 * Se ejecuta en GitHub Actions (ver .github/workflows/capturas.yml), no en
 * local: aquí no hay ni un motor de pintado. Cada ruta se captura dos veces,
 * escritorio y móvil, y se guarda en .capturas/.
 *
 * Se espera a que la red quede quieta Y a que las animaciones de entrada hayan
 * terminado. Sin eso, la mitad de las capturas salen con las tarjetas a medio
 * aparecer: el sitio tiene reveals con IntersectionObserver, y "listo para
 * pintar" no es lo mismo que "listo para mirar".
 */

import { mkdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import puppeteer from 'puppeteer-core';

const ORIGEN = process.env.ORIGEN || 'https://libro.urukais.com/';
const RUTAS = (process.env.RUTAS || '/').trim().split(/\s+/).filter(Boolean);
const CHROME = process.env.CHROME;
const DESTINO = '.capturas';
// Dos orígenes distintos escriben aquí; el prefijo evita que se pisen.
const PREFIJO = process.env.PREFIJO ? `${process.env.PREFIJO}-` : '';

const VISTAS = [
  { sufijo: 'escritorio', width: 1280, height: 900, dsf: 1 },
  { sufijo: 'movil', width: 390, height: 844, dsf: 2 },
];

function nombreArchivo(ruta, sufijo) {
  const limpio = ruta.replace(/^\/|\/$/g, '').replace(/[^a-zA-Z0-9]+/g, '-') || 'portada';
  return `${PREFIJO}${limpio}-${sufijo}.png`;
}

async function main() {
  if (!CHROME) throw new Error('falta CHROME (ruta al binario del navegador)');
  await mkdir(DESTINO, { recursive: true });

  const navegador = await puppeteer.launch({
    executablePath: CHROME,
    headless: 'new',
    args: [
      '--no-sandbox',
      '--disable-dev-shm-usage',
      // Las fuentes del sitio vienen de Google Fonts; sin red no habría
      // tipografía y la captura no serviría para juzgar el diseño.
      '--font-render-hinting=none',
    ],
  });

  let fallos = 0;
  for (const ruta of RUTAS) {
    const url = new URL(ruta, ORIGEN).toString();
    for (const vista of VISTAS) {
      const pagina = await navegador.newPage();
      try {
        await pagina.setViewport({
          width: vista.width,
          height: vista.height,
          deviceScaleFactor: vista.dsf,
        });
        const respuesta = await pagina.goto(url, {
          waitUntil: 'networkidle0',
          timeout: 60_000,
        });
        if (!respuesta || respuesta.status() >= 400) {
          throw new Error(`HTTP ${respuesta ? respuesta.status() : 'sin respuesta'}`);
        }
        // Los reveals arrancan al hacer scroll; se recorre la página entera y
        // se vuelve arriba para que todas las tarjetas estén ya pintadas.
        await pagina.evaluate(async () => {
          await new Promise((listo) => {
            let y = 0;
            const paso = () => {
              y += window.innerHeight;
              window.scrollTo(0, y);
              if (y < document.body.scrollHeight) setTimeout(paso, 120);
              else { window.scrollTo(0, 0); setTimeout(listo, 400); }
            };
            paso();
          });
        });
        await new Promise((r) => setTimeout(r, 600));

        const salida = join(DESTINO, nombreArchivo(ruta, vista.sufijo));
        const datos = await pagina.screenshot({ fullPage: true });
        await writeFile(salida, datos);
        const alto = await pagina.evaluate(() => document.body.scrollHeight);
        console.log(`ok  ${salida}  (${vista.width}px, ${alto}px de alto)`);
      } catch (error) {
        fallos += 1;
        console.error(`MAL ${ruta} [${vista.sufijo}]: ${error.message}`);
      } finally {
        await pagina.close();
      }
    }
  }

  await navegador.close();
  if (fallos) {
    console.error(`${fallos} capturas fallidas`);
    process.exitCode = 1;
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
