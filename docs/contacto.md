# ✉️ Contacto

!!! quote "Hablemos"
    ¿Tienes una duda, una sugerencia, una propuesta de colaboración o simplemente quieres decir hola? Aquí tienes todas las formas de contactar conmigo. Elige la que mejor se adapte a lo que necesitas.

---

## 📬 Formulario de contacto

Rellena los campos y elige cómo enviarlo. **No se guarda nada en servidores de terceros**: el mensaje sale desde tu propio correo o se publica como issue en GitHub, según el botón que pulses.

<form id="mailto-contact-form" class="contact-form">
  <div class="contact-field">
    <label for="nombre">Nombre <span class="required">*</span></label>
    <input type="text" id="nombre" name="nombre" required placeholder="Tu nombre">
  </div>

  <div class="contact-field">
    <label for="email">Tu email <span class="required">*</span></label>
    <input type="email" id="email" name="email" required placeholder="tu@email.com">
  </div>

  <div class="contact-field">
    <label for="asunto">Asunto <span class="required">*</span></label>
    <select id="asunto" name="asunto" required>
      <option value="">— Selecciona un asunto —</option>
      <option value="Duda sobre el contenido">Duda sobre el contenido</option>
      <option value="Reportar un error">Reportar un error</option>
      <option value="Sugerencia o mejora">Sugerencia o mejora</option>
      <option value="Propuesta de colaboración">Propuesta de colaboración</option>
      <option value="Prensa o medios">Prensa o medios</option>
      <option value="Charla o taller">Charla o taller</option>
      <option value="Otro">Otro</option>
    </select>
  </div>

  <div class="contact-field">
    <label for="mensaje">Mensaje <span class="required">*</span></label>
    <textarea id="mensaje" name="mensaje" rows="6" required placeholder="Cuéntame qué necesitas…"></textarea>
  </div>

  <div class="contact-field contact-checkbox">
    <input type="checkbox" id="privacidad" name="privacidad" required>
    <label for="privacidad">He leído y acepto la <a href="../licencia/#privacidad">política de privacidad</a>.</label>
  </div>

  <div class="contact-actions">
    <button type="submit" class="md-button md-button--primary" id="btn-email">✉️ Enviar por correo</button>
    <button type="button" class="md-button" id="btn-issue">🐛 Publicar como issue</button>
  </div>

  <p class="contact-feedback" id="contact-feedback" role="status" aria-live="polite"></p>
</form>

<script>
document.addEventListener("DOMContentLoaded", function () {
  var form = document.getElementById("mailto-contact-form");
  if (!form) return;

  var feedback = document.getElementById("contact-feedback");
  var ISSUE_URL = "https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new";

  function leerCampos() {
    return {
      nombre: document.getElementById("nombre").value.trim(),
      email: document.getElementById("email").value.trim(),
      asunto: document.getElementById("asunto").value.trim(),
      mensaje: document.getElementById("mensaje").value.trim()
    };
  }

  function validar() {
    if (!form.reportValidity()) return null;
    var c = leerCampos();
    if (!c.nombre || !c.email || !c.asunto || !c.mensaje) {
      if (feedback) feedback.textContent = "Rellena todos los campos obligatorios.";
      return null;
    }
    return c;
  }

  // Salida 1: correo. Usamos un enlace temporal en vez de window.location.href
  // para poder decirle al usuario qué ha pasado si no hay gestor de correo.
  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var c = validar();
    if (!c) return;

    var subject = encodeURIComponent("[Libro Web] " + c.asunto + " — " + c.nombre);
    var body = encodeURIComponent(
      "Nombre: " + c.nombre + "\n" +
      "Email: " + c.email + "\n" +
      "Asunto: " + c.asunto + "\n\n" +
      "Mensaje:\n" + c.mensaje
    );

    var a = document.createElement("a");
    a.href = "mailto:urukaisk@gmail.com?subject=" + subject + "&body=" + body;
    a.style.display = "none";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);

    if (feedback) {
      feedback.innerHTML = 'Se ha abierto tu gestor de correo. ¿No ha pasado nada? ' +
        'Copia el texto y <a href="mailto:urukaisk@gmail.com">escríbeme directamente</a>, ' +
        'o pulsa <strong>Publicar como issue</strong>.';
    }
  });

  // Salida 2: issue prerrellenado. No requiere cliente de correo y deja el
  // mensaje con contexto (página + navegador) para poder reproducirlo.
  var btnIssue = document.getElementById("btn-issue");
  if (btnIssue) btnIssue.addEventListener("click", function () {
    var c = validar();
    if (!c) return;

    var titulo = "[Contacto] " + c.asunto + " — " + c.nombre;
    var cuerpo = "**Asunto:** " + c.asunto + "\n" +
      "**Nombre:** " + c.nombre + "\n" +
      "**Email:** " + c.email + "\n" +
      "**Página:** " + window.location.href + "\n\n" +
      "---\n\n" + c.mensaje;

    // La etiqueta errata solo se pone si el asunto lo justifica: así el
    // issue llega clasificado sin que el lector tenga que saberlo.
    var labels = c.asunto === "Reportar un error" ? "&labels=errata" : "";

    window.open(
      ISSUE_URL + "?title=" + encodeURIComponent(titulo) + "&body=" + encodeURIComponent(cuerpo) + labels,
      "_blank",
      "noopener,noreferrer"
    );

    if (feedback) {
      feedback.textContent = "Se ha abierto GitHub con el mensaje preparado. Necesitas una cuenta de GitHub para publicarlo.";
    }
  });
});
</script>

!!! note "¿Prefieres no usar el formulario?"
    Escribe directamente a [urukaisk@gmail.com](mailto:urukaisk@gmail.com), abre un [issue](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new) o pregunta en [Discussions](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/discussions).

---

## 📮 Canales directos

Si prefieres contactar por otra vía, aquí tienes todos los canales disponibles:

| Canal | Uso recomendado | Enlace |
| :--- | :--- | :--- |
| **📧 Email** | Consultas generales, prensa y colaboraciones | [urukaisk@gmail.com](mailto:urukaisk@gmail.com) |
| **🐛 GitHub Issues** | Errores, erratas y sugerencias técnicas | [Abrir issue](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new) |
| **💬 GitHub Discussions** | Preguntas, debates e ideas | [Ir a Discussions](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/discussions) |
| **🐦 Twitter / X** | Menciones públicas y compartir contenido | [@urukaisk](https://x.com/urukaisk) |
| **💼 LinkedIn** | Contacto profesional | [Manuel Casimiro Carrasco](https://www.linkedin.com/in/urukais/) |
| **📰 Substack** | Newsletter y novedades | [urukaisklick.substack.com](https://urukaisklick.substack.com) |
| **🐙 GitHub** | Código y contribuciones | [@urukaisk-maker](https://github.com/urukaisk-maker) |

---

## 🎯 ¿Sobre qué puedes escribirme?

### ✅ Sí, escríbeme si…

- Tienes una **duda sobre el contenido** del libro.
- Has encontrado un **error, errata o enlace roto**.
- Quieres **sugerir una mejora** o un tema nuevo.
- Quieres **proponer una colaboración** (traducción, capítulo invitado, etc.).
- Eres **prensa o medio** y quieres hablar del proyecto.
- Quieres que dé una **charla o taller**.
- Has construido algo con el libro y quieres **compartirlo**.
- Simplemente quieres **saludar** o dar las gracias.

### ❌ No, mejor no me escribas si…

- Es un **tema de soporte técnico personal** (mi tiempo es limitado y para eso está Stack Overflow).
- Es para **vender algo** (servicios, productos, SEO, marketing…).
- Es **spam** o mensajes automáticos.
- Es para **pedir que haga tu tarea** (no hago deberes, pero puedo orientarte).

---

## ⏱️ Tiempos de respuesta

Soy una persona, no una empresa. Estos son los tiempos orientativos:

| Canal | Tiempo de respuesta |
| :--- | :--- |
| **GitHub Issues** | 24–72 h (laborables) |
| **GitHub Discussions** | 24–72 h (laborables) |
| **Email** | 2–5 días laborables |
| **Twitter / X** | Variable (no lo reviso a diario) |
| **LinkedIn** | 3–7 días laborables |

!!! warning "No garantizo respuesta inmediata"
    El libro es un proyecto personal que mantengo en mi tiempo libre. Si necesito más tiempo del indicado para responderte, no significa que no me importe: significa que estoy ocupado con el trabajo, la vida o el propio libro.

---

## ❓ Antes de escribirme: ¿está tu duda en la FAQ?

Muchas de las preguntas habituales ya tienen respuesta en la página de [Preguntas frecuentes](faq.md). Antes de escribirme, échale un vistazo:

- [¿Es gratis? ¿Cómo se financia?](faq.md#sobre-el-proyecto)
- [¿Para quién es el libro?](faq.md#sobre-el-contenido)
- [¿Cómo contribuyo?](faq.md#sobre-contribuir)
- [¿Cómo obtengo el certificado?](faq.md#sobre-los-logros-y-el-certificado)

Si tu duda no aparece en la FAQ, entonces sí: escríbeme.

---

## 🤝 Colaboraciones

Si quieres colaborar con el proyecto (traducción, capítulo invitado, patrocinio, charla…), indícamelo en el asunto del formulario o por email. Cuéntame:

- **Quién eres** y a qué te dedicas.
- **Qué propones** concretamente.
- **Por qué** crees que encaja con el proyecto.
- **Qué necesitarías** de mi parte.

!!! tip "Respuesta a colaboraciones"
    Si tu propuesta encaja con los valores del proyecto (open source, gratuito y sin publicidad), te responderé con mucho gusto. Si no encaja, también te lo diré con honestidad.

---

## 🗺️ Dónde estoy

Soy de España 🇪🇸, pero colaboro con gente de todo el mundo. Tenlo en cuenta si me escribes desde otra franja horaria.

---

## 🔐 Privacidad

Tus datos **solo se usan para responderte**. No se venden, ni se comparten con terceros, ni se usan para spam. Si quieres que elimine tu mensaje después de responderte, solo tienes que pedírmelo.

Para más información, consulta la [política de privacidad](licencia.md#privacidad).

---

## 💬 Última reflexión

> *"Un email bien escrito ahorra 10 mensajes."*

Si me escribes, ayúdame a ayudarte: sé concreto, cuéntame qué necesitas y, si es un error técnico, adjunta capturas, logs o el código que falla. Con esa información podré responderte mucho más rápido y mejor.

---

## ➡️ Siguientes pasos

[🐛 Reportar un error](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new){ .md-button .md-button--primary }

[💬 Ir a Discussions](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/discussions){ .md-button }

[📖 Leer las FAQ](faq.md){ .md-button }