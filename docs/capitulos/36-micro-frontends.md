---
description: "Capítulo 36 del Libro del Desarrollador Web: 36 — Micro-frontends. Aprende paso a paso con ejemplos, ejercicios y quizzes."
---
# 36 — Micro-frontends

!!! abstract "Qué vas a aprender"
    - Qué son los micro-frontends y cuándo usarlos.
    - Module Federation con Vite.
    - Composición en tiempo de ejecución.
    - Comunicación entre micro-frontends.
    - Ventajas y desventajas.

---

## 🧩 ¿Qué son los micro-frontends?

Los **micro-frontends** dividen una aplicación frontend grande en **aplicaciones más pequeñas e independientes**, que se pueden desarrollar, desplegar y escalar por separado. Es el equivalente frontend de los microservicios.

```text
Monolito frontend:  1 app gigante, 1 equipo, 1 despliegue
Micro-frontends:    N apps pequeñas, N equipos, N despliegues
```

!!! quote "Divide y vencerás (también en frontend)"
    Si tienes 50 desarrolladores trabajando en el mismo repositorio, los conflictos son constantes. Los micro-frontends permiten que cada equipo sea dueño de su parte.

---

## 🎯 ¿Cuándo usar micro-frontends?

| Caso | ¿Micro-frontends? |
| :--- | :--- |
| Equipos grandes (10+ devs) | ✅ |
| Múltiples equipos independientes | ✅ |
| Migración incremental de Angular a React | ✅ |
| Múltiples productos en una plataforma | ✅ |
| Proyecto pequeño (1-3 devs) | ❌ |
| MVP o prototipo | ❌ |
| App con mucha interacción entre partes | ❌ |

---

## ⚡ Module Federation

**Module Federation** (Webpack 5, Vite 5+) permite que una app cargue código de otra en **tiempo de ejecución**, sin duplicar dependencias.

### Host (contenedor)

```javascript
// vite.config.js del host
import { defineConfig } from "vite";
import federation from "@originjs/vite-plugin-federation";

export default defineConfig({
  plugins: [
    federation({
      name: "host",
      remotes: {
        productos: "http://localhost:5001/assets/remoteEntry.js",
        carrito: "http://localhost:5002/assets/remoteEntry.js"
      },
      shared: ["react", "react-dom"]
    })
  ]
});
```

```jsx
import Productos from "productos/Productos";
import Carrito from "carrito/Carrito";

function App() {
  return (
    <div>
      <Productos />
      <Carrito />
    </div>
  );
}
```

### Remote (remoto)

```javascript
// vite.config.js del remote
export default defineConfig({
  plugins: [
    federation({
      name: "productos",
      filename: "remoteEntry.js",
      exposes: {
        "./Productos": "./src/Productos.jsx"
      },
      shared: ["react", "react-dom"]
    })
  ]
});
```

---

## 🔗 Composición en tiempo de ejecución

| Estrategia | Cuándo se compone |
| :--- | :--- |
| **Build time** | Al construir la app (npm packages) |
| **Run time** | Al cargar la app (Module Federation) |
| **Iframes** | Aislamiento total (pero limitado) |
| **Web Components** | Composición nativa |

!!! tip "Empieza simple"
    Si nunca has hecho micro-frontends, empieza con **Web Components** o **iframes**. Module Federation es potente pero complejo.

---

## 📡 Comunicación entre micro-frontends

Los micro-frontends deben comunicarse sin acoplarse. Opciones:

| Estrategia | Cuándo usarla |
| :--- | :--- |
| **Custom Events** | Comunicación simple entre apps |
| **Estado global compartido** | Estado pequeño (usuario, tema) |
| **URL / query params** | Navegación entre apps |
| **Web Components** | Componentes nativos compartidos |
| **Bus de eventos** | Comunicación compleja (EventEmitter) |

```javascript
// App A emite un evento
window.dispatchEvent(new CustomEvent("carrito:add", {
  detail: { productoId: 42 }
}));

// App B lo escucha
window.addEventListener("carrito:add", (e) => {
  console.log("Añadido:", e.detail.productoId);
});
```

!!! warning "Cuidado con el acoplamiento"
    Si dos micro-frontends se comunican mucho, quizá no deberían ser micro-frontends separados. La comunicación excesiva es señal de que el dominio está mal dividido.

---

## ⚖️ Ventajas y desventajas

### Ventajas

- ✅ **Equipos independientes**: cada equipo despliega cuando quiere.
- ✅ **Escalabilidad organizacional**: añadir equipos sin conflictos.
- ✅ **Aislamiento de fallos**: si un micro-frontend cae, los demás siguen.
- ✅ **Migración incremental**: puedes migrar una parte sin reescribir todo.
- ✅ **Tecnologías distintas**: un equipo puede usar React, otro Vue.

### Desventajas

- ❌ **Complejidad**: más repos, más pipelines, más despliegues.
- ❌ **Duplicación**: cada app carga sus dependencias.
- ❌ **Consistencia visual**: hay que compartir el design system.
- ❌ **Rendimiento**: más peticiones, más JS.
- ❌ **Debugging**: más difícil seguir un flujo entre apps.
- ❌ **Testing E2E**: más complejo de automatizar.

---

## 🚀 Ejemplo práctico con Vite + React + Module Federation

A continuación tienes un ejemplo mínimo de cómo montar un host y dos remotos usando Vite 5 y `@originjs/vite-plugin-federation`.

### 1. Estructura del proyecto

```text
my-microfrontend/
├─ host/
│  └─ src/main.jsx
├─ productos/
│  └─ src/Productos.jsx
└─ carrito/
   └─ src/Carrito.jsx
```

### 2. Configuración del **host** (`host/vite.config.js`)

```javascript
import { defineConfig } from "vite";
import federation from "@originjs/vite-plugin-federation";

export default defineConfig({
  plugins: [
    federation({
      name: "host",
      remotes: {
        productos: "http://localhost:5001/assets/remoteEntry.js",
        carrito: "http://localhost:5002/assets/remoteEntry.js",
      },
      shared: ["react", "react-dom"]
    })
  ]
});
```

### 3. Uso de los remotos en el host (`host/src/main.jsx`)

```jsx
import React from "react";
import ReactDOM from "react-dom/client";
import Productos from "productos/Productos";
import Carrito from "carrito/Carrito";

function App() {
  return (
    <div>
      <h1>Tiendita</h1>
      <Productos />
      <Carrito />
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
```

### 4. Configuración de un **remote** (`productos/vite.config.js`)

```javascript
import { defineConfig } from "vite";
import federation from "@originjs/vite-plugin-federation";

export default defineConfig({
  plugins: [
    federation({
      name: "productos",
      filename: "remoteEntry.js",
      exposes: { "./Productos": "./src/Productos.jsx" },
      shared: ["react", "react-dom"]
    })
  ]
});
```

### 5. Componentes remotos (`productos/src/Productos.jsx`)

```jsx
import React from "react";

export default function Productos() {
  return <div>🛍️ Lista de productos</div>;
}
```

Repite una configuración similar para **carrito** cambiando `name`, `filename` y el componente expuesto.

### 6. Ejecutar

```bash
# En tres terminales diferentes
cd host && npm i && npm run dev   # http://localhost:5000
cd productos && npm i && npm run dev   # http://localhost:5001
cd carrito && npm i && npm run dev   # http://localhost:5002
```

Abre `http://localhost:5000` y verás los dos micro‑frontends cargados dinámicamente.

---

## ⚠️ Errores comunes y buenas prácticas

| Error | Por qué ocurre | Solución / buena práctica |
| :--- | :--- | :--- |
| **Duplicar dependencias** | Cada remote incluye sus propias versiones de React. | Marca `react` y `react-dom` como `shared` y usa la misma versión en todos los paquetes. |
| **Versiones incompatibles** | Un remote usa React 17 y otro React 18. | Alinea versiones o usa `singleton: true` en la configuración de federation. |
| **Rutas colisionantes** | Dos remotes exportan `/login`. | Define un namespace (`productos/Login`) o usa Web Components para aislar. |
| **Carga lenta** | Muchos remotes aumentan peticiones HTTP. | Agrupa remotes que se usan siempre juntos o usa **preload** de los assets. |
| **Comunicación excesiva** | Micro‑frontends se pasan muchos eventos. | Reevalúa la frontera del dominio; quizá deberían fusionarse. |
| **Falta de estilo consistente** | Cada equipo tiene su CSS propio. | Centraliza un design system y comparte estilos vía `shared` o mediante un paquete npm. |

### Buenas prácticas rápidas

- **Mantén la API pública mínima**: expón solo los componentes que realmente necesiten otros remotes.
- **Versiona los remotes**: incluye el número de versión en la URL (`/v1/remoteEntry.js`).
- **Automatiza el despliegue**: CI/CD por remote para que cada equipo publique independientemente.
- **Monitorea el bundle**: usa `webpack-bundle-analyzer` o `vite-plugin-visualizer` para detectar duplicados.
- **Pruebas de integración**: escribe tests end‑to‑end que carguen el host y verifiquen que los remotes aparecen.

---

## 🧪 Ejercicio práctico

!!! example "Dos apps, un botón"
    Expón un `BotonCarrito` desde una app remota (Module Federation) y consúmelo desde un host.

    Si el remoto no carga, el host tiene que seguir funcionando y avisar. Nunca pantalla en blanco.

!!! tip "Solución completa"
    El ejercicio resuelto paso a paso está en **[Ejercicio 36 — Dos apps, un botón](../ejercicios/36-micro-frontends.md)**: solución comentada, conceptos clave, retos extra y los errores que se cometen siempre.

---

## 🧠 Pon a prueba tus conocimientos

<div class="quiz" data-quiz="capitulo-36">
<div class="quiz-question">
<p><strong>1.</strong> ¿Qué son los micro-frontends?</p>
<button class="quiz-option" data-opt="a">A) Pequeños componentes de React</button>
<button class="quiz-option" data-opt="b" data-correct="true">B) Apps frontend independientes que se componen</button>
<button class="quiz-option" data-opt="c">C) Microservicios en el backend</button>
</div>
<div class="quiz-question">
<p><strong>2.</strong> ¿Qué herramienta permite compartir código en runtime?</p>
<button class="quiz-option" data-opt="a" data-correct="true">A) Module Federation</button>
<button class="quiz-option" data-opt="b">B) Webpack</button>
<button class="quiz-option" data-opt="c">C) npm</button>
</div>
<div class="quiz-question">
<p><strong>3.</strong> ¿Cuándo NO usar micro-frontends?</p>
<button class="quiz-option" data-opt="a">A) En equipos grandes</button>
<button class="quiz-option" data-opt="b">B) En migraciones incrementales</button>
<button class="quiz-option" data-opt="c" data-correct="true">C">En proyectos pequeños con 1-3 devs</button>
</div>
</div>

---

## 🧾 Resumen

Lo que te llevas de este capítulo:

- Qué son los micro-frontends y cuándo valen la pena.
- Module Federation con Vite.
- Comunicación entre apps y qué pasa si una cae.

!!! quote "Si solo te llevas una idea"
    Con un equipo de tres personas, los micro-frontends son un impuesto, no una ventaja.

---

## 🗺️ El mapa

🧩 Host y remoto en tiempo de ejecución

```mermaid
flowchart TD
    A[Host: tienda] --> B{import carrito/BotonCarrito}
    B -->|carga| C[remoteEntry.js<br/>de otro equipo]
    C --> D[Botón del carrito]
    B -->|falla| E[Error boundary]
    E --> F[La tienda sigue funcionando<br/>sin carrito]
    style E fill:#ffd,stroke:#a80
```

---

## 📢 Comparte este capítulo

<div class="share-buttons">
<a class="share-btn share-btn--twitter" href="https://twitter.com/intent/tweet?text=Cap%C3%ADtulo%2036%3A%20Micro-frontends&url=https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F36-micro-frontends%2F" target="_blank" rel="noopener">Twitter</a>
<a class="share-btn share-btn--linkedin" href="https://www.linkedin.com/sharing/share-offsite/?url=https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F36-micro-frontends%2F" target="_blank" rel="noopener">LinkedIn</a>
<a class="share-btn share-btn--whatsapp" href="https://wa.me/?text=Cap%C3%ADtulo%2036%3A%20Micro-frontends%20https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F36-micro-frontends%2F" target="_blank" rel="noopener">WhatsApp</a>
<button class="share-btn share-btn--copy" data-copy-url="https://libro.urukais.com/capitulos/36-micro-frontends/" aria-label="Copiar enlace">Copiar enlace</button>
</div>

---

## ➡️ Siguiente paso

[Ir al Capítulo 37 — Introducción a la IA Generativa](37-ia-generativa.md){ .md-button .md-button--primary }
[Volver al índice](../index.md){ .md-button }
