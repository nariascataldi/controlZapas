# Nestorbot - Sistema Multi-Agente

Sistema de orquestación multi-agente que permite coordinar un equipo de agentes inteligentes trabajando en paralelo sobre el mismo proyecto.

---

## ✅ Implementación Completada: Fases 1-5

### Archivos Creados/Modificados

| Archivo | Descripción |
|---------|-------------|
| `config/features.json` | Feature gates (10 features) |
| `config/settings.json` | Configuración general |
| `feature_gate.py` | `is_feature_enabled()`, list, check |
| `config_manager.py` | Acceso centralizado a config |
| `scratchpad.md` | Memoria compartida |
| `scratchpad_manager.py` | Read/write/lock/unlock |
| `lock_manager.py` | Locks con TTL 10min + semáforos |
| `dependency_graph.py` | DAG + detección ciclos + can_start() |
| `spawn_agent.py` | Pool de max 2 agentes |
| `team_manager.py` | Integración de todos los módulos |
| `SKILL.md` | Documentación actualizada |

### Comandos Nuevos en team_manager.py

```
depgraph [--task=ID]  # Ver gráfica de dependencias
canstart <id>          # Verificar si puede iniciar
blocked                # Listar tareas bloqueadas
ready                  # Listar tareas listas
auto-block             # Auto-bloquear tareas
cycles                 # Detectar ciclos
validate               # Validar DAG
spawn <role> <prompt> # Spawn agente real
agents                 # Listar agentes activos
pool                   # Status del pool
```

### Para Usar

```bash
# Ver tasks listas para iniciar
python3 .agents/nestorbot/team_manager.py ready

# Ver gráfica de dependencias
python3 .agents/nestorbot/team_manager.py depgraph --task=5

# Verificar si una tarea puede iniciar
python3 .agents/nestorbot/team_manager.py canstart 10

# Listar features
python3 .agents/nestorbot/feature_gate.py list

# Ver locks activos
python3 .agents/nestorbot/lock_manager.py list
```

---

## Estructura del Proyecto

```
.agents/nestorbot/
├── config/                    # Configuración
│   ├── features.json          # Feature gates
│   └── settings.json          # Configuración general
├── team/                     # Infraestructura del equipo
│   ├── tasks.json            # Lista de tareas
│   ├── presence.json         # Estado de agentes
│   ├── scratchpad.md         # Memoria compartida
│   ├── broadcast.msg         # Mensajes globales
│   ├── decisions.log         # Memoria estratégica
│   ├── locks/                # Semáforos de edición
│   ├── mailbox/              # Mensajes directos
│   ├── logs/                 # Historial
│   └── roles/                # Definiciones de roles
├── config_manager.py         # Lector de configuración
├── dependency_graph.py       # Grafo de dependencias (DAG)
├── feature_gate.py          # Feature gates
├── lock_manager.py           # Locks con TTL
├── scratchpad_manager.py     # Memoria compartida
├── spawn_agent.py            # Spawn de agentes
├── team_manager.py           # Gestor del equipo
├── tests/                    # Suite de tests
├── SKILL.md                  # Documentación del skill
└── Staff.md                 # Stack técnico del proyecto
```

---

## Inicio Rápido

```bash
# 1. Inicializar infraestructura
python3 .agents/nestorbot/team_manager.py init

# 2. Ver dashboard
python3 .agents/nestorbot/team_manager.py status

# 3. Asignar tarea
python3 .agents/nestorbot/team_manager.py assign "Crear API" Backend --priority=HIGH

# 4. Listar tareas
python3 .agents/nestorbot/team_manager.py list

# 5. Ver tareas listas para iniciar
python3 .agents/nestorbot/team_manager.py ready
```

---

## Comandos Principales

### Gestión de Tareas

```bash
# Inicializar equipo
python3 .agents/nestorbot/team_manager.py init

# Asignar tarea
python3 .agents/nestorbot/team_manager.py assign "Titulo" Backend --deps=1,2 --priority=HIGH

# Listar tareas
python3 .agents/nestorbot/team_manager.py list
python3 .agents/nestorbot/team_manager.py list --status=IN_PROGRESS
python3 .agents/nestorbot/team_manager.py list --member=Backend

# Actualizar estado
python3 .agents/nestorbot/team_manager.py update 5 IN_PROGRESS
python3 .agents/nestorbot/team_manager.py complete 5

# Ver dashboard
python3 .agents/nestorbot/team_manager.py status
```

### Dependencias (DAG)

```bash
# Ver gráfica de dependencias
python3 .agents/nestorbot/team_manager.py depgraph
python3 .agents/nestorbot/team_manager.py depgraph --task=5

# Verificar si puede iniciar
python3 .agents/nestorbot/team_manager.py canstart 5

# Listar tareas bloqueadas
python3 .agents/nestorbot/team_manager.py blocked

# Listar tareas listas
python3 .agents/nestorbot/team_manager.py ready

# Auto-bloquear tareas
python3 .agents/nestorbot/team_manager.py auto-block

# Detectar ciclos
python3 .agents/nestorbot/team_manager.py cycles

# Validar DAG
python3 .agents/nestorbot/team_manager.py validate
```

### Feature Gates

```bash
# Listar features
python3 .agents/nestorbot/feature_gate.py list

# Listar habilitados
python3 .agents/nestorbot/feature_gate.py enabled

# Verificar feature
python3 .agents/nestorbot/feature_gate.py check SCRATCHPAD

# Requerir feature (exit 0 si ok)
python3 .agents/nestorbot/feature_gate.py require AGENT_SPAWN
```

### Locks

```bash
# Adquirir lock
python3 .agents/nestorbot/lock_manager.py acquire backend/routes/auth.js Backend

# Con TTL personalizado
python3 .agents/nestorbot/lock_manager.py acquire file.js Backend --ttl=300

# Liberar lock
python3 .agents/nestorbot/lock_manager.py release backend/routes/auth.js Backend

# Ver locks activos
python3 .agents/nestorbot/lock_manager.py list

# Ver alertas
python3 .agents/nestorbot/lock_manager.py alerts

# Limpiar locks expirados
python3 .agents/nestorbot/lock_manager.py cleanup

# Semáforos
python3 .agents/nestorbot/lock_manager.py sem-acquire api_calls Backend
python3 .agents/nestorbot/lock_manager.py sem-list
```

### Scratchpad

```bash
# Desbloquear para escritura
python3 .agents/nestorbot/scratchpad_manager.py unlock

# Leer scratchpad
python3 .agents/nestorbot/scratchpad_manager.py read

# Escribir en sección
python3 .agents/nestorbot/scratchpad_manager.py write Backend "API implementada"

# Listar secciones
python3 .agents/nestorbot/scratchpad_manager.py sections

# Bloquear sección
python3 .agents/nestorbot/scratchpad_manager.py lock-section Backend Backend

# Backup
python3 .agents/nestorbot/scratchpad_manager.py backup
```

### Spawn de Agentes

```bash
# Spawn agente
python3 .agents/nestorbot/spawn_agent.py spawn Backend "Implementar login API"

# Con herramientas
python3 .agents/nestorbot/spawn_agent.py spawn Frontend "Crear form" --tools=Read,Edit

# Con tarea asignada
python3 .agents/nestorbot/spawn_agent.py spawn QA "Testear" --task=10

# Listar agentes
python3 .agents/nestorbot/spawn_agent.py list

# Status de agente
python3 .agents/nestorbot/spawn_agent.py status agent_001

# Matar agente
python3 .agents/nestorbot/spawn_agent.py kill agent_001

# Pool status
python3 .agents/nestorbot/spawn_agent.py pool
```

### Presencia y Mensajería

```bash
# Ver presencia
python3 .agents/nestorbot/team_manager.py presence

# Broadcast
python3 .agents/nestorbot/team_manager.py broadcast Nestorbot "Mensaje global"

# Mensaje directo
python3 .agents/nestorbot/team_manager.py msg Backend Nestorbot "Hola"
```

---

## Feature Gates

Controla qué funcionalidades están habilitadas.

| Feature | Descripción | Default |
|---------|-------------|---------|
| `MULTI_AGENT` | Orquestación con Director + Workers | ✅ |
| `SCRATCHPAD` | Memoria compartida | ✅ |
| `SWARM` | Modo swarm | ✅ |
| `AGENT_SPAWN` | Spawn de agentes (max 2) | ✅ |
| `TASK_DEPENDENCIES` | DAG de dependencias | ✅ |
| `ADVANCED_LOCKS` | Locks con TTL | ✅ |
| `REVISOR_MODE` | Auto-revisor | ✅ |
| `SECRET_SCAN` | Escaneo de secrets | ✅ |
| `API_SYNC` | Sync con API externa | ❌ |
| `WEBHOOKS` | Notificaciones | ❌ |

### Habilitar via Env

```bash
export ANTIGRAVITY_FEATURE_SCRATCHPAD=1
export ANTIGRAVITY_FEATURE_SWARM=true
```

---

## Estados de Tareas

```
PENDING → PLANNING → WAITING_APPROVAL → APPROVED → IN_PROGRESS → REVIEW → COMPLETED
                        ↑                                    ↓
                     REJECTED ←────────────────────────── BLOCKED
```

### Estados de Presencia

- 🟢 `online` - Agente activo
- 🔵 `working` - Trabajando en tarea
- 🟡 `planning` - Planificando
- ⚪ `idle` - Sin actividad
- 🔴 `blocked` - Bloqueado
- ⚫ `offline` - Desconectado

---

## Roles del Equipo

1. **Director (Nestorbot)** - Estrategia, división de tareas
2. **Arquitecto** - Estructura y patrones
3. **Backend** - Node.js, Express
4. **Frontend** - Bootstrap, Vanilla JS
5. **DB** - PostgreSQL, migraciones
6. **Marketer** - Branding, WhatsApp
7. **QA** - Validación funcional
8. **Revisor** - Code review
9. **Security** - Auditoría
10. **Executor** - Scripts
11. **Memory** - Documentación
12. **API Tester** - Tests de API
13. **Frontend Tester** - Tests de UI

---

## Testing

```bash
# Tests rápidos
python3 .agents/nestorbot/tests/test_nestorbot.py --quick

# Tests completos
python3 -m pytest .agents/nestorbot/tests/ -v

# Solo un módulo
python3 -m pytest .agents/nestorbot/tests/test_nestorbot.py::TestFeatureGate -v

# Con coverage
python3 -m pytest .agents/nestorbot/tests/ --cov=.agents/nestorbot --cov-report=term-missing
```

---

## API Python

```python
from feature_gate import is_feature_enabled
from config_manager import get_config
from lock_manager import get_lock_manager
from scratchpad_manager import get_scratchpad_manager
from dependency_graph import get_dependency_graph
from spawn_agent import get_agent_pool

# Feature gates
if is_feature_enabled("SCRATCHPAD"):
    sm = get_scratchpad_manager()
    sm.unlock()
    sm.write("[Backend]", "API implementada")

# Locks
lm = get_lock_manager()
lm.acquire("file.js", "Backend", ttl=600)

# Dependencias
dg = get_dependency_graph()
can, blockers = dg.can_start(task_id=5)

# Spawn
pool = get_agent_pool()
pool.spawn("Backend", "Implementar API", tools=["Bash", "Read"])
```

---

## Configuración

### features.json

```json
{
  "features": {
    "SCRATCHPAD": {
      "enabled": true,
      "requires_unlock": true,
      "unlock_signal": "SCRATCHPAD_READY"
    },
    "AGENT_SPAWN": {
      "enabled": true,
      "max_agents": 2,
      "worker_simple_mode": true
    }
  }
}
```

### settings.json

```json
{
  "execution": {
    "mode": "PARALLEL",
    "default_worker_tools": ["Bash", "Read", "Glob", "Grep"],
    "max_concurrent_agents": 2
  },
  "task_states": {
    "active": ["PENDING", "IN_PROGRESS"],
    "terminal": ["COMPLETED"]
  }
}
```

---

## Tips

1. **Antes de editar**: Adquirir lock con `lock_manager.py acquire <file> <agent>`
2. **Tareas bloqueadas**: Usar `auto-block` para actualizar estados automáticamente
3. **Scratchpad**: Desbloquear con `SCRATCHPAD_READY` o manualmente
4. **Spawn**: Máximo 2 agentes simultáneos por defecto
5. **Dependencias**: Siempre verificar `canstart` antes de iniciar tarea

---

## Licencia

MIT - NestorBot CLI
