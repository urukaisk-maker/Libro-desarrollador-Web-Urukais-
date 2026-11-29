---
description: "Ejercicio resuelto 32: separar un listado de pedidos en Server Component y Client Component, con el filtro en la URL. Libro del Desarrollador Web."
---
# 32 — Server Components

!!! quote "Ejercicio resuelto"
    Divide un listado de pedidos en dos piezas: los datos se leen en el servidor, el filtro vive en el cliente.

---

## 🎯 Objetivo

1. Un **Server Component** `Pedidos` que lea los pedidos con `fetch` y los pinte.
2. Un **Client Component** `Filtro` que cambie el filtro activo sin recargar la página.
3. El estado del filtro, **en la URL** (`?estado=pendiente`), no en un `useState` suelto.
4. Comprobar que el bundle del cliente no incluye ni una línea del código que lee datos.

---

## 💡 Solución

El Server Component lee y pinta. Nada de `useState`, nada de `"use client"`:

```javascript
// app/pedidos/page.js
import Filtro from './filtro';
import { Pedido } from './pedido';

export default async function Pedidos({ searchParams }) {
  const estado = searchParams.estado ?? 'todos';

  const res = await fetch(`https://api.tienda.dev/pedidos?estado=${estado}`, {
    // Los pedidos cambian; 30 s de caché es suficiente y evita el N+1 de peticiones.
    next: { revalidate: 30 },
  });
  if (!res.ok) throw new Error('No se pudieron cargar los pedidos');
  const pedidos = await res.json();

  return (
    <section>
      <h1>Pedidos</h1>
      <Filtro estado={estado} total={pedidos.length} />
      <ul>
        {pedidos.map((p) => (
          <Pedido key={p.id} pedido={p} />
        ))}
      </ul>
    </section>
  );
}
```

El único trozo interactivo es el filtro. Y en lugar de guardar el estado, **navega**:

```javascript
// app/pedidos/filtro.js
'use client';

import { useRouter, useSearchParams } from 'next/navigation';

const ESTADOS = ['todos', 'pendiente', 'enviado', 'entregado'];

export default function Filtro({ estado, total }) {
  const router = useRouter();
  const params = useSearchParams();

  function cambiar(nuevo) {
    const siguiente = new URLSearchParams(params);
    siguiente.set('estado', nuevo);
    router.push(`/pedidos?${siguiente}`);
  }

  return (
    <div role="group" aria-label="Filtrar pedidos">
      {ESTADOS.map((e) => (
        <button
          key={e}
          onClick={() => cambiar(e)}
          aria-pressed={e === estado}
        >
          {e}
        </button>
      ))}
      <p>{total} pedidos</p>
    </div>
  );
}
```

Y una pieza de servidor que **no** se envía al navegador:

```javascript
// app/pedidos/pedido.js
// Sin "use client": este componente se renderiza en el servidor y su HTML
// viaja ya montado. No cuenta en el bundle del cliente.
export function Pedido({ pedido }) {
  return (
    <li>
      <strong>#{pedido.id}</strong> — {pedido.estado}
      <time dateTime={pedido.fecha}>
        {new Intl.DateTimeFormat('es-ES').format(new Date(pedido.fecha))}
      </time>
    </li>
  );
}
```

La comprobación que importa:

```bash
# Si el módulo de datos aparece aquí, algo se ha marcado mal como cliente.
npx next build
grep -r "api.tienda.dev" .next/static/ || echo "OK: la URL de la API no está en el cliente"
```

---

## 🧠 Conceptos clave

- **`"use client"` es una frontera, no una etiqueta de calidad.** Todo lo que importa un módulo cliente pasa a ser cliente.
- **El estado en la URL** sobrevive a recargar y a compartir el enlace; un `useState` no.
- **`searchParams` llega como prop** al Server Component: no hace falta ningún hook para leerla.
- **Lo que el servidor importa no viaja al navegador**: ese es el ahorro real, no la velocidad del render.
- Si pasas una función del servidor a un cliente, no se serializa: necesita `"use server"` (Server Action).

---

## 🚀 Retos extra

- [ ] Añade paginación por URL (`?pagina=2`) y comprueba que el botón «atrás» del navegador funciona.
- [ ] Convierte «Marcar como enviado» en una **Server Action** con `revalidatePath('/pedidos')`.
- [ ] Mide el bundle antes y después con `npx next build` y apunta la diferencia en KB.
- [ ] Rompe el código a propósito: pon `"use client"` en `page.js` y explica en un comentario qué error sale y por qué.

---

[← Ejercicio 31](31-testing-e2e.md){ .md-button }
[Ir al ejercicio 33 →](33-edge-computing.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Error 1:** poner `"use client"` arriba del todo «por si acaso». El árbol entero viaja al navegador y pierdes la ventaja.
- **Error 2:** usar `useState` para el filtro y luego preguntarte por qué el enlace compartido no filtra.
- **Error 3:** importar una librería pesada (gráficas, parseo de fechas) dentro de un componente cliente cuando solo se usa para pintar datos ya calculados.

**Reto adicional:** haz que la página funcione **también con JavaScript desactivado**. Con el estado en la URL debería: los botones no, pero un `<form method="get">` con `<select>` sí. Compruébalo en Firefox con `javascript.enabled = false`.
