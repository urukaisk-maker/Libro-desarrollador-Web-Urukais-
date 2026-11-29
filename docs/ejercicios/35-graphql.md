---
description: "Ejercicio resuelto 35: schema de GraphQL para una tienda, resolver con DataLoader para matar el problema N+1 y un límite de profundidad. Libro del Desarrollador Web."
---
# 35 — GraphQL

!!! quote "Ejercicio resuelto"
    Un schema de tienda que responde a una query anidada sin lanzar 200 consultas a la base de datos.

---

## 🎯 Objetivo

1. Un schema con `Producto`, `Categoria` y `Pedido`.
2. El resolver de `Pedido.productos` que **no** haga una consulta por pedido.
3. Un límite de profundidad: nadie debe poder pedir 12 niveles de anidación y tumbar el servidor.
4. Comprobar el resultado: 2 consultas a la base de datos para 50 pedidos, no 51.

---

## 💡 Solución

```javascript
// schema.js
export const typeDefs = `#graphql
  type Categoria {
    id: ID!
    nombre: String!
  }

  type Producto {
    id: ID!
    nombre: String!
    precio: Float!
    categoria: Categoria!
  }

  type Pedido {
    id: ID!
    fecha: String!
    productos: [Producto!]!
    total: Float!
  }

  type Query {
    pedidos(estado: Estado): [Pedido!]!
  }

  enum Estado {
    PENDIENTE
    ENVIADO
    ENTREGADO
  }
`;
```

La pieza que lo arregla todo: **DataLoader**. Agrupa las peticiones de una misma vuelta del event loop en una sola consulta:

```javascript
// resolvers.js
import DataLoader from 'dataloader';
import { db } from './db.js';

// Batching: recibe [{id}, {id}, {id}...] y devuelve un array en el mismo orden.
function productosPorPedido(ids) {
  return db.query(
    `SELECT id, nombre, precio, categoria_id, pedido_id
       FROM productos WHERE pedido_id = ANY($1)`,
    [ids]
  ).then((filas) => ids.map((id) => filas.filter((f) => f.pedido_id === id)));
}

export function crearResolvers() {
  return {
    Query: {
      pedidos: (_, { estado }, { cargarPedidos }) =>
        estado ? db.pedidosPorEstado(estado) : cargarPedidos.loadAll(),
    },
    Pedido: {
      // Aquí es donde aparece el N+1 si no hay loader.
      productos: (pedido, __, { cargarProductos }) => cargarProductos.load(pedido.id),
    },
    Producto: {
      categoria: (producto, __, { cargarCategorias }) =>
        cargarCategorias.load(producto.categoria_id),
    },
  };
}

// El contexto se crea POR PETICIÓN, no por servidor: si no, la caché
// de DataLoader devuelve datos de otro usuario.
export function crearContexto() {
  return {
    cargarProductos: new DataLoader(productosPorPedido),
    cargarCategorias: new DataLoader(categoriasPorId),
    cargarPedidos: new DataLoader(pedidosPorId),
  };
}
```

El límite de profundidad y la comprobación:

```javascript
// middleware/profundidad.js
const MAXIMO = 6;

export function limiteDeProfundidad(query) {
  let nivel = 0;
  let maximo = 0;
  for (const caracter of query) {
    if (caracter === '{') maximo = Math.max(maximo, ++nivel);
    if (caracter === '}') nivel--;
  }
  if (maximo > MAXIMO) {
    throw new Error(`Query demasiado profunda: ${maximo} niveles (máximo ${MAXIMO})`);
  }
}

// Ejemplo de lo que hay que poder ver en los logs:
// SELECT ... FROM productos WHERE pedido_id = ANY(...)  -> una vez, con 50 ids
```

---

## 🧠 Conceptos clave

- **El N+1 no es un bug del ORM, es un bug del resolver**: `pedidos.forEach(p => p.productos)` dispara 50 consultas.
- **DataLoader agrupa y cachea por petición.** Fuera de la petición, la caché filtra datos entre usuarios.
- **La profundidad de la query la decide el cliente.** Sin límite, un cliente caro puede pedir un grafo de 20 niveles.
- **Los errores de GraphQL van en el 200** (`errors[]`), no en el status HTTP. Un cliente que solo mira el status ignora los fallos.
- `enum` en el schema convierte un `String` libre en un valor que el editor autocompleta.

---

## 🚀 Retos extra

- [ ] Añade una mutation `crearPedido(productos: [ID!]!): Pedido!` con validación de stock.
- [ ] Mide las consultas reales con un contador en `db.query` y demuestra el 2 frente al 51.
- [ ] Añade `subscriptions` para que el pedido cambie en vivo (o explica en un comentario por qué no lo necesitas).
- [ ] Intenta la query maliciosa con 12 niveles y comprueba que el middleware la corta antes de llegar a la base de datos.

---

[← Ejercicio 34](34-docker.md){ .md-button }
[Ir al ejercicio 36 →](36-micro-frontends.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Error 1:** crear el `DataLoader` fuera del contexto de la petición. Caché compartida entre usuarios: fuga de datos.
- **Error 2:** usar `[Producto]` en vez de `[Producto!]!`. El cliente siempre tiene que comprobar `null` y el contrato no dice la verdad.
- **Error 3:** no limitar la profundidad ni el número de campos. Un `{ pedidos { productos { categoria { ... } } } }` legítimo puede costar segundos.
- **Error 4:** implementar GraphQL y cambiar todo a `POST /graphql`, perdiendo la caché HTTP que sí tenías con REST.

**Reto adicional:** compara el mismo caso en REST (`GET /pedidos?include=productos`) y en GraphQL. Cuenta peticiones, bytes de respuesta y consultas a la base de datos. Con esos tres números decide cuál usarías tú para este caso concreto, y escríbelo en un comentario encima del schema.
