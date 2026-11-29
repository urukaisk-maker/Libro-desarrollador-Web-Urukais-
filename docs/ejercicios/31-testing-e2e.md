---
description: "Ejercicio resuelto 31: un flujo de carrito probado de principio a fin con Playwright. Page Object, datos de prueba y traza en CI. Libro del Desarrollador Web."
---
# 31 — Testing E2E

!!! quote "Ejercicio resuelto"
    Prueba de principio a fin el carrito de una tienda: añadir un producto, cambiar la cantidad y llegar al pago.

---

## 🎯 Objetivo

1. Añadir un producto desde la ficha y comprobar el contador del carrito.
2. Cambiar la cantidad a 2 y verificar que el subtotal se actualiza.
3. Pagar y acabar en `/pedido` con el número de pedido visible.
4. Que el test no dependa de textos que cambian cada semana: usa `data-testid`.

---

## 💡 Solución

Primero el **Page Object**. Es lo que evita acabar con 40 selectores copiados en 12 tests:

```javascript
// tests/e2e/pages/carrito.page.js
export class PaginaCarrito {
  constructor(page) {
    this.page = page;
    this.contador = page.getByTestId('carrito-contador');
    this.subtotal = page.getByTestId('carrito-subtotal');
    this.botonPagar = page.getByRole('button', { name: 'Pagar' });
  }

  async anadirProducto(id) {
    await this.page.goto(`/producto/${id}`);
    await this.page.getByRole('button', { name: 'Añadir al carrito' }).click();
    // El contador se actualiza en cliente: esperamos al texto, no a un timeout.
    await this.contador.filter({ hasText: '1' }).waitFor();
  }

  async ponerCantidad(n) {
    const campo = this.page.getByTestId('linea-cantidad').first();
    await campo.fill(String(n));
    await campo.blur();
  }
}
```

Y el test, con tres casos que cubren lo que de verdad se rompe:

```javascript
// tests/e2e/carrito.spec.js
import { test, expect } from '@playwright/test';
import { PaginaCarrito } from './pages/carrito.page.js';

test.describe('Carrito', () => {
  test.beforeEach(async ({ page }) => {
    // Estado limpio: sin carrito heredado del test anterior.
    await page.addInitScript(() => localStorage.removeItem('carrito'));
  });

  test('añadir un producto suma uno al contador', async ({ page }) => {
    const carrito = new PaginaCarrito(page);
    await carrito.anadirProducto('teclado');
    await expect(carrito.contador).toHaveText('1');
  });

  test('cambiar la cantidad actualiza el subtotal', async ({ page }) => {
    const carrito = new PaginaCarrito(page);
    await carrito.anadirProducto('teclado'); // 89 €
    await carrito.ponerCantidad(2);
    await expect(carrito.subtotal).toHaveText('178,00 €');
  });

  test('pagar lleva a la página de pedido', async ({ page }) => {
    const carrito = new PaginaCarrito(page);
    await carrito.anadirProducto('teclado');
    await carrito.botonPagar.click();
    await expect(page).toHaveURL(/\/pedido\/[A-Z0-9]+/);
    await expect(page.getByTestId('pedido-numero')).toBeVisible();
  });
});
```

La configuración, con traza guardada **solo cuando falla**:

```javascript
// playwright.config.js
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  retries: process.env.CI ? 1 : 0,
  use: {
    baseURL: 'http://localhost:5173',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'movil', use: { ...devices['Pixel 7'] } },
  ],
  webServer: {
    command: 'npm run dev',
    url: 'http://localhost:5173',
    reuseExistingServer: !process.env.CI,
  },
});
```

```bash
# En local, viendo el navegador. En CI, sin él.
npx playwright test --headed
npx playwright test --reporter=html
npx playwright show-trace test-results/.../trace.zip
```

---

## 🧠 Conceptos clave

- **`data-testid` para la estructura, roles para la acción**: `getByRole('button', {name})` comprueba además que el botón es accesible.
- **`webServer`** arranca la app antes de los tests; te ahorra el `sleep 5` y el fallo intermitente del primer test.
- **`retries: 1` solo en CI**: en local quieres ver el fallo, no que se tape.
- **`trace: 'on-first-retry'`** te da el vídeo, la red y el DOM del momento exacto del fallo.
- Un test E2E debe poder ejecutarse **en cualquier orden**: el `beforeEach` limpia el estado.

---

## 🚀 Retos extra

- [ ] Añade un cuarto caso: pagar con el carrito vacío debe deshabilitar el botón.
- [ ] Sustituye el producto real por `page.route('**/api/productos/**')` con un mock y comprueba que el test no necesita backend.
- [ ] Prueba el flujo en móvil (el proyecto `movil` ya está configurado) y arregla lo que se salga de pantalla.
- [ ] Mide: `npx playwright test --reporter=json` y calcula cuánto tarda cada caso.

---

[← Ejercicio 30](30-web3.md){ .md-button }
[Ir al ejercicio 32 →](32-server-components.md){ .md-button .md-button--primary }

## Errores frecuentes y variante extra

- **Error 1:** usar `page.waitForTimeout(2000)` en vez de esperar a un elemento o a una URL. Es la causa número uno de tests que fallan en CI y pasan en local.
- **Error 2:** seleccionar por texto visible («Añadir al carrito») cuando ese texto es además el nombre del test. Cambiar una palabra rompe 20 tests.
- **Error 3:** dejar datos entre tests (localStorage, cookies, base de datos) y confiar en el orden de ejecución.

**Reto adicional:** añade un test que compruebe que el carrito **sobrevive a recargar la página**. Es el caso que se rompe cuando alguien cambia `localStorage` por estado en memoria.
