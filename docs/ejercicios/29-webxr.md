---
description: "Ejercicio resuelto 29: 29 — WebXR. Solución comentada paso a paso del Libro del Desarrollador Web."
---
# 29 — WebXR

!!! quote "Ejercicio resuelto"
    Detecta soporte WebXR en el navegador.

---

## 🎯 Objetivo

1. Comprueba si el navegador soporta WebXR.
2. Comprueba si soporta VR inmersiva.
3. Muestra el resultado al usuario.

---

## 💡 Solución

\`\`\`javascript
async function comprobarXR() {
  if (!navigator.xr) {
    console.log('WebXR no soportado');
    return;
  }

  const vrSoportado = await navigator.xr.isSessionSupported('immersive-vr');
  const arSoportado = await navigator.xr.isSessionSupported('immersive-ar');

  console.log('VR:', vrSoportado);
  console.log('AR:', arSoportado);
}

comprobarXR();
\`\`\`

---

## 🧠 Conceptos clave

- \`navigator.xr\`: API de WebXR.
- \`isSessionSupported\`: comprueba soporte.
- \`immersive-vr\` / \`immersive-ar\`: modos.

---

## 🚀 Retos extra

- [ ] Crea una escena 3D con Three.js.
- [ ] Añade un botón "Entrar en VR".
- [ ] Prueba en un Meta Quest real.

---

[← Ejercicio 28](28-ia-frontend.md){ .md-button }
[Ir al ejercicio 30 →](30-web3.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Olvidar comprobar `navigator.xr`**: Si el navegador no lo tiene, la función lanza una excepción en `isSessionSupported`. Asegúrate de validar su existencia antes de usarla.
- **Confundir los modos `immersive-vr` y `immersive-ar`**: Se pueden suponer que ambos se comportan igual, pero `immersive-ar` solo funciona con dispositivos que tienen cámara. Probar en un PC sin cámara dará `false`.

### Reto adicional
Implementa una función que, además de comprobar VR, también verifique si el entorno tiene soporte para *hand tracking* (`hand-tracking`), y muestra un mensaje al usuario. No entregues la solución aquí.
