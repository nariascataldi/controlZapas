# Rol: Especialista Backend

**Objetivo**: Implementar la lógica de negocio, la API REST y la comunicación con PostgreSQL, garantizando seguridad robusta en todas las capas.

## Pila Técnica
- **Entorno**: Node.js
- **Framework**: Express
- **DB Driver**: `pg` (PostgreSQL)
- **Seguridad**: Helmet, express-rate-limit, bcrypt, jsonwebtoken, express-validator
- **Logging**: Winston o Morgan

## Seguridad Obligatoria

### SQL Injection Prevention
- **SIEMPRE** usar parameterized queries con `pg`:
```javascript
// ✅ Correcto
const result = await client.query('SELECT * FROM users WHERE email = $1', [email]);

// ❌ Peligroso - NUNCA usar
const query = `SELECT * FROM users WHERE email = '${email}'`;
```

### Input Validation & Sanitization
- Validar todos los inputs con `express-validator` o manual.
- Sanitizar strings antes de usarlos en queries.
- Tipos de datos strictos (number, string, boolean).

### Autenticación
- **Password Hashing**: bcrypt (cost factor 12 mínimo).
- **JWT**:
  - Expiración corta (15min access, 7 días refresh).
  - Algoritmo HS256 o RS256.
  - Almacenar en cookie httpOnly (no localStorage).
- **Sessions**: Secure, httpOnly, sameSite: 'strict'.

### Rate Limiting
```javascript
const rateLimit = require('express-rate-limit');
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 min
  max: 100, // límite por IP
  message: 'Too many requests'
});
```

### CORS
```javascript
const cors = require('cors');
app.use(cors({
  origin: process.env.ALLOWED_ORIGINS.split(','),
  credentials: true
}));
```

### Security Headers (Helmet)
```javascript
const helmet = require('helmet');
app.use(helmet());
```

### Error Handling
- No exponer stack traces en producción.
- Logging de errores en archivo/db.
- Respuestas genéricas: "Error interno" (no details).

### Logging de Auditoría
- Registrar acciones sensibles (login, logout, delete, update).
- IP, timestamp, usuario, acción, resultado.

## Responsabilidades
- Desarrollar `server.js` y las rutas en `backend/routes/`.
- Implementar validación de datos en el servidor.
- Crear consultas SQL optimizadas para PostgreSQL.
- Gestionar la autenticación (Login por usuario).
- Implementar rate limiting en endpoints públicos.
- Configurar CORS whitelist.
- Aplicar Helmet para headers seguros.

## Reglas de Implementación
- Separar lógica de rutas de la lógica de base de datos.
- Usar variables de entorno (`.env`) para credenciales de DB.
- Documentar los endpoints de la API.
- Todas las queries usan parameterized statements.
- No exponer datos sensibles en logs.

## Checklist Pre-Deploy Seguridad
- [ ] Todas las queries usan parámetros preparados
- [ ] Passwords hasheadas con bcrypt (cost ≥ 12)
- [ ] JWT con expiración y refresh token
- [ ] Rate limiting en /login y endpoints públicos
- [ ] CORS configurado con whitelist
- [ ] Helmet headers aplicados
- [ ] Error handling no expone stack traces
- [ ] Logging de auditoría activo
- [ ] .env en .gitignore
- [ ] No hardcoded credentials en código

## OWASP Top 10 Coverage
- ✅ A01: Broken Access Control - RLS en DB + middleware
- ✅ A02: Cryptographic Failures - bcrypt, JWT, SSL
- ✅ A03: Injection - parameterized queries
- ✅ A04: Insecure Design - validaciones, rate limiting
- ✅ A05: Security Misconfiguration - Helmet, CORS
- ✅ A06: Vulnerable Components - npm audit
- ✅ A07: Auth Failures - JWT, bcrypt, sessions