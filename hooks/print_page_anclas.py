"""
hooks/print_page_anclas.py
==========================

Arregla los enlaces "¶" (headerlink) de la página imprimible.

El plugin `mkdocs-print-site-plugin` concatena todos los capítulos en
`print_page/index.html`, pero deja los `headerlink` de cada capítulo apuntando
a IDs compuestos (p. ej. `#capitulos-01-introduccion-01-introduccion`), mientras
que en el HTML final el `<h1>` conserva su ID original
(`01-introduccion-al-desarrollo-web`). Resultado: los 184 enlaces "¶" de la
versión imprimible no llevan a ningún sitio.

Este hook reescribe cada `href` de la página imprimible al ID real del
encabezado más cercano, buscando primero por ID compuesto y, si no existe, por
el sufijo del ID de sección.

Se ejecuta en `on_post_build` para trabajar sobre el HTML definitivo.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote, urlparse

from bs4 import BeautifulSoup

ANCLA = re.compile(r"^#(.+)$")

# Bug de mkdocs-print-site-plugin al construir los IDs de las secciones.
#
# `urls.update_anchor_ids()` hace:
#     page_html.replace(match_text, match_text.replace(id_text, page_key + "-" + id_text))
# Si el id es corto (p. ej. `id="d"`), esa letra también aparece dentro de `id=`
# y el resultado sale corrupto:  <h2 i<page_key>-d="<page_key>-d">
# El atributo deja de llamarse `id`, así que el encabezado pierde su ancla.
# Aquí reconstruimos `id="..."` a partir del valor del atributo.
CORRUPTO = re.compile(r'<(\w+) (i[a-zA-Z][^=]*)="([^"]*)">')


def _es_corrupto(etiqueta: str, atributo: str, valor: str) -> bool:
    """
    Distingue el atributo real `id` del corrupto.

    El bug produce nombres como `id`, `iapendices-glosario-d`, `icapitulos-07-git-d`...
    Nunca empieza por `id=`, así que cualquier atributo que sea exactamente `id`
    o que empiece por `id` + otro carácter es HTML válido y se respeta.
    """
    if atributo == "id":
        return False
    # Corrupto típico: el id original empezaba por una letra que se sustituyó,
    # dejando `i` + <page_key>-<id>. Filtramos falsos positivos como `integrity`.
    # El patrón corrupto es `i` + el ID que se estaba procesando.
    if not atributo.startswith("i") or atributo.startswith("id"):
        return False
    # Un ID real nunca contiene `=`; el valor sí es el ID correcto.
    return valor.startswith(("apendices-", "capitulos-", "ejercicios-", "index-", "retos-",
                             "proyectos-", "logros", "print-site-"))


def _reparar_ids_corruptos(html: str) -> tuple[str, int]:
    """<h2 i<page_key>-d="<page_key>-d">  →  <h2 id="<page_key>-d">"""

    reparados = 0

    def arreglar(m):
        nonlocal reparados
        etiqueta, atributo, valor = m.group(1), m.group(2), m.group(3)
        if not _es_corrupto(etiqueta, atributo, valor):
            return m.group(0)
        reparados += 1
        return f'<{etiqueta} id="{valor}">'

    return CORRUPTO.sub(arreglar, html), reparados


def _ids_de_seccion(soup: BeautifulSoup) -> set[str]:
    """IDs de primer nivel que genera el plugin (p. ej. `capitulos-01-introduccion`)."""
    return {
        el["id"]
        for el in soup.find_all(attrs={"id": True})
        if el.name == "section" and el.get("id")
    }


def _arreglar_pagina(html: str) -> tuple[str, int]:
    soup = BeautifulSoup(html, "html.parser")
    ids = {el["id"] for el in soup.find_all(attrs={"id": True}) if el.get("id")}
    secciones = _ids_de_seccion(soup)

    arreglados = 0
    for a in soup.find_all("a", class_="headerlink"):
        href = a.get("href", "")
        m = ANCLA.match(href)
        if not m:
            continue
        destino = m.group(1)
        if destino in ids:
            continue  # ya funciona

        # 1) El ID compuesto acaba en el ID real del encabezado. Se elige el
        #    sufijo MÁS LARGO para no confundir `sobre-el-autor` con
        #    `index-sobre-el-autor` o similar.
        candidatos = sorted(
            (i for i in ids if destino.endswith("-" + i) or i == destino),
            key=len,
            reverse=True,
        )[:1]
        # 2) Si no, quitamos el prefijo de la sección y probamos el resto.
        if not candidatos:
            for seccion in secciones:
                if destino.startswith(seccion + "-"):
                    resto = destino[len(seccion) + 1 :]
                    candidatos = [i for i in ids if i == resto or destino.endswith("-" + resto)]
                    break

        if not candidatos:
            # 3) Último recurso: el encabezado anterior al enlace.
            previo = a.find_previous(
                lambda tag: tag.name in {"h1", "h2", "h3", "h4", "h5", "h6"} and tag.get("id")
            )
            if previo is not None:
                candidatos = [previo["id"]]

        if len(candidatos) == 1 and candidatos[0] != destino:
            a["href"] = "#" + candidatos[0]
            arreglados += 1

    return soup.decode(), arreglados  # `decode()` conserva mejor el original que `str()`




# ── Enlaces a páginas que el plugin no convierte en ancla ────────────────────
# `urls.fix_href_links()` solo reescribe enlaces que empiezan por `<a href="`
# (con comillas dobles y sin atributos intermedios). Los botones de Material
# (`<a class="md-button" href="...">`) y los enlaces con `{:target="_blank"}`
# se quedan como `href="#print_page"` o `href="#ejemplos-hola-mundo"`: apuntan
# a una página, no a una sección, y en la versión imprimible no existen.
ENLACE_ANCLA = re.compile(r"^#(.*)$")


# Páginas `.html` del sitio (no Markdown) que el plugin mete en el índice pero
# no puede incluir en la versión imprimible.
PAGINAS_HTML = {"presentacion": "../presentacion.html"}


def _pagina_html_sin_ancla(enlace) -> str | None:
    """Devuelve la ruta a la página real si el ancla apunta a un `.html` del nav."""
    return PAGINAS_HTML.get(enlace.get("href", "").lstrip("#"))


def _arreglar_enlaces_a_paginas(soup: BeautifulSoup) -> int:
    ids = {el["id"] for el in soup.find_all(attrs={"id": True}) if el.get("id")}
    arreglados = 0

    for a in soup.find_all("a", href=True):
        href = a["href"]
        m = ENLACE_ANCLA.match(href)
        if not m:
            # El plugin print-site genera algunos enlaces a páginas `.html` del
            # nav ya como ruta relativa incorrecta (p. ej.
            # `../contribuir/presentacion.html`) en vez de ancla. Si el último
            # segmento del camino apunta a una de PAGINAS_HTML, se redirige a
            # la ruta real.
            basename = unquote(urlparse(href).path).rsplit("/", 1)[-1]
            if basename in {f"{clave}.html" for clave in PAGINAS_HTML}:
                a["href"] = PAGINAS_HTML[basename[: -len(".html")]]
                arreglados += 1
                continue
            continue
        destino = m.group(1)
        if destino in ids:
            continue

        candidato = None
        # Normaliza: el plugin deja `#.` (índice) y `#print_page` (versión imprimible).
        destino = destino.rstrip(".") or "."
        if destino in ("print_page", "."):
            # Botón "descargar versión imprimible" / "volver al índice":
            # en la versión imprimible ya estamos en el índice.
            candidato = "print-page-toc" if "print-page-toc" in ids else None
        elif destino.startswith("rutas-") and destino not in ids:
            # El plugin prefija las anclas de cada página con su nombre
            # (`#rutas-ruta-de-30-dias`) y luego no siempre traduce el enlace.
            # La página imprimible es plana: el ancla real es la sección sola.
            for candidato_ruta in (destino[len("rutas-"):], "rutas-de-aprendizaje"):
                if candidato_ruta in ids:
                    candidato = candidato_ruta
                    break
        elif destino in ("", "agenda-"):
            candidato = None  # se resuelve abajo por el texto del enlace
        else:
            # `#ejemplos-hola-mundo` → página `ejemplos`; buscamos su sección.
            base = destino.rsplit("-", 1)[0]
            for prefijo in (destino, base):
                if prefijo in ids:
                    candidato = prefijo
                    break
            if candidato is None:
                # La sección de la página es el primer id que empieza por ella.
                pagina = destino.split("-")[0]
                for i in sorted(ids):
                    if i.startswith(pagina + "-"):
                        candidato = i
                        break
        if candidato is None:
            # Un `.html` del sitio no se incluye en la versión imprimible: el
            # índice del plugin lo enlaza con ancla (`#presentacion`), que aquí
            # no existe. Se convierte en enlace absoluto a la página real.
            candidato = _pagina_html_sin_ancla(a)
            if candidato:
                a["href"] = candidato
                arreglados += 1
                continue

        if candidato is None and destino in ("", "."):
            # Volver al índice: en la página imprimible, arriba del todo.
            a["href"] = "#print-page-toc" if "print-page-toc" in ids else "#top"
            arreglados += 1
            continue
        if candidato:
            a["href"] = "#" + candidato
            arreglados += 1
    return arreglados


def on_post_build(config):
    site_dir = Path(config["site_dir"])
    destino = site_dir / "print_page" / "index.html"
    if not destino.is_file():
        print(f"[print_page_anclas] Aviso: no existe {destino}")
        return

    original = destino.read_text(encoding="utf-8")
    original, reparados = _reparar_ids_corruptos(original)
    nuevo, n = _arreglar_pagina(original)
    soup = BeautifulSoup(nuevo, "html.parser")
    paginas = _arreglar_enlaces_a_paginas(soup)
    nuevo = soup.decode()
    if n or paginas or reparados:
        destino.write_text(nuevo, encoding="utf-8")
    print(
        f"[print_page_anclas] {reparados} IDs corruptos, {n} enlaces ¶ "
        f"y {paginas} enlaces a páginas corregidos"
    )
