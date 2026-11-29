---
description: "Ejercicio resuelto 34: Dockerfile multi-stage para React y Vite, imagen final de 28 MB con nginx, caché de capas y build reproducible. Libro del Desarrollador Web."
---
# 34 — Docker

!!! quote "Ejercicio resuelto"
    Empaqueta una app de Vite en una imagen que pese menos de 30 MB y que se reconstruya en un segundo cuando solo cambia el código.

---

## 🎯 Objetivo

1. Un `Dockerfile` **multi-stage**: compilar con Node, servir con nginx.
2. Cachear `npm ci` para que un cambio en el código no reinstale dependencias.
3. Imagen final sin Node, sin `node_modules` y sin código fuente.
4. Un `healthcheck` que detecte que nginx está vivo de verdad.

---

## 💡 Solución

```dockerfile
# Dockerfile

# --- Etapa 1: dependencias -------------------------------------------
FROM node:22-alpine AS deps
WORKDIR /app
# Solo los ficheros de dependencias: si el código cambia, esta capa se reutiliza.
COPY package.json package-lock.json ./
RUN npm ci

# --- Etapa 2: build ---------------------------------------------------
FROM node:22-alpine AS build
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
# Vite incrusta las VITE_* en el bundle: se pasan como argumento, no como secreto.
ARG VITE_API_URL=/api
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build

# --- Etapa 3: imagen final --------------------------------------------
FROM nginx:1.27-alpine AS final
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -qO- http://localhost/ >/dev/null 2>&1 || exit 1
```

El `nginx.conf` que sirve una SPA sin romper las rutas:

```nginx
# nginx.conf
server {
    listen 80;
    root /usr/share/nginx/html;
    index index.html;

    # Assets con hash en el nombre: se pueden cachear para siempre.
    location /assets/ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # SPA: cualquier ruta QUE NO sea un fichero va a index.html.
    location / {
        try_files $uri $uri/ /index.html;
    }

    gzip on;
    gzip_types text/css application/javascript application/json image/svg+xml;
}
```

Y el `.dockerignore`, que es donde se pierden los builds lentos:

```gitignore
# .dockerignore
node_modules
dist
.git
.env
.env.*
*.md
coverage
```

```bash
docker build -t mi-app:1.0 .
docker images mi-app:1.0          # apunta el tamaño: ~28 MB con alpine
docker run --rm -p 8080:80 mi-app:1.0
curl -s localhost:8080 | head -3
```

---

## 🧠 Conceptos clave

- **El orden de las capas es la caché.** `COPY package*.json` antes que `COPY . .` es la diferencia entre 5 segundos y 90.
- **`npm ci` y no `npm install`**: instala exactamente el `package-lock.json` y falla si no coincide.
- **Multi-stage = la imagen final no es el build.** Node se queda fuera; el atacante no encuentra `npm`.
- **`try_files $uri $uri/ /index.html`**: sin esto, recargar en `/pedidos` da 404.
- **`VITE_*` no son secretos**: acaban en el JavaScript del navegador. Los secretos se pasan en tiempo de ejecución.

---

## 🚀 Retos extra

- [ ] Usa `nginx:alpine` con `--platform=linux/amd64,linux/arm64` y compáralo con una imagen normal de nginx.
- [ ] Añade un segundo servicio al `docker-compose.yml` (una API en Node) y haz que nginx le haga proxy en `/api/`.
- [ ] Escanea la imagen: `docker scout cves mi-app:1.0` o `trivy image mi-app:1.0`. Apunta cuántas vulnerabilidades hay en `node:22-alpine` frente a `node:22`.
- [ ] Mide el tiempo de build con y sin caché: `docker build --no-cache` frente a `docker build`.

---

[← Ejercicio 33](33-edge-computing.md){ .md-button }
[Ir al ejercicio 35 →](35-graphql.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Error 1:** `COPY . .` antes de instalar dependencias. Cada cambio en un `.css` reinstala 400 paquetes.
- **Error 2:** imagen final `node:22` con `npm start`. Pesa 200 MB más y trae un servidor de desarrollo a producción.
- **Error 3:** copiar el `.env` dentro de la imagen. Queda en el historial de capas aunque lo borres después.
- **Error 4:** olvidar el `.dockerignore` y meter `node_modules` del host (con binarios de otra arquitectura) dentro del contenedor.

**Reto adicional:** consigue que la imagen final **pese menos de 10 MB**. Pista: nginx no es la única opción; un binario estático (Caddy, o `http-server` compilado con `pkg`) puede servir la misma carpeta. Compara el resultado con el de nginx y decide con datos cuál te quedas.
