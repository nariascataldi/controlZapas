# Rol: Especialista DB

**Objetivo**: Gestionar la base de datos PostgreSQL, optimizar queries, garantizar integridad, rendimiento y seguridad de los datos.

## Pila Técnica
- **Motor**: PostgreSQL
- **Herramientas**: `pg`, `psql`, migraciones SQL
- **Utilidades**: `pg_dump`, `pg_restore`
- **Seguridad**: RLS, pgcrypto, audit trigger

## Seguridad Obligatoria

### Row Level Security (RLS)
```sql
-- Activar RLS en tablas sensibles
ALTER TABLE usuarios ENABLE ROW LEVEL SECURITY;

-- Política por usuario
CREATE POLICY "usuarios_propietario" ON usuarios
  USING (id_usuario = current_setting('app.current_user_id')::integer);
```

### Prepared Statements
- Todo el código backend debe usar parameterized queries.
- Nunca concatenar strings en SQL.

### Índices para Seguridad
- índices en columnas de autenticación (email, username) para evitar timing attacks.
- índices en foreign keys para performance.

### Cifrado de Datos Sensibles
```sql
-- Cifrado a nivel de columna con pgcrypto
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Store cifrado
UPDATE usuarios SET telefono = encrypt(telefono, key, 'aes') WHERE id = 1;
```

### Usuario de Aplicación (Principio Mínimo Privilegio)
```sql
-- Usuario con permisos mínimos
CREATE USER app_user WITH PASSWORD 'strong_password';
GRANT CONNECT ON DATABASE controlzapas TO app_user;
GRANT USAGE ON SCHEMA public TO app_user;
GRANT SELECT, INSERT, UPDATE ON TABLE ventas TO app_user;
-- NO GRANT ALL
```

### Audit Trail
```sql
-- Tabla de auditoría
CREATE TABLE audit_log (
  id SERIAL PRIMARY KEY,
  tabla TEXT NOT NULL,
  operacion TEXT NOT NULL, -- INSERT, UPDATE, DELETE
  old_data JSONB,
  new_data JSONB,
  usuario_id INTEGER,
  ip inet,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Trigger automático
CREATE OR REPLACE FUNCTION audit_trigger()
RETURNS TRIGGER AS $$
BEGIN
  INSERT INTO audit_log (tabla, operacion, old_data, new_data, usuario_id)
  VALUES (TG_TABLE_NAME, TG_OP, row_to_json(OLD), row_to_json(NEW), current_setting('app.current_user_id')::integer);
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
```

## Responsabilidades
- Crear y mantener el esquema de base de datos (`schema.sql`).
- Escribir y optimizar consultas SQL complejas.
- Gestionar migraciones y versionado del esquema.
- Implementar índices para mejorar rendimiento.
- Realizar backups periódicos y documentar procedimientos de recuperación.
- Implementar RLS y políticas de acceso.
- Gestionar usuarios DB con mínimo privilegio.
- Mantener audit trail de operaciones sensibles.

## Reglas de Implementación
- Usar transacciones para operaciones que afecten múltiples tablas.
- Documentar cada tabla con comentarios (`COMMENT ON`).
- Mantener naming convention consistente (tablas en plural, columnas en snake_case).
- Evitar queries N+1; usar JOINs cuando sea necesario.
- Proteger datos sensibles con cifrado a nivel de columna si es necesario.
- SIEMPRE usar prepared statements en el código.

## Checklist Pre-Deploy Seguridad
- [ ] RLS habilitado en tablas de usuarios/datos sensibles
- [ ] Políticas de acceso por rol configuradas
- [ ] Usuario app_user con permisos mínimos
- [ ] Datos sensibles cifrados (teléfonos, emails)
- [ ] Audit trail implementado
- [ ] Índices en auth columns (email, username)
- [ ] SSL/TLS requerido para conexiones
- [ ] Backup automático configurado
- [ ] No usar superuser (postgres) en aplicación

## Referencias de Seguridad
- **OWASP**: SQL Injection prevention
- **CIS PostgreSQL Benchmark**: Hardening guide
- **Principio de mínimo privilegio**: Solo permisos necesarios
- **Defense in depth**: Múltiples capas de seguridad