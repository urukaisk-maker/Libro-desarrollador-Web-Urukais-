---
description: "Diario de desarrollo del Libro del Desarrollador Web: decisiones técnicas, errores y lo que hay detrás de cada entrega."
---
# 📰 Diario de Desarrollo

!!! quote "El detrás de escena"
    Un espacio para compartir notas, ideas, decisiones técnicas y el proceso de creación de este libro. Sin filtros, sin marketing: lo que funciona, lo que no, y por qué.

---

## 📘 30 de Noviembre, 2026 — Aprender desarrollo web desde cero, en español {#aprender-desarrollo-web-desde-cero}

![Cartel del Libro del Desarrollador Web de Urukais: gratis, en español y con código que se ejecuta](assets/portada-libro-urukais-2026-11-30.png){ width="540" height="675" loading="lazy" }

*Una invitación a aprender desarrollo web desde cero, en español y a tu ritmo.*

Aprender desarrollo web no debería depender de tener experiencia previa ni de pagar un curso. El **Libro del Desarrollador Web** propone un recorrido en español que empieza por HTML, CSS y JavaScript y avanza paso a paso hacia temas más actuales.

La idea es combinar explicaciones claras con ejemplos que puedas probar, para que la teoría no se quede en la página. Puedes leerlo a tu ritmo, desde el ordenador o el móvil, sin crear una cuenta.

El material es gratuito y abierto. Puedes empezar en la [portada del libro](https://libro.urukais.com/), seguir la [ruta de aprendizaje de 30 días](rutas.md#ruta-de-30-dias) o consultar el [índice de capítulos](introduccion.md).

---

## 🧪 29 de Noviembre, 2026 — El día que el libro aprendió a auditarse solo

Hoy no he escrito un capítulo. Hoy he arreglado cosas que estaban publicadas y nadie veía: ni yo, ni los lectores, ni el build.

Ese es el problema de un sitio estático. `mkdocs build --strict` te avisa si un enlace apunta a un fichero que no existe, pero **no te avisa de que hay código Python pegado al final de cinco páginas**. Compila sin quejarse y lo publica.

### 🔍 Lo que encontré mirando de verdad

| Qué | Cuánto | Cómo se colaba |
| :--- | :--- | :--- |
| Código generador pegado al final de 5 páginas | 5 páginas | El script que generó el Markdown acabó dentro del Markdown |
| Anclas rotas en la versión imprimible | 184 | Un bug del plugin al reescribir los IDs |
| Enlaces a `#` (menú que no lleva a ningún sitio) | 16 | Tarjetas y botones sin destino |
| Bloques de código sin lenguaje declarado | 24 | Diagramas ASCII que nadie etiquetó |
| Capítulos sin enlace al siguiente | 10 | Terminaban en los botones de compartir |
| Capítulos sin ejercicio | 8 (31–38) | Nunca se escribieron |
| Capítulos sin resumen final | 38 | Todos |
| Bloques de código abiertos que se tragaban el resto de la página | 5 | Nadie cerró el fence |

Los tres últimos no son errores: son deuda. La diferencia importa. Un enlace roto es un fallo; que falten 8 ejercicios es un proyecto a medias, y eso se decide, no se arregla en un rato.

### 🐛 El bug que más me costó: la página imprimible

`mkdocs-print-site-plugin` coge todas las páginas y las junta en una sola. Para que las anclas internas no choquen, las prefija con el nombre de la página:

```python
# Lo que hace el plugin, en urls.py
match_text.replace(id_text, page_key + "-" + id_text)
```

Suena razonable hasta que el `id` tiene **una sola letra**. El glosario usa `## A`, `## B`, `## C`… Y esa letra también aparece dentro de `id=`:

```html
<!-- Supongamos id="d" -->
<h2 id="d">D</h2>

<!-- Después del reemplazo, 'd' se sustituye también dentro de id= -->
<h2 iapendices-glosario-d="apendices-glosario-d">D</h2>
```

El encabezado se queda **sin `id`**, así que los 184 enlaces «¶» de la versión imprimible apuntan a la nada. La etiqueta sigue viéndose bien en el navegador: por eso pasó desapercibido.

Lo reproduje aislando el plugin en una configuración sin mis hooks, y lo arreglé con un hook propio que repara el atributo. Pero antes escribí un regex que borró 1.396 IDs buenos: sustituía también los `id="..."` sanos. Lo detecté comparando el número de IDs antes y después. **Un arreglo que rompe más de lo que arregla y no da error es lo más peligroso que hay**, así que ahora ese hook tiene un test que construye la página y comprueba que no quede ninguna etiqueta corrupta.

### 🤖 Cinco agentes que no hacían nada

El proyecto tenía cinco agentes de IA en `.claude/agents/`: analista, actualizador, práctica, UI y QA. Estaban escritos, con su prompt y su checklist. Y no se ejecutaban solos.

Así que escribí lo contrario de un agente: un **orquestador determinista** en Python, sin claves de API y sin red, que tarda medio segundo. Cinco comprobaciones, y solo una puede bloquear un PR.

```bash
python scripts/orquestador.py
```

La regla que me parece importante: **la IA puede frenar un cambio, no aprobarlo**. Está escrita en la página de [Gobernanza](gobernanza.md), y el orquestador la respeta: solo `qa` tiene poder de bloqueo. Si mañana otro agente empieza a bloquear por normas que el libro aún no cumple, ningún PR volvería a fusionarse nunca.

### 🕳️ Un bloque de código sin cerrar se come la página

Esta es la peor de todas, y la he encontrado **después** de dar la auditoría por terminada.

Markdown no avisa si te olvidas de cerrar un bloque de código. Todo lo que viene después —párrafos, encabezados, el quiz, los botones de compartir— se convierte en *texto literal dentro del bloque*. La página se ve un poco rara y ya está. No hay error.

Cinco páginas lo tenían:

| Página | Qué se estaba perdiendo |
| :--- | :--- |
| `introduccion.md` | El diagrama de niveles, que nunca se dibujó |
| `roadmap.md` | El gantt de la línea temporal, publicado como texto plano |
| `contribuir.md` | La plantilla de issue, en una admonición con fences mal cerrados |
| `capitulos/07-git.md` | El quiz entero del capítulo 7 y el enlace al capítulo 8 |
| `capitulos/17-rendimiento.md` | El quiz del capítulo 17 y el ejemplo de `size-adjust` |

En el 07 el estropicio venía de antes: un bloque de plantilla de PR que se llamaba `markdown` y moría en un `Añá` a medias. En el 17, un `@font-face` cortado en `font-ox:`. Los dos estaban publicados así desde hacía semanas.

Lo que más me molesta no es el fallo, es que mi propia auditoría no lo vio. Revisé enlaces, anclas, IDs, bloques sin lenguaje… **todo menos que los bloques estuvieran cerrados**. Así que ahora hay un test que lo comprueba en los dos sentidos: que ningún `.md` deje un bloque abierto y que ningún HTML del sitio publique un fence como texto.

La primera versión del test daba falsos positivos, y eso también enseñó algo: contar fences no sirve. Un bloque de cuatro backticks contiene bloques de tres dentro, y una admonición los lleva indentados. La versión que ha quedado distingue el largo del fence y salta lo que está indentado. Además, una página puede hablar de la convención y escribir ```js dentro de un `<code>`: eso es contenido, no un fallo.

```text
Antes de arreglar:  25 pruebas, 2 en rojo
Después de arreglar: 25 pruebas, 25 en verde
```

### 🔒 Lo que el test no perdona: publicar con el build en verde

El resumen de esta sesión, si alguien la repite:

```bash
mkdocs build --strict    # 0 avisos
python -m unittest discover -s tests   # 25 pruebas, 25 verdes
```

Ninguno de los dos, por separado, habría encontrado lo de arriba. El build en estricto no entiende de fences abiertos; el test de fences no entiende de anclas del plugin de impresión. Hacen falta los dos, y hacen falta los dos en verde antes de fusionar. Eso es todo el sistema de calidad que tiene el libro: dos comandos y una regla de no fusionar en rojo.

### 🎨 Un reproductor de música sin estilos

La página de música tenía tres averías simultáneas: el script no estaba registrado en `mkdocs.yml` (nadie lo cargaba), el audio pasaba por un proxy de Cloudflare que ya no existe, y **no había ni una línea de CSS** para el reproductor. Solo estaba estilado el ecualizador.

Resultado: un buscador que no buscaba, y unos controles con el aspecto por defecto del navegador. Lo he reescrito con tres fuentes públicas de audio y, esta vez, con estilos.

### 📚 Y por fin, rutas

Durante meses el libro fue un catálogo: 38 capítulos y ningún itinerario. Alguien que quiere empezar no necesita el temario, necesita que le digan *qué leer primero, cuánto se tarda y qué tendrá al final*.

Ahora hay cuatro rutas con prerrequisitos, tiempo real, entregable y una checklist de «lo has conseguido cuando…». Y en la de 30 días hay un día 14 de pausa, porque el día que te atascas no se arregla leyendo el capítulo siguiente.

### 💭 Lo que me llevo

- **Lo que compila no es lo que funciona.** El build en estricto atrapa enlaces rotos; no atrapa un script que nadie carga ni una página sin estilos.
- **Escribe la prueba antes de dar algo por arreglado.** Las tres pruebas nuevas del orquestador se validaron reintroduciendo el fallo a propósito.
- **Decir lo que falta también es contenido.** Que la ruta de full-stack diga «aquí no hay SQL» vale más que un temario que promete de todo.

!!! tip "Y mañana"
    Quedan los ejercicios de los capítulos 31 a 38 y el resumen final de los 38 capítulos. Eso ya no lo arregla un script: hay que escribirlo. Lo demás —enlaces, anclas, fences, estilos— ya se revisa solo.

---

## 🚀 18 de Octubre, 2026 — El día que el libro cobró vida

![Mi espacio de trabajo](https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=1200&q=80)
*Mi espacio de trabajo, después de semanas de café y código.*

Hoy es un día especial. Después de semanas de trabajo, el libro ya no es solo una idea. Tiene **36 capítulos**, diagramas interactivos, ejercicios resueltos y hasta un sistema de logros para que aprendas jugando.

La idea nació de mis propias notas. Me di cuenta de que en internet faltaba un recurso en español que no tuviera miedo de hablar de **arquitectura, rendimiento y seguridad**. Quería crear algo que yo mismo hubiera querido leer cuando empecé.

### 🛠️ El stack detrás del libro

Para los curiosos, este libro está construido con:

| Tecnología | Para qué |
| :--- | :--- |
| **MkDocs** | Generador de sitios estáticos basado en Markdown |
| **Material for MkDocs** | El mejor tema que existe, sin discusión |
| **GitHub Pages** | Alojamiento gratuito con dominio personalizado |
| **GitHub Actions** | Despliegue automático en cada `push` a `master` |
| **Giscus** | Comentarios anclados a GitHub Discussions |
| **Mermaid** | Diagramas de arquitectura y flujo en Markdown |
| **FullCalendar** | Calendario de eventos de la agenda |
| **Google Analytics 4** | Analíticas de visitas (sin cookies de terceros) |

!!! tip "Todo el código es open source"
    Puedes ver el repositorio completo en [GitHub](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-). Cada decisión técnica está documentada en los commits.

### 📊 Números del primer día

- **38 capítulos** publicados
- **7 niveles** de dificultad progresiva
- **32 diagramas** Mermaid
- **38 ejercicios** resueltos
- **5 retos** semanales activos
- **0 €** de coste mensual (todo gratis y open source)

---

## 🧠 15 de Octubre, 2026 — Cuando decidí añadir quizzes

Al principio, el libro era solo texto. Y me di cuenta de que **leer sin practicar no sirve de nada**. Así que me puse a investigar cómo añadir quizzes interactivos sin romper la web.

### ❌ Lo que probé y no funcionó

1. **Google Forms embebidos**: feos, lentos, con marca de Google.
2. **Quiz libraries de NPM**: pesadas, con dependencias que rompían Material.
3. **Iframes externos**: no se adaptaban al modo oscuro.

### ✅ Lo que sí funcionó

Un poco de **JavaScript y CSS puro**. Cada quiz es un bloque HTML con `data-answer` y `data-opt`, y un script global se encarga de validarlo:

```html
<div class="quiz" data-quiz="capitulo-1">
  <div class="quiz-question" data-answer="b">
    <p>¿Cuáles son los tres pilares del desarrollo web?</p>
    <button class="quiz-option" data-opt="a">A) Python, Java y C++</button>
    <button class="quiz-option" data-opt="b">B) HTML, CSS y JavaScript</button>
    <button class="quiz-option" data-opt="c">C) React, Vue y Angular</button>
  </div>
</div>
```

Y el script que lo valida, en un fichero aparte (no pegado al final del artículo):

```javascript
document.querySelectorAll('.quiz-question').forEach(function (q) {
  var answer = q.dataset.answer;
  q.querySelectorAll('.quiz-option').forEach(function (btn) {
    btn.addEventListener('click', function () {
      if (q.dataset.done) return;
      if (btn.dataset.opt === answer) {
        btn.classList.add('is-correct');
        q.dataset.done = '1';
      } else {
        btn.classList.add('is-wrong');
      }
    });
  });
});
```
