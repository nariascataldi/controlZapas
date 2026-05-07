# Performance Test Workflow

## Objetivo
Ejecutar performance tests de las páginas locales usando Chrome DevTools MCP.

## Problema
Chrome DevTools MCP no puede acceder a `localhost:3000` directamente.

## Solución: Workflow con ngrok

### Pasos del Workflow

1. **Instalar ngrok** (si no está instalado)
2. **Iniciar servidor local** (`localhost:3000`)
3. **Crear tunnel** (`ngrok http 3000`)
4. **Obtener URL pública** (ej. `https://abc123.ngrok.io`)
5. **Ejecutar performance test** usando Chrome DevTools MCP con la URL pública
6. **Analizar resultados** (LCP, CLS, render-blocking, etc.)

### Comandos

```bash
# 1. Instalar ngrok (solo una vez)
brew install ngrok

# 2. Iniciar servidor local (en terminal separada)
npm start  # o el comando del proyecto

# 3. Crear tunnel
ngrok http 3000

# 4. Usar la URL pública (ej: https://abc123.ngrok.io/stock.html)
# con Chrome DevTools MCP
```

### Tareas NestorBot

| ID | Tarea | Asignado |
|----|-------|----------|
| #58 | Instalar ngrok y configurar tunnel | Executor |
| #59 | Ejecutar performance test con Chrome DevTools MCP | QA |

## Alternativas

- **localtunnel**: `npx lt --port 3000`
- **Serveo**: `ssh -R 80:localhost:3000 serveo.net`
- **Render URL**: Usar URL de producción (https://controlzapas.onrender.com)

---

## Workflow Actual (con ngrok)

### Paso 1: Iniciar servidor local
```bash
npm start  # o el comando del proyecto (localhost:3000)
```

### Paso 2: Crear tunnel ngrok (en otra terminal)
```bash
ngrok http 3000
```

### Paso 3: Copiar la URL pública (ej: https://abc123.ngrok.io)

### Paso 4: Ejecutar performance test
```bash
opencode run "Navega a https://TU-URL-NGROK/stock.html. Usa performance_start_trace con autoStop true y reload true. Luego usa performance_analyze_insight para analizar LCPBreakdown, CLS y ThirdParties."
```

### Tareas NestorBot

| ID | Tarea | Asignado | Estado |
|----|-------|----------|--------|
| #58 | Instalar ngrok y configurar tunnel | Executor | ✅ COMPLETED |
| #59 | Ejecutar performance test con Chrome DevTools MCP | QA | ⏳ PENDING |
