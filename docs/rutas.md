---
description: "Cuatro rutas guiadas para aprender desarrollo web con el Libro del Desarrollador Web: 30 días, cambio a frontend, full-stack y por proyecto, con capítulos, tiempo y entregable."
---
# 🧭 Rutas de aprendizaje

!!! quote "No leas el libro entero. Lee el trozo que necesitas."
    El libro tiene 38 capítulos. Nadie los lee todos seguidos: tú tienes un objetivo y un tiempo. Esta página convierte el temario en **cuatro itinerarios concretos**, cada uno con los capítulos que necesitas, lo que deberías traer sabido, cuánto se tarda y qué tienes que ser capaz de hacer al terminar.

!!! tip "Si es tu primera vez aquí"
    Empieza por la **[Ruta de 30 días](#ruta-de-30-dias)**. Es la única que asume cero conocimiento y la única que está pensada para hacerse un poco cada día.

---

## 🎯 ¿Cuál es tu ruta?

| Quiero… | Ruta | Tiempo real | Capítulos | Entregable |
| :--- | :--- | :--- | :--- | :--- |
| Empezar de cero | [🟢 30 días](#ruta-de-30-dias) | 30 días × 1 h | 01–10 | Portfolio publicado |
| Pasar a frontend | [🔵 Cambio a frontend](#ruta-cambio-a-frontend) | 8–10 semanas | 04, 11–18, 26 | App con tests y TypeScript |
| Hacer el backend también | [🟣 Full-stack](#ruta-full-stack) | 12–16 semanas | 19–20, 34–35 | API desplegada con login |
| Solo quiero construir algo | [🟠 Por proyecto](#ruta-por-proyecto) | 1–4 semanas | según caso | Lo que hayas elegido |

---

## 🟢 Ruta de 30 días

**Para quién:** nunca has programado, o tocaste HTML hace años y no te acuerdas.
**Prerrequisitos:** ninguno. Saber usar el navegador y descomprimir un ZIP.
**Tiempo:** 1 hora al día durante 30 días. Si algún día te quedas atascado, no fuerces: repite el capítulo al día siguiente.
**Qué necesitas:** un navegador y un editor de texto. El capítulo 01 se lee en el navegador, sin instalar nada.

### Semanas 1–2: los cimientos

| Días | Capítulo | Qué haces | Ejercicio |
| :--- | :--- | :--- | :--- |
| 1–2 | [01 — Introducción al desarrollo web](capitulos/01-introduccion.md) | Entender cómo funciona la web y qué hace cada pieza | [Ejercicio 01](ejercicios/01-introduccion.md) |
| 3–5 | [02 — HTML básico](capitulos/02-html-basico.md) | Escribir tu primera página con etiquetas semánticas | [Ejercicio 02](ejercicios/02-html-basico.md) |
| 6–9 | [03 — CSS básico](capitulos/03-css-basico.md) | Dar estilo: selectores, colores, tipografía, cajas | [Ejercicio 03](ejercicios/03-css-basico.md) |
| 10–13 | [04 — JavaScript esencial](capitulos/04-javascript.md) | Variables, funciones, DOM y eventos | [Ejercicio 04](ejercicios/04-javascript.md) |
| 14 | — | **Pausa.** Vuelve a lo que no te salió | — |

### Semanas 3–4: publicar algo real

| Días | Capítulo | Qué haces | Ejercicio |
| :--- | :--- | :--- | :--- |
| 15–16 | [05 — Diseño responsive](capitulos/05-responsive.md) | Que se vea bien en móvil, no solo en tu pantalla | [Ejercicio 05](ejercicios/05-responsive.md) |
| 17–18 | [06 — Formularios HTML](capitulos/06-formularios.md) | Recoger datos con validación nativa | [Ejercicio 06](ejercicios/06-formularios.md) |
| 19–20 | [07 — Git y control de versiones](capitulos/07-git.md) | Guardar versiones y subir el proyecto a GitHub | [Ejercicio 07](ejercicios/07-git.md) |
| 21–23 | [08 — Consumo de APIs con fetch](capitulos/08-apis.md) | Traer datos reales a tu página | [Ejercicio 08](ejercicios/08-apis.md) |
| 24–25 | [09 — Despliegue y hosting](capitulos/09-despliegue.md) | Que tu web tenga una URL pública | [Ejercicio 09](ejercicios/09-despliegue.md) |
| 26–30 | [10 — Proyecto final: portfolio](capitulos/10-proyecto-final.md) | Montar el portfolio con todo lo aprendido | [Ejercicio 10](ejercicios/10-proyecto-final.md) |

### Lo has conseguido cuando…

- [ ] Tienes una URL pública (`tunombre.netlify.app` vale) donde se ve tu portfolio.
- [ ] El portfolio se ve bien en un móvil real, no solo en el emulador.
- [ ] Sabes explicar qué hace cada línea de tu `index.html` sin mirar el capítulo.
- [ ] Has hecho commit y push sin copiar los comandos.

### Si te sobra tiempo al terminar

El siguiente salto natural es la [Ruta de cambio a frontend](#ruta-cambio-a-frontend), empezando por el capítulo 11 (CSS moderno). No hace falta que hagas la parte de repaso.

---

## 🔵 Ruta: cambio a frontend

**Para quién:** ya programas (backend, móvil, datos, otro lenguaje) y quieres pasar a frontend moderno. Sabes programar, pero no el ecosistema del navegador.
**Prerrequisitos:** saber qué es una variable, una función y un array. No hace falta saber JavaScript.
**Tiempo:** 8–10 semanas a 5–6 horas por semana.
**Qué necesitas:** Node.js instalado y ganas de tocar la terminal.

### Fase 1 — Repaso selectivo (1 semana)

No leas los capítulos enteros: ve a los apartados que necesites.

| Capítulo | Qué mirar | Salta si… |
| :--- | :--- | :--- |
| [04 — JavaScript esencial](capitulos/04-javascript.md) | DOM, eventos, `addEventListener` | Ya has tocado el DOM |
| [05 — Diseño responsive](capitulos/05-responsive.md) | Media queries, mobile-first | Sabes qué es el viewport |
| [06 — Formularios](capitulos/06-formularios.md) | Validación nativa | Ya usas `required` y `type` |
| [07 — Git](capitulos/07-git.md) | Flujo con ramas y PR | Ya trabajas con ramas |

### Fase 2 — La técnica (4–5 semanas)

| Capítulo | Por qué es clave |
| :--- | :--- |
| [11 — CSS moderno](capitulos/11-css-moderno.md) | Variables, Grid, `:has()`, container queries |
| [12 — JavaScript asíncrono](capitulos/12-javascript-asincrono.md) | Promesas y event loop: donde tropieza todo el mundo |
| [13 — Módulos y bundlers](capitulos/13-modulos-bundlers.md) | `import`/`export` y por qué existe Vite |
| [15 — TypeScript desde cero](capitulos/15-typescript.md) | El que más te van a pedir en una entrevista |
| [14 — Accesibilidad web](capitulos/14-accesibilidad.md) | No es opcional: es parte del trabajo |

### Fase 3 — Calidad (2 semanas)

| Capítulo | Por qué |
| :--- | :--- |
| [16 — Testing](capitulos/16-testing.md) | Vitest y Testing Library, sin teoría de más |
| [17 — Rendimiento](capitulos/17-rendimiento.md) | Core Web Vitals: lo que mide tu jefe |
| [18 — Arquitectura frontend](capitulos/18-arquitectura.md) | Cómo se organiza una app que crece |

### Fase 4 — Seguridad mínima (3 días)

| Capítulo | Qué sacar |
| :--- | :--- |
| [26 — Seguridad](capitulos/26-seguridad.md) | XSS, CSRF y qué NO meter en el frontend |

### Lo has conseguido cuando…

- [ ] Tienes una app pequeña en TypeScript, con al menos 3 componentes y estado.
- [ ] Tiene tests: al menos uno de componente y uno de lógica.
- [ ] Pasa Lighthouse con accesibilidad por encima de 90.
- [ ] Sabes explicar la diferencia entre `let`, `const` y por qué `var` sobra.

---

## 🟣 Ruta: full-stack

**Para quién:** ya haces frontend y quieres dejar de depender de un backend ajeno para tus proyectos.
**Prerrequisitos:** haber terminado la [ruta de frontend](#ruta-cambio-a-frontend) o tener su nivel.
**Tiempo:** 12–16 semanas a 6 horas por semana.
**Qué necesitas:** Docker instalado (lo usarás en el capítulo 34).

| Fase | Capítulos | Qué construyes |
| :--- | :--- | :--- |
| API y datos | [19 — Fullstack con Node](capitulos/19-fullstack-node.md) | Servidor Express, rutas, middleware, Prisma |
| Despliegue real | [20 — DevOps](capitulos/20-devops.md) | CI/CD con GitHub Actions |
| Contenedores | [34 — Docker](capitulos/34-docker.md) | Dockerfile multi-stage para tu app |
| Datos flexibles | [35 — GraphQL](capitulos/35-graphql.md) | Schema, queries y mutaciones |
| Escala | [36 — Micro-frontends](capitulos/36-micro-frontends.md) | Cuándo partirlo… y cuándo no |
| Seguridad | [38 — Seguridad avanzada](capitulos/38-seguridad-avanzada.md) | OWASP, CSP, autenticación |

!!! warning "Lo que esta ruta NO te da"
    No hay capítulo dedicado a bases de datos relacionales (SQL), a colas de mensajes ni a observabilidad. El 19 toca Prisma como introducción. Si tu objetivo es trabajar de backend, esto es el principio, no el final.

### Lo has conseguido cuando…

- [ ] Tienes una API desplegada, no solo en `localhost`.
- [ ] Tiene autenticación: registro, login y rutas protegidas.
- [ ] Los datos persisten en una base de datos real.
- [ ] El despliegue es automático al hacer push (y no a mano).

---

## 🟠 Ruta: por proyecto

**Para quién:** no quieres un itinerario completo, quieres construir algo concreto y aprender mientras lo haces.
**Cómo funciona:** eliges el entregable, esta es la lista de capítulos que necesitas, y el resto del libro puede esperar.

### “Quiero mi web personal”

| Paso | Dónde |
| :--- | :--- |
| 1. Estructura y contenido | [02 — HTML básico](capitulos/02-html-basico.md) |
| 2. Estilos | [03 — CSS básico](capitulos/03-css-basico.md) |
| 3. Que se vea en móvil | [05 — Diseño responsive](capitulos/05-responsive.md) |
| 4. Publicarla | [09 — Despliegue](capitulos/09-despliegue.md) |
| 5. Hacerla bien | [10 — Proyecto final](capitulos/10-proyecto-final.md) |

**Tiempo:** 1–2 semanas. **Entregable:** una URL con tu web y un repo en GitHub.

### “Quiero una app que consuma datos de una API”

| Paso | Dónde |
| :--- | :--- |
| 1. JavaScript que funcione | [04 — JavaScript esencial](capitulos/04-javascript.md) |
| 2. Pedir datos | [08 — Consumo de APIs](capitulos/08-apis.md) |
| 3. Sin callbacks infernales | [12 — JavaScript asíncrono](capitulos/12-javascript-asincrono.md) |
| 4. Organizar el código | [13 — Módulos y bundlers](capitulos/13-modulos-bundlers.md) |
| 5. Publicarla | [09 — Despliegue](capitulos/09-despliegue.md) |

**Tiempo:** 2–3 semanas. **Entregable:** una app que muestra datos reales y gestiona los errores.

### “Quiero prepararme para entrevistas”

| Tema que te van a preguntar | Capítulo |
| :--- | :--- |
| JavaScript: `this`, closures, event loop | [04](capitulos/04-javascript.md) y [12](capitulos/12-javascript-asincrono.md) |
| CSS: Grid vs Flexbox, especificidad | [11 — CSS moderno](capitulos/11-css-moderno.md) |
| TypeScript | [15 — TypeScript](capitulos/15-typescript.md) |
| Testing | [16](capitulos/16-testing.md) y [31 — E2E](capitulos/31-testing-e2e.md) |
| Seguridad básica | [26 — Seguridad](capitulos/26-seguridad.md) |
| Arquitectura y decisiones | [18 — Arquitectura](capitulos/18-arquitectura.md) |

**Extra:** en [Entrevistas](entrevistas.md) hay preguntas reales con su respuesta razonada.

**Tiempo:** 3–4 semanas. **Entregable:** poder responder en voz alta, sin leer, a una pregunta de cada tema.

### “Quiero montar una PWA instalable”

| Paso | Dónde |
| :--- | :--- |
| 1. Base | [02](capitulos/02-html-basico.md), [03](capitulos/03-css-basico.md) y [04](capitulos/04-javascript.md) |
| 2. Manifest y service worker | [22 — PWA](capitulos/22-pwa.md) |
| 3. Caché y offline | [17 — Rendimiento](capitulos/17-rendimiento.md) |
| 4. Desplegar con HTTPS | [09 — Despliegue](capitulos/09-despliegue.md) |

**Tiempo:** 1–2 semanas. **Entregable:** una app instalable en el móvil que abre sin conexión.

---

## 📏 Cómo medir tu avance

Tres señales de que vas bien, en orden de importancia:

1. **Terminas los ejercicios sin copiar la solución.** Si necesitas mirarla, es normal; si la necesitas siempre, repite el capítulo.
2. **Puedes explicarlo a alguien.** Si no puedes contarlo con tus palabras, no lo has entendido.
3. **Tienes algo publicado.** Un proyecto en una URL vale más que diez capítulos leídos.

!!! tip "Tu progreso, en el libro"
    La página [Mis logros](logros.md) guarda los capítulos completados y los quizzes superados en tu navegador. No hay cuenta ni servidor: se queda en tu equipo.

---

## ❓ Dudas frecuentes

!!! question "¿Puedo saltarme capítulos?"
    Sí, para eso están las rutas. Lo único que no conviene saltarse es el 02 (HTML) y el 04 (JavaScript) si vas a escribir código: todo lo demás se apoya en ellos.

!!! question "¿Cuánto se tarda de verdad?"
    Los tiempos son de alguien que estudia solo y compagina. Si le dedicas 3 horas al día, divide entre tres. Si un capítulo te lleva el doble, no vas mal: vas normal.

!!! question "¿Y si no sé qué ruta elegir?"
    Empieza por la de 30 días. En la primera semana sabrás si te sobra o te falta base, y cambiar de ruta a mitad no rompe nada.

!!! question "No hay ruta de backend puro"
    Es cierto: el libro está centrado en la web desde el navegador. El capítulo [19](capitulos/19-fullstack-node.md) es la puerta, pero un backend serio necesita SQL, colas, caché y observabilidad, que aquí no están.
