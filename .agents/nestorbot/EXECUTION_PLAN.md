# Plan de Ejecución - NestorBot

## Resumen

| Fase | Descripción | Tareas | Prioridad |
|------|-------------|--------|-----------|
| **Fase 1** | Seguridad Crítica | #32 | CRITICAL |
| **Fase 2** | Testing Responsive | #14, #24, #60-66 | HIGH |
| **Fase 3** | Backend Fixes | #71-77 | HIGH |
| **Fase 4** | Frontend Refactor | #34, #68-69 | MEDIUM |
| **Fase 5** | DB & QA | #78-83 | MEDIUM/LOW |
| **Fase 6** | DevOps | #70, #84 | MEDIUM/HIGH |

---

## Fase 1: Seguridad Crítica 🔴

| # | Descripción | Asignado |
|---|-------------|----------|
| **#32** | Eliminar credenciales expuestas de Git y configuración | Security |

**Acciones:**
1. Revisar `.env` y credenciales en código
2. Ejecutar `git filter-branch` o BFG para limpiar historial
3. Actualizar credenciales en Supabase/Database
4. Verificar que no queden secrets en archivos

---

## Fase 2: Testing Responsive

| # | Descripción | Asignado |
|---|-------------|----------|
| **#14** | Testing Responsive - Mobile 375x667 | Frontend Tester |
| **#24** | Testing responsive /vendedores.html (5 viewports) | FrontendTester |
| **#60** | Testing responsive /login.html (5 viewports) | FrontendTester |
| **#61** | Testing responsive /dashboard.html (5 viewports) | FrontendTester |
| **#62** | Testing responsive /ventas.html (5 viewports) | FrontendTester |
| **#63** | Testing responsive /index.html (5 viewports) | FrontendTester |
| **#64** | Testing responsive /historial.html (5 viewports) | FrontendTester |
| **#65** | Testing responsive /stock.html (5 viewports) | FrontendTester |
| **#66** | Testing responsive /vendedores.html (5 viewports) | FrontendTester |

**Viewports:** 375px, 768px, 1024px, 1440px, 1920px

**Entregables:** Reporte de errores responsive por página

---

## Fase 3: Backend Fixes

| # | Descripción | Asignado |
|---|-------------|----------|
| **#71** | Corregir endpoint duplicado /api/productos | Backend |
| **#72** | Corregir endpoint duplicado /export/pdf | Backend |
| **#73** | Eliminar 18 console.log en routes/auth.js | Backend |
| **#74** | Agregar validación campos requeridos en POST | Backend |
| **#75** | Validación enum metodo_pago/estado en POST/PUT | Backend |
| **#76** | Corregir API incorrecta prisma.variante.updateMany | Backend |
| **#77** | Actualizar jest ^30.3.0 a versión estable | Backend |

**Acciones:**
1. Revisar `backend/routes/` para encontrar duplicados
2. Limpiar console.log restantes
3. Validar schéma de Prisma para enums
4. Actualizar dependencias

---

## Fase 4: Frontend Refactor

| # | Descripción | Asignado |
|---|-------------|----------|
| **#34** | Mejorar manejo de errores en api.js | Frontend |
| **#68** | Refactorizar stock.js - función demasiado larga | Frontend |
| **#69** | Refactorizar historial.js - función renderer | Frontend |

---

## Fase 5: DB & QA

| # | Descripción | Asignado |
|---|-------------|----------|
| **#78** | Agregar índice en Cliente.nombre para текст.поиск | DB |
| **#79** | Verificar migration add_cloudinary_publishable | DB |
| **#80** | Agregar índice compuesto Venta(fecha, vendedor_id) | DB |
| **#81** | Investigar y corregir workflow Tests - 1 failing | QA |
| **#82** | Agregar tests para endpoint /api/clientes | QA |
| **#83** | Agregar tests para endpoint /api/reportes | QA |
| **#25** | Code review de todo el código nuevo | Revisor |

---

## Fase 6: DevOps

| # | Descripción | Asignado |
|---|-------------|----------|
| **#70** | Revisar dependencias package.json desact. | Executor |
| **#84** | Configurar GitHub Actions para CI automática | Executor |

---

## Orden de Ejecución Recomendado

```
Semana 1:
├── Día 1-2: #32 (Security - CRÍTICO)
├── Día 3-4: #71-73 (Backend duplicates + console.log)
└── Día 5:   #74-77 (Backend validaciones)

Semana 2:
├── Día 1-2: #60-66 (Testing responsive - 7 páginas)
├── Día 3:   #14, #24 (Testing adicionales)
└── Día 4-5: #34, #68-69 (Frontend refactor)

Semana 3:
├── Día 1-2: #78-80 (DB índices)
├── Día 3-4: #81-83 (QA tests)
└── Día 5:   #25 (Code review)

Semana 4:
├── Día 1-2: #70 (Dependencies)
├── Día 3-4: #84 (GitHub Actions CI)
└── Día 5:   Revisión final
```

---

## Métricas Objetivo

- **Semana 1:** 12 tareas completadas
- **Semana 2:** 12 tareas completadas  
- **Semana 3:** 7 tareas completadas
- **Semana 4:** 2 tareas completadas

**Total:** 30 tareas → 33 días de trabajo