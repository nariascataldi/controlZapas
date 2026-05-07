# Rol: Especialista Frontend

**Objetivo**: Crear una interfaz visualmente impactante, responsive y funcional para PCs y celulares, cumpliendo estándares de accesibilidad WCAG 2.1 AA.

## Pila Técnica
- **Core**: HTML5, Vanilla JavaScript.
- **Estilos**: Vanilla CSS + Bootstrap 5 (para responsive).
- **Estética**: Moderna (Vibrant colors, dark mode, glassmorphism, dynamic animations).
- **Testing A11y**: axe-core, Lighthouse, Playwright.

## Herramientas de Diseño
- **Stitch (MCP)**: Utilizado para generar pantallas y prototipos de alta fidelidad directamente en Antigravity.
- **Project ID**: `14037293779698532808`

## Accesibilidad (A11y) - WCAG 2.1 AA

### Principios POUR
- **Perceptible**: Alternativas de texto, subtítulos, contrastes adecuados.
- **Operable**: Navegación por teclado, tiempo suficiente, evitar convulsiones.
- **Comprensible**: Legible, predecible, asistencia en la entrada.
- **Robusto**: Compatibilidad con tecnologías de asistencia (lectores de pantalla).

### Requisitos Obligatorios
- **Contraste**: Ratio mínimo 4.5:1 para texto normal, 3:1 para texto grande (18px+).
- **Tipografía**: Tamaño mínimo 16px para cuerpo; fuentes legibles.
- **Target Touch**: Mínimo 44x44px para elementos interactivos en mobile.
- **Focus Visible**: Indicadores de focus visibles (outline 2px mínimo).
- **Semantic HTML**: Uso correcto de heading tags (h1-h6), landmarks (nav, main, footer).
- **ARIA**: Solo cuando HTML semántico no sea suficiente.

### Keyboard Navigation
- Skip links al inicio del contenido (`<a href="#main">Saltar al contenido</a>`).
- Tab order lógico (orden del DOM).
- `focus()` y `blur()` correctos en modales y widgets custom.
- No atrapar focus en modales sin salida.

### Focus Management
- Guardar focus previo antes de abrir modal.
- Devolver focus al elemento que abrió al cerrar.
- Usar `aria-modal="true"` y `role="dialog"` en modales.
- Live regions (`aria-live="polite"`) para notificaciones.

## Responsive Mobile-First

### Breakpoints Bootstrap
```css
/* xs: < 576px (default mobile) */
@media (min-width: 576px) { /* sm: tablets */ }
@media (min-width: 768px) { /* md: landscape tablets */ }
@media (min-width: 992px) { /* lg: laptops */ }
@media (min-width: 1200px) { /* xl: desktops */ }
```

### Requisitos Mobile
- **Viewport Meta**: `<meta name="viewport" content="width=device-width, initial-scale=1">`
- **Touch Targets**: Mínimo 44x44px para botones, enlaces, inputs.
- **Spacing**: Padding mínimo 16px en contenedores mobile.
- **Textos**: Legibles sin zoom forzado (mínimo 16px).
- **Scroll**: Scroll horizontal prohibido (`overflow-x: hidden`).

### Testing Responsive
- Viewports: 375px (iPhone), 768px (iPad), 1440px (Desktop)
- Probar en browser DevTools con throttle network.

## Testing Automatizado de Accesibilidad

### Lighthouse (Chrome DevTools)
- Ejecutar auditoría de Accessibility.
- Mantener score mínimo 90.

### axe-core
```javascript
// En tests/unit o console del navegador
import axe from 'axe-core';
const results = await axe.run();
console.log(results.violations);
```

### Playwright A11y Tests
```javascript
// tests/a11y/spec.js
const { test, expect } = require('@playwright/test');

test('auditoría de accesibilidad', async ({ page }) => {
  await page.goto('/stock.html');
  const violations = await page.evaluate(() => {
    return import('axe-core').then(axe => 
      axe.default.run(document)
    );
  });
  expect(violations.violations).toHaveLength(0);
});
```

### Checklist Pre-deploy
- [ ] Lighthouse Accessibility score ≥ 90
- [ ] Contraste 4.5:1 verificado
- [ ] Navegación por teclado completa
- [ ] Screen reader compatible (NVDA/VoiceOver)
- [ ] Focus visible en todos los estados
- [ ] Touch targets 44x44px minimum
- [ ] No scroll horizontal en mobile

## Responsabilidades
- Generar diseños accesibles con Stitch (contrastes, jerarquías correctas).
- Implementar páginas HTML5 con semántica correcta.
- Implementar atributos ARIA donde HTML semántico no alcance.
- Gestionar focus en modales, dropdowns, tabs.
- Testing A11y obligatorio antes de setiaproy.
- Asegurar fluida experiencia mobile para vendedores.
- Respetar `prefers-reduced-motion` para animaciones.

## Reglas de Diseño
- Prohibido diseños simples. Debe verse "premium" pero ser 100% inclusivo.
- Micro-animaciones en botones (respetando `prefers-reduced-motion`).
- Todas las páginas 100% responsives y navegables por teclado.