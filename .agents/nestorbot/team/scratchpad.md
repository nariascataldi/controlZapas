# Team Scratchpad

Memoria compartida entre todos los agentes del equipo. Aquí se documenta conocimiento, patrones descubiertos y notas de implementación.

---

## [General]

Información global del proyecto.

- Proyecto: controlZapas - Sistema de gestión de ventas de zapatillas
- Stack: Node.js + Express, Bootstrap + Vanilla JS, SQLite/PostgreSQL
- Modo de ejecución: PARALLEL

---

## [Backend]

Notas sobre la implementación del backend.

### Endpoints Implementados

- `/api/auth/login` - Login con JWT
- `/api/auth/verify` - Verificar token
- `/api/productos` - CRUD productos
- `/api/ventas` - CRUD ventas con transacciones
- `/api/usuarios` - CRUD vendedores
- `/api/stats/*` - Estadísticas y KPIs

### Patrones Descubiertos

- Usar transacciones para ventas (rollback si falla stock)
- Middleware de auth con JWT en headers
- Validación de inputs en servidor

### Notas Debugging

- SQLite: database.db en backend/
- PostgreSQL: Variables de entorno en .env

---

## [Frontend]

Notas sobre la implementación frontend.

### Vistas

- `login.html` - Glassmorphism premium
- `stock.html` - Grid cards con filtros, stats dashboard
- `historial.html` - Tabla con paginación y sorting
- `vendedores.html` - Gestión de vendedores
- `dashboard.html` - KPIs y gráficos

### Patrones UI

- Bootstrap 5 + CSS custom glassmorphism
- API calls via fetch() con Bearer token
- Responsive con breakpoints móvil

### Componentes Reutilizables

- Modal genérico para confirmaciones
- Toast notifications
- Tabla con sort/pagination

---

## [DB]

Notas sobre el esquema de base de datos.

### Tablas Principales

- `usuarios` - Vendedores y admins
- `productos` - Zapatillas con precios
- `ventas` - Registro de ventas
- `detalle_venta` - Items por venta
- `historial_cliente` - Trazabilidad

### Índices

- idx_ventas_fecha en ventas(fecha)
- idx_productos_modelo en productos(modelo)

---

## [QA]

Notas de testing.

### Test Coverage Targets

- Rutas: 90%
- Controllers: 85%
- Services: 80%
- **Accesibilidad (A11y)**: 100% de errores críticos/serios corregidos (Axe/Lighthouse)

### Tests Implementados

- auth.test.js - Login, JWT, middlewares
- productos.test.js - CRUD productos
- ventas.test.js - Transacciones, stock
- usuarios.test.js - CRUD vendedores
- **a11y_audit.test.js** - Auditoría automatizada de todas las vistas con axe-core

### Checklist de QA A11y
- [ ] Contraste de Color (WCAG 2.1 AA): Ratio 4.5:1 / 3:1.
- [ ] Navegación por Teclado: Todos los elementos interactivos tinen focus visible.
- [ ] Semántica ISO 30071-1: Uso correcto de roles ARIA y HTML5 semántico.
- [ ] Escalabilidad: Zoom 200% sin pérdida de funcionalidad.

---

## [Revisor]

Notas de code review.

### Issues Detectados

- XSS potential en inputs de cliente (sanitizar)
- SQL injection en query dinámica (usar parameterized queries)

### Mejores Prácticas

- Siempre validar en servidor, no solo frontend
- Usar transacciones para operaciones multi-tabla
- Logs para debugging, no para datos sensibles

---

*Última actualización: 2026-04-02*
