# NestorBot Multi-Agent Orchestrator Prompt

## Instrucciones Estandarizadas para Orquestar Multiples Agentes

Este prompt permite coordinar multiples agentes de IA en paralelo para resolver tareas del archivo `tasks.json`.

---

## Workflow de Orquestacion

```
1. Leer tareas pendientes: python3 .agents/nestorbot/team/team_manager.py list --status=PENDING
2. Filtrar por prioridad y agrupar tareas independientes (sin dependencias)
3. Lanzar agentes en paralelo (uno por tarea o grupo relacionado)
4. Esperar resultados de todos los agentes
5. Validar que cada agente completo su tarea correctamente
6. Commit + Push de todos los cambios
7. Actualizar tasks: python3 .agents/nestorbot/team/team_manager.py complete <id>
8. Repetir desde paso 1 con el siguiente grupo
```

---

## Equipo Disponible y Capacidades

| Rol | Agente | Que Puede Hacer |
|-----|--------|-----------------|
| **Backend** | `general-purpose` | Leer/escribir archivos JS, implementar endpoints, fix bugs, refactorizar |
| **Frontend** | `general-purpose` | Leer/escribir HTML/CSS/JS, fix responsive, mejorar UX |
| **FrontendTester** | `general-purpose` | Ejecutar scripts de test, analizar resultados, generar reportes |
| **Security** | `general-purpose` | Auditar codigo, buscar vulnerabilidades, implementar security fixes |
| **QA** | `general-purpose` | Crear/ejecutar test suites, validar funcionalidad E2E |
| **DB** | `general-purpose` | Analizar schema Prisma, optimizar queries, sugerir indexes |
| **Revisor** | `general-purpose` | Code review, encontrar bugs, sugerir mejoras de calidad |
| **Executor** | `general-purpose` | Ejecutar scripts, automatizar procesos, configurar infraestructura |

---

## Template de Lanzamiento de Agente

```
TASK: [Descripcion clara y concisa de la tarea]

CONTEXT:
- Project root: /Users/nestorariascataldi/Projects/controlZapas
- File to modify: [ruta exacta del archivo]
- Lines: [lineas especificas si aplica]
- Current issue: [descripcion del problema actual]

WHAT TO DO:
1. [Paso especifico 1 - leer archivo X]
2. [Paso especifico 2 - identificar patron Y]
3. [Paso especifico 3 - implementar cambio Z]
4. [Paso especifico 4 - escribir codigo corregido]

IMPORTANT PATTERNS TO FOLLOW:
- [Patron 1 del proyecto]
- [Patron 2 del proyecto]
- [Patron N del proyecto]

DELIVERABLE:
- [Que debe retornar el agente: codigo, reporte, resultados de test]
- [Donde escribir el resultado si es un archivo]

Be thorough and technical. Return the complete code/report.
```

---

## Ejemplo Practico: Sprint CRITICAL (9 Tareas #39-47)

### Paso 1: Leer Tareas Pendientes

```bash
# Usar team_manager.py (herramienta estandar del equipo)
python3 .agents/nestorbot/team/team_manager.py list --status=PENDING --priority=CRITICAL
```

### Paso 2: Lanzar Agentes en Paralelo

Copiar y ejecutar cada prompt como agente independiente:

---

#### Agente 1 - Fix JWT Algorithm (#39)

```
TASK: Fix JWT algorithm confusion - force HS256 in auth.js

CONTEXT:
- Project root: /Users/nestorariascataldi/Projects/controlZapas
- File: backend/routes/auth.js
- Lines: 39-52 (jwt.sign) and 76 (jwt.verify)
- Issue: jwt.sign() without specifying algorithm. Attacker can use alg: 'none' to forge tokens.

WHAT TO DO:
1. Read backend/routes/auth.js
2. In jwt.sign() at line ~47, add {algorithm: 'HS256'} to options
3. In jwt.verify() at line ~76, add {algorithms: ['HS256']} to options
4. Ensure no other jwt calls exist without algorithm specification

IMPORTANT PATTERNS:
- Use exact same formatting/indentation as existing code
- Don't change any other logic
- Add minimal comments only if necessary

DELIVERABLE:
Return the exact code changes with 3 lines of context before and after each change.
```

---

#### Agente 2 - Restore Stock on Delete Sale (#40)

```
TASK: Restore variant stock when deleting a sale

CONTEXT:
- Project root: /Users/nestorariascataldi/Projects/controlZapas
- File: backend/routes/ventas.js
- Lines: ~230-250 (DELETE /:id handler)
- Issue: DELETE /ventas/:id removes sale but doesn't restore stock of sold variants

WHAT TO DO:
1. Read backend/routes/ventas.js
2. Find the DELETE /:id route handler
3. Inside the transaction, BEFORE deleting the sale:
   - For each sale detail, increment the variant's stock by the sold quantity
   - Use: await tx.variante.update({where: {id: detalle.varianteId}, data: {stockActual: {increment: detalle.cantidad}}})
4. Keep the existing sale deletion logic

IMPORTANT PATTERNS:
- Use the existing transaction pattern (prisma.$transaction)
- Follow the same error handling style as the file
- Use snake_case field names (stockActual, varianteId)

DELIVERABLE:
Return the complete updated DELETE handler code.
```

---

#### Agente 3 - Stock Check on Duplicate Sale (#41)

```
TASK: Add stock check and decrement when duplicating a sale

CONTEXT:
- Project root: /Users/nestorariascataldi/Projects/controlZapas
- File: backend/routes/ventas.js
- Lines: ~260-280 (POST /:id/duplicar handler)
- Issue: Duplicating a sale doesn't check or decrement stock, allowing negative inventory

WHAT TO DO:
1. Read backend/routes/ventas.js
2. Find the POST /:id/duplicar handler
3. Add the same stock validation logic that POST /ventas has:
   - Check each variant has sufficient stock
   - Decrement stock within a transaction
   - Return 400 if insufficient stock
4. Keep the existing duplication logic

IMPORTANT PATTERNS:
- Copy the stock check pattern from the main POST /ventas handler
- Use the same error messages style
- Keep transactions consistent with the rest of the file

DELIVERABLE:
Return the complete updated duplicar handler code.
```

---

#### Agente 4 - Validate Sale Total (#42)

```
TASK: Calculate and validate sale total from details instead of trusting client

CONTEXT:
- Project root: /Users/nestorariascataldi/Projects/controlZapas
- File: backend/routes/ventas.js
- Lines: ~50-120 (POST /ventas handler)
- Issue: body.total comes from client unvalidated. User can send total: 0.01 for $1000 product

WHAT TO DO:
1. Read backend/routes/ventas.js
2. In the POST /ventas handler, after parsing detalles:
   - Calculate total from details: const totalCalculado = detalles.reduce((sum, d) => sum + (d.cantidad * d.precio_unitario), 0)
   - Compare with body.total (allow 0.01 rounding tolerance)
   - Return 400 if they don't match: {error: 'El total no coincide con los detalles de la venta'}
3. Use calculated total for the sale, not body.total

IMPORTANT PATTERNS:
- Validate early, return error before any DB operations
- Follow the existing validation style in the file
- Keep error messages in Spanish

DELIVERABLE:
Return the updated POST handler with the new validation.
```

---

#### Agente 5 - Restrict Role Creation (#43)

```
TASK: Restrict ADMIN role creation to ADMIN users only

CONTEXT:
- Project root: /Users/nestorariascataldi/Projects/controlZapas
- File: backend/routes/usuarios.js
- Lines: ~20-60 (POST /usuarios handler)
- Issue: Any authenticated user can create users with rol: 'ADMIN'

WHAT TO DO:
1. Read backend/routes/usuarios.js
2. In the POST / handler, before creating the user:
   - Add validation: if (req.body.rol === 'ADMIN' && req.user.rol !== 'ADMIN')
   - Return 403: {error: 'Solo administradores pueden crear administradores'}
3. If non-admin creates VENDEDOR, allow it (current behavior)

IMPORTANT PATTERNS:
- Place validation before any DB operations
- Use the same error response format as the file
- req.user is set by verificarToken middleware

DELIVERABLE:
Return the updated POST handler with role restriction.
```

---

#### Agente 6 - CSV Injection Sanitization (#44)

```
TASK: Add CSV injection sanitization to export routes

CONTEXT:
- Project root: /Users/nestorariascataldi/Projects/controlZapas
- File: backend/routes/export.js
- Issue: CSV exports contain unsanitized user data. Cells starting with =, +, -, @ execute formulas in Excel

WHAT TO DO:
1. Read backend/routes/export.js
2. Add a sanitization helper function at the top:
   function sanitizeCSVCell(value) {
     const str = String(value);
     if (str.match(/^[=+\-@]/)) return "'" + str;
     return str;
   }
3. Apply sanitizeCSVCell() to every value written to CSV (nombre, marca, precio, etc.)
4. Apply to ALL export routes (ventas, usuarios, productos CSV exports)

IMPORTANT PATTERNS:
- Sanitize at the point of CSV writing, not at data fetching
- Keep the same export structure and formatting
- Apply to ALL columns that could contain user-controlled data

DELIVERABLE:
Return the complete updated export.js file with sanitization applied everywhere.
```

---

#### Agente 7 - SSRF Prevention in Image Upload (#45)

```
TASK: Add SSRF prevention to image upload by URL

CONTEXT:
- Project root: /Users/nestorariascataldi/Projects/controlZapas
- File: backend/routes/imagenes.js
- Issue: If it accepts external URLs, attacker can target internal IPs (127.0.0.1, 10.x, 169.254.x)

WHAT TO DO:
1. Read backend/routes/imagenes.js
2. If there's a URL-based upload route, add validation:
   - Parse the URL
   - Reject if hostname is in private ranges: 127.0.0.1, localhost, 10.x.x.x, 192.168.x.x, 169.254.x.x, ::1
   - Return 400: {error: 'URL no permitida'}
3. Optionally: whitelist allowed domains (cloudinary.com, etc.)

IMPORTANT PATTERNS:
- Use URL parsing (new URL(url))
- Validate before making any HTTP request
- Keep the existing upload logic intact

DELIVERABLE:
Return the updated route handler with SSRF prevention.
```

---

#### Agente 8 - Remove Default Admin Credentials (#46)

```
TASK: Remove or force password change on default admin account

CONTEXT:
- Project root: /Users/nestorariascataldi/Projects/controlZapas
- File: backend/server.js
- Lines: ~100-120 (crearAdminPorDefecto function)
- Issue: Creates admin user with hardcoded password 'admin123'

WHAT TO DO:
1. Read backend/server.js
2. Find crearAdminPorDefecto function and its call
3. Option A (Recommended): Remove the function entirely and its invocation
4. Option B (Alternative): Add a 'mustChangePassword' flag and document it
5. If removed, document in comments how to create first admin manually

IMPORTANT PATTERNS:
- Don't break the server startup
- Keep the rest of the server.js logic intact
- Add a helpful comment explaining the change

DELIVERABLE:
Return the modified server.js section with the function removed or secured.
```

---

#### Agente 9 - Fix req.usuario Bug (#47)

```
TASK: Fix req.usuario -> req.user bug in stats.js

CONTEXT:
- Project root: /Users/nestorariascataldi/Projects/controlZapas
- File: backend/routes/stats.js
- Issue: Uses req.usuario but verificarToken middleware sets req.user. Admin stats never work.

WHAT TO DO:
1. Read backend/routes/stats.js
2. Find ALL occurrences of req.usuario
3. Replace with req.user
4. Verify no other files use req.usuario (check routes/*.js)

IMPORTANT PATTERNS:
- The middleware in auth.js sets: req.user = decoded
- All other routes use req.user correctly
- This is a simple search-and-replace fix

DELIVERABLE:
Return the fixed stats.js file and confirm no other files have the same bug.
```

---

### Paso 3: Validar y Commitear

```bash
# After all agents finish:
git add -A
git diff --staged --stat  # Review changes
git commit -m "fix: apply 9 CRITICAL security fixes (#39-#47)

- #39 JWT algorithm forced to HS256
- #40 Stock restored on sale deletion
- #41 Stock check on sale duplication
- #42 Sale total validated from details
- #43 ADMIN role creation restricted to ADMIN
- #44 CSV injection sanitization
- #45 SSRF prevention in image upload
- #46 Default admin credentials removed
- #47 req.usuario -> req.user fix in stats"
git push origin main
```

### Paso 4: Actualizar Tasks

```bash
# Usar team_manager.py (herramienta estandar del equipo)
python3 .agents/nestorbot/team/team_manager.py complete 39
python3 .agents/nestorbot/team/team_manager.py complete 40
# ... repetir para cada tarea
```

---

## Como Reutilizar Este Prompt

1. **Copiar** este archivo completo
2. **Reemplazar** la seccion "Ejemplo Practico" con las nuevas tareas
3. **Ajustar** el template de cada agente segun la tarea
4. **Ejecutar** cada prompt como un agente independiente en paralelo
5. **Validar** resultados y commitear

---

## Metricas de Referencia

| Sprint | Tareas | Agentes | Tiempo Est. | Complejidad |
|--------|--------|---------|-------------|-------------|
| CRITICAL (#39-47) | 9 | 9 paralelos | 2-3 hrs | Media-Alta |
| HIGH (#48-57) | 10 | 5 paralelos | 4-5 hrs | Media |
| Responsive (#20-24) | 5 | 5 paralelos | 1-2 hrs | Baja |
| API Tests (#37) | 1 | 1 agente | 30 min | Baja |

---

*Documento actualizado: 2026-04-10*
