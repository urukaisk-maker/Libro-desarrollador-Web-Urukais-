---
description: "Capítulo 37 del Libro del Desarrollador Web: 37 — Introducción a la IA Generativa. Aprende paso a paso con ejemplos, ejercicios y quizzes."
---
# 37 — Introducción a la IA Generativa

!!! abstract "Qué vas a aprender"
    - Qué es la IA generativa y cómo funciona.
    - LLMs: GPT, Claude, Gemini, Llama.
    - Integrar IA en una app web.
    - Prompt engineering.
    - Riesgos y buenas prácticas.

---

## 🤖 ¿Qué es la IA generativa?

La **IA generativa** es un tipo de inteligencia artificial que **crea contenido nuevo**: texto, imágenes, código, audio o vídeo. Los **LLMs** (*Large Language Models*) son los modelos que generan texto.

```text
Prompt  →  Modelo  →  Respuesta generada
```

!!! quote "La IA no es magia, es estadística"
    Un LLM predice la siguiente palabra más probable. Lo hace tan bien que parece que "entiende", pero no razona como un humano.

---

## 🧠 LLMs más populares

| Modelo | Empresa | Ventaja |
| :--- | :--- | :--- |
| **GPT-4** | OpenAI | El más usado, ecosistema enorme |
| **Claude** | Anthropic | Contexto largo, bueno con documentos |
| **Gemini** | Google | Multimodal (texto, imagen, audio) |
| **Llama** | Meta | Open source, ejecutable en local |
| **Mistral** | Mistral AI | Open source, eficiente |
| **DeepSeek** | DeepSeek | Muy competitivo en código |

---

## 🔌 Integrar IA en una app web

```javascript
// Llamada a la API de OpenAI
async function preguntar(prompt) {
  const res = await fetch("https://api.openai.com/v1/chat/completions", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": "Bearer " + process.env.OPENAI_API_KEY
    },
    body: JSON.stringify({
      model: "gpt-4",
      messages: [
        { role: "system", content: "Eres un experto en desarrollo web." },
        { role: "user", content: prompt }
      ],
      temperature: 0.7
    })
  });

  const data = await res.json();
  return data.choices[0].message.content;
}
```

!!! warning "Nunca expongas la API key en el frontend"

## 🛠️ Ejemplo práctico: API con Next.js y OpenAI (function calling)

A continuación tienes un ejemplo completo de un endpoint en **Next.js 13 (app router)** que expone una ruta `/api/chat` que recibe un *prompt*, llama a la API de OpenAI con **function calling** y devuelve la respuesta al cliente. El código está dividido en backend (API route) y frontend (hook).

```javascript
// app/api/chat/route.ts
import { OpenAI } from "openai";

const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY, // ← nunca en el cliente
});

export async function POST(req: Request) {
  const { prompt } = await req.json();

  const completion = await openai.chat.completions.create({
    model: "gpt-4o-mini",
    messages: [{ role: "user", content: prompt }],
    // Ejemplo de function calling para obtener un resumen
    functions: [
      {
        name: "resumir_texto",
        description: "Resume un texto largo en 3 frases",
        parameters: {
          type: "object",
          properties: {
            texto: { type: "string", description: "Texto a resumir" },
          },
          required: ["texto"],
        },
      },
    ],
    function_call: "auto",
  });

  // Si el modelo decide llamar a la función, devolvemos el payload de la función
  const response = completion.choices[0].message;
  return new Response(JSON.stringify(response), {
    status: 200,
    headers: { "Content-Type": "application/json" },
  });
}
```

```javascript
// hooks/useChat.ts
import { useState } from "react";

export function useChat() {
  const [output, setOutput] = useState("");
  const [loading, setLoading] = useState(false);

  async function preguntar(prompt: string) {
    setLoading(true);
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt }),
    });
    const data = await res.json();
    setOutput(data.content ?? data.function_call?.arguments?.texto ?? "");
    setLoading(false);
  }

  return { output, loading, preguntar };
}
```

> **Clave:** el endpoint está en el *backend* (Next.js server) y nunca expone la clave de API. El frontend solo llama a `/api/chat`.

    El código anterior va en el **backend**. En el frontend, haz una petición a tu propio backend, que añade la key y controla el rate limiting.

---

## 🎯 Prompt engineering

La diferencia entre una buena y una mala respuesta está en el prompt.

```text
❌ Malo: "Hazme una web"
✅ Bueno: "Crea una landing page para una app de finanzas personales,
   con hero, features y CTA. Usa React, Tailwind y un diseño
   minimalista con colores azules. Incluye código completo."
```

| Técnica | Ejemplo |
| :--- | :--- |
| **Rol** | "Eres un desarrollador senior..." |
| **Contexto** | "Estoy usando React 18 y TypeScript..." |
| **Ejemplos** | "Aquí tienes un ejemplo de lo que quiero..." |
| **Formato** | "Responde en JSON con los campos..." |
| **Paso a paso** | "Piensa paso a paso antes de responder" |
| **Restricciones** | "No uses librerías externas" |

---

## 📚 RAG (Retrieval-Augmented Generation)

**RAG** combina un LLM con una base de conocimiento propia. El modelo busca información relevante y la usa para responder.

```text
Pregunta → Buscar en tu base de datos → LLM con contexto → Respuesta precisa
```

| Paso | Herramienta |
| :--- | :--- |
| **Embeddings** | OpenAI, Cohere, Hugging Face |
| **Base vectorial** | Pinecone, Weaviate, Qdrant, pgvector |
| **LLM** | GPT-4, Claude, Llama |

```javascript
// 1. Convertir la pregunta en embedding
const embedding = await openai.embeddings.create({
  model: "text-embedding-3-small",
  input: pregunta
});

// 2. Buscar documentos similares
const docs = await db.query(
  "SELECT * FROM documentos ORDER BY embedding <=> $1 LIMIT 5",
  [embedding.data[0].embedding]
);

// 3. Pasar los docs al LLM como contexto
const respuesta = await openai.chat.completions.create({
  model: "gpt-4",
  messages: [
    { role: "system", content: "Responde usando solo este contexto: " + docs.join("\n") },
    { role: "user", content: pregunta }
  ]
});
```

---

## ⚠️ Riesgos y limitaciones

| Riesgo | Descripción |
| :--- | :--- |
| **Alucinaciones** | El modelo inventa datos que suenan plausibles |
| **Sesgos** | Refleja los sesgos de los datos de entrenamiento |
| **Privacidad** | No envíes datos sensibles a APIs externas |
| **Coste** | Las APIs cobran por token |
| **Latencia** | Las respuestas pueden tardar segundos |
| **Dependencia** | Si la API cae, tu app deja de funcionar |
| **Seguridad** | Prompt injection, jailbreaks |

!!! warning "Nunca confíes ciegamente"
    Un LLM puede inventarse una función que no existe, un paquete que no existe o una cita falsa. **Verifica siempre** lo que genera antes de usarlo.

---

## ✅ Buenas prácticas

- ✅ **Valida y verifica** las respuestas del modelo.
- ✅ **No envíes datos sensibles** a APIs externas.
- ✅ **Usa RAG** para dar contexto específico de tu dominio.
- ✅ **Limita el rate** y los costes.
- ✅ **Proporciona un fallback** si la IA falla.
- ✅ **Indica al usuario** que está hablando con una IA.
- ✅ **Registra las interacciones** para mejorar el sistema.
- ❌ **No uses la IA para decisiones críticas** sin supervisión humana.

---

## Errores comunes al usar IA generativa en frontend

Al trabajar con IA en el cliente es fácil caer en trampas que comprometen la seguridad, el rendimiento o la experiencia del usuario. Aquí tienes tres errores típicos y cómo evitarlos:

1. **Exponer la API key en el frontend**  
   Intentar llamar directamente a la API de OpenAI desde el navegador revela la clave en el código fuente, permitiendo su abuso.

2. **No gestionar la respuesta como stream**  
   Obtener toda la respuesta de una sola vez bloquea la UI y puede agotar la memoria con respuestas largas.

3. **Ignorar errores de red o de la API**  
   Asumir que la petición siempre tendrá éxito genera fallos silenciosos y dificulta el depurado.

### Ejemplo: fetch con streaming (ReadableStream)

```javascript
// Función que consume la respuesta del LLM como stream y la muestra progresivamente
async function preguntarStreaming(prompt) {
  const res = await fetch("/api/ia", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt })
  });

  if (!res.ok) throw new Error(`Error ${res.status}`);

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let result = "";

  // Leer fragmentos del stream
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    const chunk = decoder.decode(value);
    result += chunk;
    // Actualizar la UI con el fragmento recibido
    document.getElementById("output").textContent = result;
  }

  return result;
}
```

En el backend, la ruta `/api/ia` debe añadir la API key y reenviar la respuesta del modelo como *stream* para que el cliente pueda procesarla sin bloquear la interfaz.

## 🧪 Ejercicio práctico

!!! example "Un asistente que no inventa"
    Monta un endpoint que responda solo con tus documentos y devuelva `respuesta: null` cuando no haya contexto.

    La clave de API vive en el servidor, y la respuesta sale en JSON estructurado, no en texto libre.

!!! tip "Solución completa"
    El ejercicio resuelto paso a paso está en **[Ejercicio 37 — Un asistente que no inventa](../ejercicios/37-ia-generativa.md)**: solución comentada, conceptos clave, retos extra y los errores que se cometen siempre.

---

## 🧠 Pon a prueba tus conocimientos

<div class="quiz" data-quiz="capitulo-37">
<div class="quiz-question">
<p><strong>1.</strong> ¿Qué es un LLM?</p>
<button class="quiz-option" data-opt="a">A) Un tipo de base de datos</button>
<button class="quiz-option" data-opt="b" data-correct="true">B) Un modelo de lenguaje grande</button>
<button class="quiz-option" data-opt="c">C) Un framework de UI</button>
</div>
<div class="quiz-question">
<p><strong>2.</strong> ¿Dónde debes poner la API key?</p>
<button class="quiz-option" data-opt="a" data-correct="true">A) En el backend</button>
<button class="quiz-option" data-opt="b">B) En el frontend</button>
<button class="quiz-option" data-opt="c">C) En el HTML</button>
</div>
<div class="quiz-question">
<p><strong>3.</strong> ¿Qué es una alucinación de IA?</p>
<button class="quiz-option" data-opt="a">A) Un error de red</button>
<button class="quiz-option" data-opt="b">B) Un fallo de CSS</button>
<button class="quiz-option" data-opt="c" data-correct="true">C">Información inventada que suena plausible</button>
</div>
</div>

---

## 🧾 Resumen

Lo que te llevas de este capítulo:

- Qué es la IA generativa y qué hace un LLM por dentro, en corto.
- Integrar IA en una app sin filtrar la clave ni la privacidad.
- Prompt engineering, RAG y riesgos reales.

!!! quote "Si solo te llevas una idea"
    Sin contexto, el modelo inventa. Un RAG honesto sabe decir «no lo sé».

---

## 🗺️ El mapa

🤖 RAG: busca antes de preguntar

```mermaid
flowchart TD
    A[Pregunta del usuario] --> B[Buscar en tus documentos]
    B --> C{¿Hay contexto?}
    C -- no --> D["respuesta: null<br/>no se llama al modelo"]
    C -- sí --> E[Prompt: contexto + pregunta]
    E --> F[LLM con salida estructurada]
    F --> G[JSON validado contra el schema]
    G --> H[Respuesta + fuentes reales]
```

---

## 📢 Comparte este capítulo

<div class="share-buttons">
<a class="share-btn share-btn--twitter" href="https://twitter.com/intent/tweet?text=Cap%C3%ADtulo%2037%3A%20IA%20Generativa&url=https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F37-ia-generativa%2F" target="_blank" rel="noopener">Twitter</a>
<a class="share-btn share-btn--linkedin" href="https://www.linkedin.com/sharing/share-offsite/?url=https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F37-ia-generativa%2F" target="_blank" rel="noopener">LinkedIn</a>
<a class="share-btn share-btn--whatsapp" href="https://wa.me/?text=Cap%C3%ADtulo%2037%3A%20IA%20Generativa%20https%3A%2F%2Flibro.urukais.com%2Fcapitulos%2F37-ia-generativa%2F" target="_blank" rel="noopener">WhatsApp</a>
<button class="share-btn share-btn--copy" data-copy-url="https://libro.urukais.com/capitulos/37-ia-generativa/" aria-label="Copiar enlace">Copiar enlace</button>
</div>

---

## ➡️ Siguiente paso

[Ir al Capítulo 38 — Seguridad Web Avanzada](38-seguridad-avanzada.md){ .md-button .md-button--primary }
[Volver al índice](../index.md){ .md-button }
