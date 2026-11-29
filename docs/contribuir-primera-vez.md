# 🚀 Tu primera contribución en 15 minutos

!!! quote "Sí, en serio: 15 minutos"
    No hace falta saber programar para empezar. Esta página es un camino corto: eliges una tarea, la haces, abres un Pull Request y alguien te la revisa. Si algo no cuadra, se pregunta en el [issue](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new/choose) y se arregla.

---

## Elige tu tarea

| Tarea | Tiempo | ¿Hace falta programar? | Dificultad |
| :--- | :--- | :--- | :--- |
| Corregir una errata | 5 min | No | 🟢 |
| Reportar un enlace roto | 5 min | No | 🟢 |
| Mejorar una explicación confusa | 15 min | No | 🟢 |
| Añadir un recurso al apéndice | 15 min | No | 🟢 |
| Proponer un ejercicio | 15 min | No | 🟡 |
| Arreglar la accesibilidad de un componente | 30 min | Sí (HTML/CSS) | 🟡 |
| Escribir un ejercicio completo | 1–2 h | Sí | 🟠 |

!!! tip "La opción más rápida: una errata"
    Una tilde que falta, una palabra repetida, un `docker run` que en realidad es `docker compose up`. Abajo tienes el proceso exacto, con los comandos copiables.

---

## Camino A: corregir una errata en 5 pasos

### 1. Encuentra la errata

Leyendo el libro, como harías normalmente. Cuando veas algo raro, apunta la página.

### 2. Abre la issue

Ve a [Nuevas issues](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new/choose) y elige **✏️ Errata**. Rellena la página y la frase. Este paso es opcional si prefieres ir directo al PR, pero ayuda a que no dupliquemos trabajo.

### 3. Edita el fichero en GitHub

No hace falta clonar nada. En la página del capítulo en el sitio hay un icono de lápiz (✏️) que lleva al fichero exacto. También puedes buscarlo en el repositorio:

```text
docs/
├── capitulos/       ← los 38 capítulos (02-html-basico.md, 15-typescript.md…)
├── ejercicios/      ← los 38 ejercicios
├── proyectos/       ← los proyectos guiados
└── apendices/       ← glosario, chuletas, recursos
```

Pulsa el lápiz, corrige, y abajo elige **Create a new branch for this commit and start a pull request**.

### 4. Escribe el mensaje del commit

```text
docs: corrige errata en el capítulo 15

«interfaz» estaba escrito «interfáz».
```

Formato: `docs: qué haces` en una línea, y el detalle debajo. En español, en imperativo.

### 5. Abre el Pull Request

GitHub te lo propone al crear la rama. En la descripción, una línea basta: qué cambiaste y dónde. La CI compila el sitio automáticamente; si algo falla, lo verás en el propio PR y lo comentamos.

---

## Camino B: reportar un enlace roto

Es la contribución de 5 minutos que más se agradece. El proyecto comprueba los enlaces una vez por semana, pero un enlace puede morir cualquier día.

1. Copia la URL de la página donde está el enlace roto.
2. Abre una [errata](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new/choose) con la página y el enlace.
3. Si conoces el enlace correcto, dilo: ahorras una búsqueda.

---

## Camino C: proponer un ejercicio (15 minutos)

Los capítulos **31 a 38** todavía no tienen ejercicio asociado. Es el hueco más grande del libro ahora mismo.

Abre una [propuesta de ejercicio](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new/choose) con:

- **Capítulo** al que pertenece.
- **Objetivo**: qué debe saber hacer quien lo termine, en una frase.
- **Enunciado**: dos o tres pasos concretos.
- **Tiempo estimado**.

No hace falta escribir la solución. Con el enunciado ya podemos crear la issue y que alguien la complete.

---

## Cómo comprobar tus cambios antes de enviarlos

Si clonaste el repositorio (en vez de editar en GitHub), reproduce lo mismo que ejecuta la CI:

```bash
mkdocs build --strict            # el sitio compila sin avisos
python -m unittest discover -s tests   # enlaces y anclas intactos
python scripts/orquestador.py qa       # contratos de contenido
```

Si los tres pasan en tu máquina, pasarán en la CI.

!!! warning "Nunca hagas push a `master`"
    Crea siempre una rama (`git checkout -b docs/mi-cambio`) y abre un Pull Request. `master` está protegida y además todos los cambios pasan revisión.

---

## El tono del libro

Antes de escribir, dos minutos de contexto para que tu texto encaje:

| Sí | No |
| :--- | :--- |
| Tuteo: «abre la consola» | «Abra la consola» |
| Español de España | Mezcla de «computadora» y «ordenador» |
| Ejemplos que se ejecutan copiando y pegando | Fragmentos que no compilan |
| «Esto falla porque…» | «Esto es trivial» |
| Código con el lenguaje declarado (```` ```js ````) | Bloques sin lenguaje |

Más detalle en [CONTRIBUTING.md](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/blob/master/CONTRIBUTING.md).

---

## Qué pasa después

1. Se revisa tu PR (normalmente en pocos días).
2. Si hace falta un cambio, se comenta en el PR: no es un examen.
3. Al fusionarse, apareces en [Agradecimientos](agradecimientos.md).

Y si algo de esta página no funciona, eso también es una errata. Dínoslo.
