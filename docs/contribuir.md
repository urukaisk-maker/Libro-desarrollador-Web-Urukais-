# 🤝 Cómo contribuir

!!! quote "Este libro es de todos"
    El **Libro del Desarrollador Web** es un proyecto open source. Eso significa que **tú también puedes formar parte de él**, aunque no sepas programar. Hay muchas formas de ayudar, y todas cuentan.

---

## 🌟 ¿Por qué contribuir?

Contribuir a un proyecto open source tiene muchos beneficios:

| Beneficio | Por qué importa |
| :--- | :--- |
| **Aprendes haciendo** | Leer código ajeno y proponer mejoras es una de las mejores formas de crecer como desarrollador. |
| **Añades experiencia a tu CV** | Las contribuciones a proyectos open source son visibles públicamente y muy valoradas en entrevistas. |
| **Conoces gente** | La comunidad de este proyecto está formada por personas que comparten tus intereses. |
| **Mejoras el libro** | Cada corrección, sugerencia o traducción beneficia a miles de lectores. |
| **Apareces en los agradecimientos** | Todas las personas que contribuyen aparecen en la página de [Agradecimientos](agradecimientos.md). |

!!! tip "No hace falta ser experto"
    Muchas de las contribuciones más valiosas son de personas que **están aprendiendo**. Un principiante detecta fallos de claridad que un experto pasa por alto.

---

!!! tip "¿Poco tiempo? Empieza por aquí"
    La página [**Tu primera contribución en 15 minutos**](contribuir-primera-vez.md) tiene el camino corto: una errata, un enlace roto o una propuesta de ejercicio, con los comandos copiables y el mensaje de commit ya escrito.

!!! tip "¿Quieres promocionar el libro?"
    Tienes un [póster listo para compartir](#promocionar-el-libro) al final de esta página: una imagen de 1080 × 1350 con código QR, pensada para enviar por WhatsApp, Telegram o mailing.

## 🎯 Formas de contribuir

### 1. Reportar un error 🐛

Si encuentras un enlace roto, una errata, un código que no funciona o una explicación confusa:

1. **Busca primero** si ya existe un issue abierto:
   [Issues del proyecto](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues)
2. Si no existe, **abre uno nuevo**:
   [Nuevo issue](https://github.com/urukaisk-maker/Libro-desarrollador-Web-Urukais-/issues/new)
3. Rellena la plantilla con:
   - **Qué esperabas** que pasara
   - **Qué pasó realmente**
   - **Cómo reproducirlo** (captura, URL, código…)
   - **Tu entorno** (navegador, sistema operativo…)

!!! example "Plantilla de issue para errores"
    ````markdown
    **Descripción**
    Al copiar el código del capítulo 03, la página no muestra el color azul esperado.

    **Cómo reproducir**
    1. Ir a `https://libro.urukais.com/capitulos/03-css-basico/`
    2. Copiar el ejemplo del bloque "Colors"
    3. Pegar en un archivo HTML
    4. Abrir en el navegador

    **Esperado**
    El texto debería ser azul (`#00bcd4`).

    **Real**
    El texto aparece negro.

    **Entorno**
    - Navegador: Firefox 121
    - Sistema: Garuda Linux
    ````

---

## 📣 Promocionar el libro {#poster-promocional}

<p markdown>
<a href="../assets/poster-libro.png" download="poster-libro-urukais.png" class="md-button md-button--primary" target="_blank" rel="noopener">⬇️ Descargar el póster</a>
<a href="presentacion.html" class="md-button" target="_blank" rel="noopener">🎬 Ver la presentación</a>
</p>

El póster es una imagen de **1080 × 1350** (formato vertical de chat: WhatsApp y Telegram
no la recortan) con la portada, las cifras del libro y un QR a `libro.urukais.com`.

Sirve para:

- Enviarlo a un compañero o a un grupo de clase.
- Imprimirlo para una charla o una feria.
- Compartirlo en redes: se lee en el móvil sin abrir el enlace.

!!! question "¿Por qué no un PDF?"
    Un PDF se abre con otra app, pesa más y muchos móviles lo comprimen hasta dejarlo
    ilegible. Una imagen se ve directamente en el chat y el QR se escanea desde ahí.

El póster se regenera con `python scripts/poster/generar_poster.py` (necesita
`pip install -r requirements-dev.txt`). Si compartes el enlace directo, es `https://libro.urukais.com/assets/poster-libro.png`.
