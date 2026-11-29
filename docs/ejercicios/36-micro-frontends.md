---
description: "Ejercicio resuelto 36: dos micro-frontends con Module Federation, contrato de props y degradación si el remoto no carga. Libro del Desarrollador Web."
---
# 36 — Micro-frontends

!!! quote "Ejercicio resuelto"
    Une dos apps de equipos distintos sin que la caída de una tumbe la otra.

---

## 🎯 Objetivo

1. Un **host** (la tienda) y un **remoto** (el carrito) hechos con Vite + React.
2. El host consume el remoto con `lazy()` y `Suspense`.
3. Si el remoto no carga, el host muestra un mensaje y **sigue funcionando**.
4. Un contrato claro de props: nada de pasar objetos del host que el remoto no conoce.

---

## 💡 Solución

El remoto declara qué expone:

```javascript
// carrito/vite.config.js
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import federation from '@originjs/vite-plugin-federation';

export default defineConfig({
  plugins: [
    react(),
    federation({
      name: 'carrito',
      filename: 'remoteEntry.js',
      exposes: {
        './BotonCarrito': './src/BotonCarrito.jsx',
      },
      shared: ['react', 'react-dom'],
    }),
  ],
  build: { target: 'esnext' }, // necesario para Module Federation en Vite
});
```

```javascript
// carrito/src/BotonCarrito.jsx
// Contrato: recibe items (número) y onAbrir (función). Nada más.
export default function BotonCarrito({ items = 0, onAbrir }) {
  return (
    <button onClick={onAbrir} aria-label={`Carrito, ${items} productos`}>
      🛒 {items}
    </button>
  );
}
```

El host lo carga en diferido y con red de seguridad:

```javascript
// tienda/vite.config.js
federation({
  name: 'tienda',
  remotes: {
    carrito: 'http://localhost:5001/assets/remoteEntry.js',
  },
  shared: ['react', 'react-dom'],
});
```

```javascript
// tienda/src/CarritoRemoto.jsx
import { lazy, Suspense, useState, Component } from 'react';

const BotonCarrito = lazy(() => import('carrito/BotonCarrito'));

class Frontera extends Component {
  state = { error: false };
  static getDerivedStateFromError() {
    return { error: true };
  }
  render() {
    if (this.state.error) {
      // El remoto se cayó: seguimos vendiendo, solo sin carrito.
      return <p role="status">El carrito no está disponible ahora mismo.</p>;
    }
    return this.props.children;
  }
}

export default function CarritoRemoto() {
  const [abierto, setAbierto] = useState(false);
  const [items, setItems] = useState(0);

  return (
    <Frontera>
      <Suspense fallback={<span>Cargando carrito…</span>}>
        <BotonCarrito
          items={items}
          onAbrir={() => {
            setAbierto(true);
            setItems((n) => n + 0);
          }}
        />
      </Suspense>
    </Frontera>
  );
}
```

La prueba que de verdad importa: **matar el remoto**.

```bash
# En otra terminal, sirve el host con el remoto apagado.
cd tienda && npm run dev
# Esperado: la página carga, el botón no aparece y sale el aviso.
# Lo que NO debe pasar: pantalla en blanco o error en consola sin manejar.
```

---

## 🧠 Conceptos clave

- **Un micro-frontend es un contrato, no una carpeta.** Lo que no está en `exposes` no se puede usar, y eso es bueno.
- **`shared: ['react']`** evita cargar dos React: si host y remoto no comparten versión, hay dos copias en memoria.
- **`lazy` + `Suspense`** es lo que hace que el remoto no bloquee la primera pintura del host.
- **El error boundary no es opcional**: sin él, un remoto caído deja la página en blanco.
- **Las props son la API.** Pasar un objeto del host entero acopla los dos equipos para siempre.

---

## 🚀 Retos extra

- [ ] Añade un segundo remoto (recomendaciones) y comprueba en la pestaña Red que React se descarga **una** vez.
- [ ] Versiona el contrato: `./BotonCarrito@1` y `@2`, y sirve las dos.
- [ ] Cambia `localhost:5001` por una variable de entorno y despliega el remoto en otra URL.
- [ ] Haz que el host comparta el contexto de autenticación con el remoto sin pasar un objeto gigante.

---

[← Ejercicio 35](35-graphql.md){ .md-button }
[Ir al ejercicio 37 →](37-ia-generativa.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Error 1:** desplegar el remoto y no avisar al host de la nueva URL de `remoteEntry.js`.
- **Error 2:** importar el CSS del remoto desde el host. Dos design systems peleándose por el mismo botón.
- **Error 3:** asumir que `shared` resuelve las versiones. Si no coincide la major, se cargan las dos.
- **Error 4:** usar micro-frontends en un equipo de tres personas. La complejidad se paga en cada despliegue.

**Reto adicional:** mide cuánto tarda la primera pintura con el remoto encendido y con el remoto apagado. Si la diferencia es mayor de 200 ms, el problema no es el micro-frontend: es que estás cargando demasiado en el camino crítico. Propón el arreglo y escríbelo.
