---
description: "Ejercicio resuelto 37: asistente con RAG sobre tus propios documentos, salida estructurada y control de coste. Sin alucinaciones silenciosas. Libro del Desarrollador Web."
---
# 37 — IA generativa

!!! quote "Ejercicio resuelto"
    Un asistente que responde **solo** con tus documentos, dice «no lo sé» cuando no lo sabe y no se lleva tu clave de API al navegador.

---

## 🎯 Objetivo

1. Un endpoint en el servidor que reciba una pregunta y devuelva una respuesta con sus fuentes.
2. Que la respuesta salga de tus documentos, no de la memoria del modelo.
3. Salida en **JSON estructurado** para poder pintarla sin parsear texto.
4. Si ningún documento se parece a la pregunta: `"respuesta": null`. Nunca inventar.

---

## 💡 Solución

Lo primero: **la clave no va al navegador**. Ni en `VITE_`, ni en `NEXT_PUBLIC_`, ni «solo para probar».

```javascript
// api/preguntar.js  (runtime Node, no edge: aquí sí se pueden hacer varias llamadas)
import OpenAI from 'openai';

const cliente = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });

// Búsqueda simple por palabras clave. Un embedding real va en el reto extra.
function buscarDocumentos(pregunta, documentos, maximo = 3) {
  const palabras = pregunta.toLowerCase().split(/\s+/).filter((p) => p.length > 3);
  return documentos
    .map((doc) => ({
      doc,
      puntos: palabras.filter((p) => doc.texto.toLowerCase().includes(p)).length,
    }))
    .filter((r) => r.puntos > 0)
    .sort((a, b) => b.puntos - a.puntos)
    .slice(0, maximo)
    .map((r) => r.doc);
}

export default async function handler(req, res) {
  const { pregunta } = req.body;
  const documentos = await cargarDocumentos(); // tu MDX, tu FAQ, tus guías
  const contexto = buscarDocumentos(pregunta, documentos);

  if (contexto.length === 0) {
    // Sin contexto no se llama al modelo. Ahorra dinero y evita invenciones.
    return res.json({ respuesta: null, fuentes: [], motivo: 'sin-documentos-relacionados' });
  }

  const respuesta = await cliente.chat.completions.create({
    model: 'gpt-4o-mini',
    temperature: 0, // respuestas repetibles: lo que probaste es lo que sirves
    response_format: {
      type: 'json_schema',
      json_schema: {
        name: 'respuesta_asistente',
        strict: true,
        schema: {
          type: 'object',
          properties: {
            respuesta: { type: ['string', 'null'] },
            fuentes: { type: 'array', items: { type: 'string' } },
          },
          required: ['respuesta', 'fuentes'],
          additionalProperties: false,
        },
      },
    },
    messages: [
      {
        role: 'system',
        content: [
          'Respondes SOLO con el CONTEXTO proporcionado.',
          'Si el contexto no contiene la respuesta, devuelve respuesta: null.',
          'No inventes datos, versiones ni enlaces.',
          'En fuentes, solo los ids de los documentos que hayas usado.',
        ].join(' '),
      },
      {
        role: 'user',
        content: `CONTEXTO:\n${contexto.map((d) => `[${d.id}] ${d.texto}`).join('\n\n')}\n\nPREGUNTA: ${pregunta}`,
      },
    ],
  });

  const salida = JSON.parse(respuesta.choices[0].message.content);

  // Cinturón y tirantes: aunque el modelo devuelva fuentes, solo valen las que existan.
  const ids = new Set(contexto.map((d) => d.id));
  salida.fuentes = salida.fuentes.filter((f) => ids.has(f));

  res.json(salida);
}
```

Cómo se comprueba que **no** alucina:

```javascript
// test/preguntar.test.js
import { test, expect } from 'vitest';

test('sin documentos relacionados no llama al modelo', async () => {
  const res = await preguntar({ pregunta: '¿Cuánto cuesta el plan de Marte?' });
  expect(res.respuesta).toBeNull();
  expect(res.fuentes).toHaveLength(0);
});

test('responde con fuente cuando la hay', async () => {
  const res = await preguntar({ pregunta: '¿Cómo cancelo mi suscripción?' });
  expect(res.respuesta).toContain('facturación');
  expect(res.fuentes).toContain('faq-facturacion');
});
```

---

## 🧠 Conceptos clave

- **RAG = busca primero, pregunta después.** El modelo no sabe de tu producto; el contexto sí.
- **Sin contexto, no hay llamada.** Es la forma más barata y eficaz de evitar respuestas inventadas.
- **`response_format` con esquema** convierte «texto que hay que parsear» en un contrato que el modelo debe cumplir.
- **`temperature: 0`** para asistentes de soporte: quieres lo mismo siempre con la misma entrada.
- **La clave vive en el servidor.** Cualquier `VITE_` o `NEXT_PUBLIC_` acaba en el JavaScript del navegador en el primer build.

---

## 🚀 Retos extra

- [ ] Cambia la búsqueda por palabras por **embeddings** y compara resultados con las mismas 10 preguntas.
- [ ] Añade un límite por usuario: 20 preguntas al día, contadas en una tabla.
- [ ] Registra tokens y coste por petición y pinta el acumulado del día.
- [ ] Añade un prompt de sistema que responda en español de España con tuteo, y comprueba que lo cumple.

---

[← Ejercicio 36](36-micro-frontends.md){ .md-button }
[Ir al ejercicio 38 →](38-seguridad-avanzada.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Error 1:** llamar al modelo desde el navegador. La clave se publica y alguien la gasta por ti.
- **Error 2:** mandar toda la documentación en cada pregunta. Cuesta más y el modelo se pierde entre lo irrelevante.
- **Error 3:** confiar en que el modelo devuelve JSON válido sin `response_format`. Un día devuelve Markdown y el `JSON.parse` rompe.
- **Error 4:** no guardar la pregunta y la respuesta. Sin log no puedes saber por qué respondió mal.

**Reto adicional:** monta una **evaluación** con 20 preguntas y sus respuestas correctas, y mide cuántas acierta antes y después de cambiar de modelo o de trocear los documentos de otra forma. Un cambio de prompt sin números es una opinión.
