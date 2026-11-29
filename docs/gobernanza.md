# 🏛️ Gobernanza del contenido

!!! quote "Por qué existe esta página"
    Este libro se escribe y se mantiene con ayuda de IA: hay agentes que auditan enlaces, detectan contenido desactualizado y proponen ejercicios. Eso es útil y también genera una pregunta legítima: **¿quién responde de lo que se publica?** Respuesta corta: una persona, y con pruebas automáticas de por medio. Aquí está el detalle.

---

## Quién hace qué

| Rol | Qué hace | Qué NO hace | Puede bloquear un PR |
| :--- | :--- | :--- | :---: |
| **IA · `qa`** | Compila en estricto, comprueba enlaces, anclas, alt, lenguaje en el código y contratos de contenido | Editar contenido | ✅ Sí |
| **IA · `seo`** | Revisa `description`, títulos duplicados y enlazado interno | Cambiar URLs | ❌ No |
| **IA · `seguridad`** | Busca secretos, `target="_blank"` sin `noopener`, enlaces sin HTTPS | Decidir políticas de privacidad | ❌ No |
| **IA · `practica`** | Detecta capítulos sin ejercicio y ejercicios fuera de plantilla | Inventar ejercicios y publicarlos | ❌ No |
| **IA · `analista`** | Mide longitud, equilibrio, páginas huérfanas y propone prioridades | Reorganizar el libro | ❌ No |
| **IA · `actualizador`** | Propone actualizaciones técnicas y cita fuentes | Publicar sin revisión | ❌ No |
| **Humano (autor)** | Decide qué se publica, revisa cada PR y firma el merge | — | ✅ Sí |

La regla que resume la tabla: **la IA puede frenar un cambio, no aprobarlo.**

---

## Qué decisiones requieren revisión humana

Siempre, sin excepción:

- Publicar un capítulo o un ejercicio nuevo.
- Cambiar una explicación técnica (aunque solo sea «actualizar una versión»).
- Tocar `mkdocs.yml`, los hooks o los workflows.
- Añadir cualquier dependencia a `requirements.txt`.
- Cambiar textos legales: licencia, privacidad, cookies.
- Publicar contenido generado por IA sin haberlo leído entero.

---

## Cómo se registra un cambio

1. **Rama**, nunca `master`: `git checkout -b docs/mi-cambio`.
2. **Commit** con prefijo (`docs:`, `fix:`, `feat:`) que diga qué y por qué.
3. **Pull Request** con qué cambia y cómo lo has comprobado.
4. **CI en verde**: build estricto, tests y agentes.
5. **Merge** de una persona.

Todo queda en el historial de Git y en la página de [Changelog](changelog.md).

---

## Qué pruebas debe pasar un cambio

| Prueba | Qué protege | Dónde se ejecuta |
| :--- | :--- | :--- |
| `mkdocs build --strict` | Enlaces internos rotos, configuración inválida | CI y local |
| `unittest` | Anclas rotas, etiquetas corruptas, código pegado | CI y local |
| `scripts/corregir-escapado.py --check` | Doble escapado (barras invertidas delante de comillas y backticks) | CI y local |
| `scripts/orquestador.py` | Contratos de capítulo, SEO, secretos | CI y local |
| Revisión humana | Rigor técnico, tono, pertinencia | PR |

Ninguna prueba automática sustituye a la lectura. Si un capítulo compila a la perfección pero explica mal `async/await`, las pruebas no lo detectan.

---

## Cómo se evita el contenido obsoleto

El riesgo real de un manual técnico no es escribir mal: es envejecer. Tres medidas:

- **Cada capítulo debe indicar su fecha de última revisión** (el agente `qa` lo avisa si falta).
- **El agente `actualizador`** revisa versiones y APIs, y cita la fuente (MDN, documentación oficial, fecha de consulta).
- **Las tecnologías que cambian rápido** (IA generativa, Web3, frameworks) se revisan cada 6 meses o se marcan como inestables en el propio texto.

---

## Cómo se usa la IA sin perder el rigor

| Se puede | No se puede |
| :--- | :--- |
| Redactar un borrador y corregirlo | Publicar el borrador sin leerlo |
| Detectar enlaces y anclas rotas | Aceptar un enlace «porque existe» sin comprobarlo |
| Proponer ejercicios y estructura | Añadir afirmaciones técnicas sin fuente |
| Resumir un tema para revisarlo | Inventar datos, fechas, versiones o citas |
| Revisar el tono y las erratas | Sustituir la revisión humana |

Cuando un contenido ha sido asistido por IA y es sustantivo (no una errata), se indica en el cuerpo del PR. La transparencia no resta valor: resta sorpresa.

---

## Política para tecnologías que cambian rápido

Un capítulo sobre IA generativa escrito hoy estará parcialmente viejo en un año. Para que eso no se convierta en desinformación:

1. El capítulo indica fecha de última revisión.
2. Las APIs concretas van en un bloque marcado como **ejemplo, no contrato**: si tu versión difiere, la documentación oficial manda.
3. Si algo deja de funcionar, se abre una [errata](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new/choose) y se corrige antes que añadir contenido nuevo.

Ejemplo del estilo:

```js
// ⚠️ Ejemplo con la API de OpenAI a fecha de noviembre de 2026.
// Si tu versión difiere, consulta la documentación oficial.
const respuesta = await openai.chat.completions.create({
  model: "gpt-4o-mini",
  messages: [{ role: "user", content: "Hola" }],
});
```

---

## Límites conocidos

Ser honesto sobre lo que falta es parte de la gobernanza:

- **8 capítulos sin ejercicio** (31–38): detectado por el agente `practica`, pendiente en el [Roadmap](roadmap.md).
- **Sin resumen final en la mayoría de capítulos**: detectado, no bloqueante.
- **Contenido generado con IA**: revisado por una persona, pero no por un comité editorial. Erratas bienvenidas.
- **Sin auditoría externa de accesibilidad**: hay reglas básicas automáticas, no una certificación WCAG.
