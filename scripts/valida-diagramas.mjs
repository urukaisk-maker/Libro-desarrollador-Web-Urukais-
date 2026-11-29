/**
 * scripts/valida-diagramas.mjs
 *
 * Comprueba que TODOS los bloques ```mermaid de docs/ parsean con la MISMA
 * versión de Mermaid que sirve el sitio.
 *
 * Por qué existe: `mkdocs build` no mira dentro de los diagramas. Un diagrama
 * puede estar roto durante meses y solo se ve en el navegador, donde Mermaid
 * se limita a dejar el código fuente como texto suelto. Eso pasó con el
 * capítulo 21.
 *
 * Y hay un segundo motivo: Material carga Mermaid con la versión mayor sin
 * fijar (`mermaid@11`), así que una publicación nueva de Mermaid puede romper
 * un diagrama sin que nadie toque el repositorio. Este script lee la versión
 * clavada en overrides/main.html y valida contra ELLA.
 *
 * Uso:
 *   npm install mermaid@<version> jsdom
 *   node scripts/valida-diagramas.mjs
 *
 * Salida: código 1 si algún diagrama no parsea.
 */

import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const RAIZ = process.cwd();

// ── 1. Versión que sirve el sitio ───────────────────────────────
function versionDelSitio() {
  const main = readFileSync(join(RAIZ, "overrides/main.html"), "utf8");
  const m = main.match(/mermaid@(\d+\.\d+\.\d+)/);
  return m ? m[1] : null;
}

// ── 2. Recoger los diagramas de docs/ ───────────────────────────
function ficherosMd(dir, acc = []) {
  for (const nombre of readdirSync(dir)) {
    const ruta = join(dir, nombre);
    const st = statSync(ruta);
    if (st.isDirectory()) ficherosMd(ruta, acc);
    else if (nombre.endsWith(".md")) acc.push(ruta);
  }
  return acc;
}

function bloques(fichero) {
  const texto = readFileSync(fichero, "utf8");
  const salida = [];
  const re = /```mermaid\n([\s\S]*?)```/g;
  let m;
  while ((m = re.exec(texto)) !== null) {
    // Mermaid cuenta las líneas; se recorta el salto final del bloque.
    salida.push({ codigo: m[1].replace(/\n$/, ""), linea: texto.slice(0, m.index).split("\n").length + 1 });
  }
  return salida;
}

// ── 3. Validar ──────────────────────────────────────────────────
async function main() {
  const version = versionDelSitio();
  if (!version) {
    console.error("✗ No se encuentra la versión de Mermaid en overrides/main.html");
    process.exit(1);
  }

  // jsdom primero: Mermaid necesita un DOM para parsear.
  const { JSDOM } = require("jsdom");
  const dom = new JSDOM("<!DOCTYPE html><body></body>");
  global.window = dom.window;
  global.document = dom.window.document;
  // En Node 22 `navigator` es de solo lectura: se define con descriptor.
  Object.defineProperty(global, "navigator", {
    value: dom.window.navigator,
    configurable: true,
    writable: true,
  });
  for (const clave of ["HTMLElement", "Node", "DOMParser", "Element", "XMLSerializer"]) {
    if (dom.window[clave]) global[clave] = dom.window[clave];
  }

  const instalada = require("mermaid/package.json").version;
  const mermaid = require("mermaid").default;

  console.log(`Mermaid del sitio: ${version}`);
  console.log(`Mermaid instalado: ${instalada}`);
  if (version !== instalada) {
    console.error(
      `✗ El validador no coincide con el sitio. Ejecuta:\n  npm install mermaid@${version} jsdom`
    );
    process.exit(1);
  }

  mermaid.initialize({ startOnLoad: false, securityLevel: "strict" });

  const fallos = [];
  let total = 0;

  for (const fichero of ficherosMd(join(RAIZ, "docs"))) {
    for (const { codigo, linea } of bloques(fichero)) {
      total += 1;
      try {
        await mermaid.parse(codigo);
      } catch (e) {
        const msg = (e && e.message ? e.message : String(e)).split("\n")[0];
        fallos.push({
          fichero: relative(RAIZ, fichero),
          linea,
          msg,
        });
      }
    }
  }

  if (fallos.length) {
    console.error(`\n✗ ${fallos.length} de ${total} diagramas no parsean:\n`);
    for (const f of fallos) {
      console.error(`  ${f.fichero}:${f.linea}  ${f.msg}`);
    }
    process.exit(1);
  }

  console.log(`\n✓ ${total} diagramas parsean con Mermaid ${version}`);
}

main().catch((e) => {
  console.error("Error ejecutando el validador:", e);
  process.exit(1);
});
