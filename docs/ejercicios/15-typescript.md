---
description: "Ejercicio resuelto 15: 15 — TypeScript. Solución comentada paso a paso del Libro del Desarrollador Web."
---
# 15 — TypeScript

!!! quote "Ejercicio resuelto"
    Practica tipos, interfaces y genéricos.

---

## 🎯 Objetivo

Crea una función \`identidad<T>\` que:

1. Reciba cualquier tipo.
2. Devuelva el mismo tipo.
3. Use genéricos.

---

## 💡 Solución

\`\`\`typescript
function identidad<T>(valor: T): T {
  return valor;
}

// Uso
const texto = identidad<string>("hola");
const numero = identidad<number>(42);
const objeto = identidad({ nombre: "Ana", edad: 30 });

console.log(texto.toUpperCase()); // "HOLA"
console.log(numero.toFixed(2));   // "42.00"
\`\`\`

---

## 🧠 Conceptos clave

- \`<T>\`: parámetro de tipo genérico.
- TypeScript infiere el tipo automáticamente en muchos casos.
- Los genéricos permiten reutilizar funciones sin perder tipado.

---

## 🚀 Retos extra

- [ ] Crea un tipo \`Respuesta<T>\` con \`data\` y \`error\`.
- [ ] Crea una función \`primero<T>(arr: T[]): T | undefined\`.
- [ ] Usa \`Partial<Usuario>\` para hacer un tipo con todas las propiedades opcionales.

---

[← Ejercicio 14](14-accesibilidad.md){ .md-button }
[Volver al índice](index.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Error 1**: Olvidar cerrar el generic al llamar a la función. Por ejemplo, `identidad<string>("hola")` con una coma extra o sin `>` provocará un error de sintaxis.
- **Error 2**: Asignar la función a una variable sin tipar, lo que hace que el tipo sea `any`. Ejemplo: `const f = identidad; f("hola")` genera un error porque `f` no tiene el tipo genérico.
- **Reto adicional**: Crea una función `inverso<T>(arr: T[]): T[]` que devuelva el array al revés sin usar métodos auxiliares como `reverse`. No te pases la solución.
