---
description: "Capítulo 07 del Libro del Desarrollador Web: 07 — Git y control de versiones. Aprende paso a paso con ejemplos, ejercicios y quizzes."
---
# 07 — Git y control de versiones

!!! abstract "Qué vas a aprender"
    - Qué es el control de versiones y por qué es imprescindible.
    - Los comandos básicos de Git.
    - Cómo trabajar con ramas.
    - Cómo conectar con GitHub.
    - Resolver conflictos.

---

## 🌳 ¿Qué es Git?

**Git** es un sistema de control de versiones distribuido. Guarda un historial de todos los cambios de un proyecto, permite volver atrás, trabajar en paralelo con otras personas y fusionar cambios sin perder nada.

!!! quote "Sin Git, estás perdido"
    Si alguna vez has tenido archivos como `proyecto-final-v2-ahora-si-que-si.docx`, Git es la solución. Un solo historial, todos los cambios, sin duplicados.

---

## ⚙️ Configuración inicial

```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tu@email.com"
git config --global init.defaultBranch main
git config --global core.editor "code --wait"
```

Esto se hace **una sola vez** en cada equipo.

---

## 📦 Comandos básicos

| Comando | Uso |
| :--- | :--- |
| `git init` | Inicializar un repositorio |
| `git clone <url>` | Clonar un repositorio remoto |
| `git status` | Ver el estado de los archivos |
| `git add <file>` | Añadir al staging |
| `git add .` | Añadir todo |
| `git commit -m "mensaje"` | Crear un commit |
| `git log --oneline` | Ver el historial compacto |
| `git diff` | Ver cambios sin stage |
| `git diff --staged` | Ver cambios en stage |

---

## 🔄 El flujo básico

```bash
# 1. Ver qué ha cambiado
git status

# 2. Añadir cambios al staging
git add archivo.txt

# 3. Crear un commit con un mensaje descriptivo
git commit -m "feat: añadir página de contacto"

# 4. Subir la rama de trabajo al repositorio remoto
git push -u origin mi-rama
```

Antes de este ejemplo, sitúate en tu rama de trabajo (por ejemplo, `git switch -c mi-rama`). Sustituye `mi-rama` por su nombre. En un proyecto compartido, abre una propuesta de cambios (*pull request*) y espera la revisión y las comprobaciones acordadas antes de fusionarla; no hagas `push` directo a la rama principal si está protegida.

```mermaid
flowchart LR
  A[Editar archivos] --> B[Revisar con git status y git diff]
  B --> C[Preparar con git add]
  C --> D[Guardar con git commit]
  D --> E[Subir rama con git push]
  E --> F[Abrir propuesta y revisar]
  F --> G[Fusionar cuando corresponda]
```

El diagrama muestra el recorrido desde los cambios locales hasta una revisión; **subir una rama no equivale a publicarla**.

!!! tip "Buenos mensajes de commit"
    - `feat:` nueva funcionalidad
    - `fix:` corrección de bug
    - `docs:` cambios en documentación
    - `style:` cambios de formato (no afectan al comportamiento)
    - `refactor:` reestructuración sin cambiar comportamiento
    - `test:` añadir o modificar tests

---

## 🌿 Ramas

Las **ramas** permiten trabajar en paralelo sin afectar a `main`.

```bash
# Crear y cambiar a una rama nueva
git checkout -b feature/nueva-funcionalidad

# Ver todas las ramas
git branch

# Cambiar de rama
git checkout main

# Fusionar una rama en la actual
git merge feature/nueva-funcionalidad

# Eliminar una rama (ya fusionada)
git branch -d feature/nueva-funcionalidad
```

| Comando | Uso |
| :--- | :--- |
| `git branch` | Listar ramas |
| `git branch nombre` | Crear rama |
| `git checkout nombre` | Cambiar de rama |
| `git checkout -b nombre` | Crear y cambiar |
| `git merge rama` | Fusionar rama en la actual |
| `git branch -d rama` | Eliminar rama |

---

## ☁️ GitHub

**GitHub** es una plataforma para alojar repositorios Git y colaborar.

```bash
# Conectar un repo local con GitHub
git remote add origin https://github.com/usuario/repo.git

# Subir la rama main por primera vez
git push -u origin main

# Descargar cambios
git pull origin main

# Ver remotos configurados
git remote -v
```

!!! tip "Pull Requests"
    En GitHub, un **Pull Request (PR)** es una propuesta de fusionar los cambios de una rama en otra. Permite revisar el código, comentar y aprobar antes de fusionar.

---

## ⚔️ Resolver conflictos

Un **conflicto** ocurre cuando dos ramas modifican la misma línea de un archivo. Git no sabe cuál elegir y te pide que decidas tú.

```text
<<<<<<< HEAD
tu versión
=======
versión de la otra rama
>>>>>>> feature/otra-rama
```

Para resolverlo:

1. Abre el archivo y elige la versión correcta (o combina ambas).
2. Elimina las marcas `<<<<<<<`, `=======`, `>>>>>>>`.
3. `git add archivo`
4. `git commit`

!!! warning "No entres en pánico"
    Los conflictos son normales. Si hay una fusión en curso y quieres cancelarla, `git merge --abort` intenta volver al estado previo a esa fusión; puede fallar si había cambios sin guardar. No des por hecho que Git conserva todos los cambios no confirmados: antes de una operación arriesgada, revisa `git status` y guarda una copia de lo que no quieras perder.

---

## ↩️ Deshacer cambios

```bash
# Descartar cambios sin stage (revisa antes: no conserva esos cambios)
git restore archivo.txt

# Quitar del stage
git restore --staged archivo.txt

# Deshacer el último commit (mantiene los cambios)
git reset HEAD~1

# Deshacer el último commit (elimina los cambios)
git reset --hard HEAD~1

# Revertir un commit concreto (crea otro commit)
git revert <hash>
```

!!! warning "Cuidado con --hard"
    `git restore archivo.txt` descarta los cambios no preparados de ese archivo. `git reset --hard` también descarta cambios de archivos rastreados y mueve la rama. Los cambios no confirmados pueden perderse definitivamente; algunos commits anteriores podrían recuperarse con `git reflog`, pero no es una garantía. Haz una copia y evita reescribir commits compartidos.

---

## 🧰 Stash

El **stash** guarda cambios temporalmente para que puedas cambiar de rama sin commitear.

```bash
git stash              # guardar cambios
git stash list         # listar stashes
git stash pop          # recuperar y eliminar
git stash apply        # recuperar sin eliminar
git stash drop         # eliminar un stash
```

---

## 🛠️ Git en acción: flujo con ramas y revisión

Muchos equipos combinan ramas de trabajo, **pull requests**, revisión de código e **integración continua**. El siguiente ejemplo es una simulación: adapta el nombre de la rama principal y las reglas al repositorio en el que trabajes.

### 1. Se crea la rama desde main actualizada

```bash
git checkout main
git pull origin main
git switch -c feat/edicion-perfil
```

### 2. Work, commit and push

```bash
# Cambios locales en src/perfil.html
git add src/perfil.html
git commit -m "feat(perfil): formulario de edición de usuario"
git push -u origin feat/edicion-perfil
```

### 3. Se abre el PR en GitHub con una plantilla

```markdown
## Cambio
Añade el formulario de edición de perfil en `perfil.html`.

## Por qué
Hasta ahora, cambiar el nombre o el avatar obligaba a abrir un issue.

## Cómo lo pruebo
1. Abre `perfil.html` con tu cuenta.
2. Cambia el nombre y guarda.
3. Recarga: el nombre nuevo sigue ahí.
```

---

## 🧠 Pon a prueba tus conocimientos

<div class="quiz" data-quiz="capitulo-7">
<div class="quiz-question">
<p><strong>1.</strong> ¿Qué comando crea un commit?</p>
<button class="quiz-option" data-opt="a">A) git add</button>
<button class="quiz-option" data-opt="b" data-correct="true">B) git commit -m "mensaje"</button>
<button class="quiz-option" data-opt="c">C) git push</button>
</div>
<div class="quiz-question">
<p><strong>2.</strong> ¿Qué comando crea y cambia a una rama nueva?</p>
<button class="quiz-option" data-opt="a" data-correct="true">A) git checkout -b nombre</button>
<button class="quiz-option" data-opt="b">B) git branch nombre</button>
<button class="quiz-option" data-opt="c">C) git merge nombre</button>
</div>
<div class="quiz-question">
<p><strong>3.</strong> ¿Qué comando sube los cambios al repositorio remoto?</p>
<button class="quiz-option" data-opt="a">A) git pull</button>
<button class="quiz-option" data-opt="b">B) git commit</button>
<button class="quiz-option" data-opt="c" data-correct="true">C) git push</button>
</div>
</div>

---

## 🧾 Resumen

Lo que te llevas de este capítulo:

- Qué es el control de versiones y por qué no se trabaja sin él.
- Los comandos que usarás el 95 % del tiempo: `status`, `add`, `commit`, `push`, `pull`.
- Ramas y conflictos: cómo resolverlos sin miedo.

!!! quote "Si solo te llevas una idea"
    Haz commits pequeños y con mensaje. Un commit gigante es un commit que nadie puede revisar ni revertir.

---

## 📢 Comparte este capítulo

<div class="share-buttons">
<a class="share-btn share-btn--twitter" href="https://twitter.com/intent/tweet?text=Cap%C3%ADtulo%207%3A%20Git%20y%20control%20de%20versiones&url=https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F07-git%2F" target="_blank" rel="noopener">Twitter</a>
<a class="share-btn share-btn--linkedin" href="https://www.linkedin.com/sharing/share-offsite/?url=https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F07-git%2F" target="_blank" rel="noopener">LinkedIn</a>
<a class="share-btn share-btn--whatsapp" href="https://wa.me/?text=Cap%C3%ADtulo%207%3A%20Git%20y%20control%20de%20versiones%20https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F07-git%2F" target="_blank" rel="noopener">WhatsApp</a>
<button class="share-btn share-btn--copy" data-copy-url="https://libro.urukais.com/capitulos/07-git/" aria-label="Copiar enlace">Copiar enlace</button>
</div>

---

## ➡️ Siguiente paso

[Ir al Capítulo 8 — Consumo de APIs con fetch](08-apis.md){ .md-button .md-button--primary }
[Volver al índice](../index.md){ .md-button }
