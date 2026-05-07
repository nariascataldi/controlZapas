# Plan de Mejoras - controlZapas

## Resumen Ejecutivo

Tras la auditoría paralela de 8 áreas, este documento consolida las recomendaciones de mejora priorizadas.

| Área | Estado Actual | Puntuación | Prioridad |
|------|-------------|------------|----------|
| Accesibilidad (A11Y) | Parcial (skip links ✅) | 75% | Media |
| Deploy-to-Vercel | Configurado ⚠️ obsolescencia | 70% | Alta |
| Frontend Design | Moderno Premium | 80% | Mantener |
| Node.js Backend | Bien estructurado | 85% | Media |
| Node.js Best Practices | Parcial | 70% | Media |
| Express Server | Correcto | 85% | Baja |
| Prisma | Configurado | 90% | Baja |
| SEO | Básico OK | 75% | Alta |

---

## 1. SEO - Priority: ALTA

### Estado Actual
- ✅ sitemap.xml con 7 URLs
- ✅ robots.txt
- ✅ Meta description en todas las páginas
- ✅ Canonical URLs
- ✅ Open Graph básico
- ❌ og:image faltante
- ❌ JSON-LD no implementado
- ❌ Twitter Cards no implementado

### Mejoras Pendientes

#### 1.1 Open Graph Images (ALTA)
```html
<meta property="og:image" content="https://controlzapas.app/images/logo.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
```

#### 1.2 Twitter Cards (MEDIA)
```html
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@controlzapas">
<meta name="twitter:image" content="https://controlzapas.app/images/logo.png">
```

#### 1.3 JSON-LD (BAJA)
```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "WebApplication",
  "name": "controlZapas",
  "description": "Sistema de gestión de inventario y ventas para locales de deportes",
  "url": "https://controlzapas.app",
  "applicationCategory": "BusinessApplication"
}
</script>
```

### Archivos a Modificar
- `frontend/login.html`
- `frontend/dashboard.html`
- `frontend/ventas.html`
- `frontend/stock.html`
- `frontend/historial.html`
- `frontend/vendedores.html`

---

## 2. Deploy-to-Vercel - Priority: ALTA

### Estado Actual
- ✅ vercel.json configurado (formato v2 obsoleto)
- ✅ api/index.js entry point
- ✅ Lógica de detección de entorno Vercel
- ❌ .env con credenciales hardcodeadas
- ❌ Formato vercel.json obsoleto

### Mejoras Pendientes

#### 2.1 Actualizar vercel.json (Formato Actualizado)
```json
{
  "框架": "nodejs",
  "buildCommand": "npm run build",
  "installCommand": "npm install",
  "routes": [
    { "src": "/api/(.*)", "dest": "/api/index.js" },
    { "src": "/uploads/(.*)", "dest": "/api/index.js" },
    { "src": "/", "dest": "/frontend/index.html" },
    { "src": "/(.*)", "dest": "/frontend/$1" }
  ]
}
```

#### 2.2 Mover Variables de Entorno a Vercel
El archivo `.env` contiene credenciales sensibles:
- JWT_SECRET
- DATABASE_URL
- CLOUDINARY_URL
- SUPABASE keys

**Acción**: Configurar estas variables en el dashboard de Vercel, NO commitear.

#### 2.3 Verificar Build Script
```json
{
  "scripts": {
    "build": "npx prisma generate --schema=backend/prisma/schema.prisma",
    "start": "node api/index.js"
  }
}
```

---

## 3. Accesibilidad (A11Y) - Priority: MEDIA

### Estado Actual
- ✅ aria-labels (101 ocurrencias)
- ✅ Etiquetas semánticas (main, nav, lang=es)
- ✅ Skip links implementados
- ✅ Focus visible CSS
- ✅ Auditoría existente (.agents/nestorbot/a11y/)
- ⚠️ Tablas sin scope (parcial)

### Mejoras Pendientes

#### 3.1 scope en Tablas (COMPLETADO)
- ✅ dashboard.html - tablas con scope="col"
- ✅ vendedores.html - tabla con scope="col"
- ✅ historial.html - tabla con scope="col"
- ⚠️ stock.html - verificar si faltan

### 3.2 Recomendaciones Adicionales
- Agregar `aria-describedby` en campos complejos
- Validar contraste en elementos nuevos
- Testing con axe-core regularmente

---

## 4. Node.js Backend Patterns - Priority: MEDIA

### Estado Actual
- ✅ Express.js bien configurado
- ✅ Rutasseparadas
- ✅ Middleware de autenticación
- ✅ Transacciones atomic ($transaction)
- ⚠️ Lógica distribuida en rutas

### Mejoras Pendientes

#### 4.1 Estructura de Capas (Recomendada)
```
backend/
├── src/
│   ├── controllers/   # Manejo de requests/responses
│   ├── services/    # Lógica de negocio
│   ├── middleware/  # Middlewares reutilizables
│   ├── config/     # Configuración centralizada
│   └── utils/      # Utilidades
```

#### 4.2 Extraer Middlewares
Los middlewares de autenticación están en `routes/auth.js`. Mover a:
- `backend/middleware/verificarToken.js`
- `backend/middleware/soloAdmin.js`

---

## 5. Node.js Best Practices - Priority: MEDIA

### Estado Actual
- ✅ Try/catch consistente
- ✅ JWT + bcrypt
- ✅ Helmet + CORS + rate limiting
- ❌ Credenciales en .env commitidas
- ❌ Falta asyncHandler reutilizable

### Mejoras Pendientes

#### 5.1 asyncHandler Reutilizable
```javascript
// backend/utils/asyncHandler.js
const asyncHandler = (fn) => (req, res, next) =>
    Promise.resolve(fn(req, res, next)).catch(next);
```

#### 5.2 Validación de Inputs (Zod) - OPCIONAL
```javascript
const loginSchema = z.object({
    nombre: z.string().min(1),
    password: z.string().min(1)
});
```

#### 5.3 .gitignore (CRÍTICO)
Verificar que `.env` esté en .gitignore

---

## 6. Express Server - Priority: BAJA

### Estado Actual
- ✅ Helmet CSP configurado
- ✅ CORS permitido
- ✅ Rate limiting (global + auth)
- ✅ Body parsing
- ⚠️ Manejo de errores básico

### Mejoras (Opcional)
- Agregar Winston/Pino logger
- Agregar timeout de requests
- Agregar compression middleware

---

## 7. Prisma - Priority: BAJA

### Estado Actual
- ✅ Schema con 7 modelos
- ✅ Soporte multi-proveedor
- ✅ Migraciones aplicadas
- ✅ RLS implementado

### Recomendaciones
- Mantener actualizado (v5.22.0 → verificar latest)
- Documentar modelos con comentarios

---

## 8. Frontend Design - Priority: BAJA

### Estado Actual
- ✅ Bootstrap 5.3.3 + CSS custom
- ✅ Paleta coherente
- ✅ Responsive
- ✅ Glassmorphism

### Nota
El diseño está bien. Continuar manteniendo los estándares actuales.

---

## Priorización de Implementación

### Fase 1 (Inmediata - Alta Prioridad)
1. [ ] Agregar og:image a todas las páginas HTML
2. [ ] Mover credenciales a Vercel dashboard
3. [ ] Actualizar vercel.json

### Fase 2 (Corto Plazo - Media Prioridad)
4. [ ] Agregar Twitter Cards
5. [ ] Agregar JSON-LD
6. [ ] Verificar scope en tablas stock.html

### Fase 3 (Medio Plazo -Mejoras)
7. [ ] Crear asyncHandler reutilizable
8. [ ] Refactorizar estructura a capas
9. [ ] Agregar validación Zod

---

## Métricas de Éxito

| Métrica | Target |
|--------|--------|
| Lighthouse SEO | >90 |
| Lighthouse A11Y | >90 |
| Core Web Vitals | Green |
| Páginas con meta description | 100% |
| Páginas con og:image | 100% |

---

*Documento generado: Mayo 2026*