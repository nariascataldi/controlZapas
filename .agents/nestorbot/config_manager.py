#!/usr/bin/env python3
"""
Config Manager for .agents/nestorbot

Proporciona acceso centralizado a toda la configuración del sistema.

Uso:
    from config_manager import get_config, get_dirs, get_roles
    
    dirs = get_dirs()
    roles = get_roles()
    max_agents = get_config("execution.max_concurrent_agents")
"""

import json
import os
from pathlib import Path
from typing import Optional, Dict, Any, List

TEAM_DIR = Path(__file__).parent / "team"
CONFIG_DIR = Path(__file__).parent / "config"
SETTINGS_FILE = CONFIG_DIR / "settings.json"


class ConfigManager:
    _instance = None
    _settings: Dict[str, Any] = {}
    _loaded: bool = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._loaded:
            self._load_settings()
            self._loaded = True
    
    def _load_settings(self) -> None:
        """Carga settings desde config/settings.json"""
        if SETTINGS_FILE.exists():
            with open(SETTINGS_FILE, 'r') as f:
                self._settings = json.load(f)
        else:
            self._settings = {}
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Obtiene un valor de configuración por ruta.
        
        Args:
            key: Ruta con puntos (ej: "execution.mode")
            default: Valor por defecto si no existe
            
        Returns:
            El valor configurado o el default
        """
        keys = key.split(".")
        value = self._settings
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            if value is None:
                return default
        
        return value
    
    def get_all(self) -> Dict[str, Any]:
        """Retorna toda la configuración"""
        return self._settings
    
    def get_dirs(self) -> Dict[str, Path]:
        """Retorna todas las rutas del sistema"""
        dirs = self.get("directories", {})
        return {k: Path(v) for k, v in dirs.items()}
    
    def get_dir(self, name: str) -> Path:
        """Obtiene una ruta específica por nombre"""
        dirs = self.get_dirs()
        if name in dirs:
            return dirs[name]
        
        rel_path = self.get(f"directories.{name}")
        if rel_path:
            return Path(rel_path)
        
        return TEAM_DIR / name
    
    def get_roles(self) -> List[str]:
        """Obtiene la lista de roles disponibles"""
        return self.get("roles", [])
    
    def get_task_states(self) -> Dict[str, List[str]]:
        """Obtiene los estados de tareas por categoría"""
        return self.get("task_states", {
            "active": ["PENDING", "IN_PROGRESS"],
            "terminal": ["COMPLETED"],
            "blocked": ["BLOCKED"]
        })
    
    def get_presence_states(self) -> List[str]:
        """Obtiene los estados de presencia válidos"""
        return self.get("presence_states", [
            "online", "planning", "working", "idle", "blocked", "offline"
        ])
    
    def get_execution_config(self) -> Dict[str, Any]:
        """Obtiene configuración de ejecución"""
        return self.get("execution", {
            "mode": "PARALLEL",
            "default_worker_tools": ["Bash", "Read", "Glob", "Grep"],
            "coordinator_only_tools": ["Agent", "SendMessage", "TaskCreate", "TaskStop"],
            "worker_banned_tools": ["Agent"]
        })
    
    def get_worker_tools(self) -> List[str]:
        """Obtiene herramientas disponibles para workers"""
        return self.get("execution.default_worker_tools", [
            "Bash", "Read", "Glob", "Grep"
        ])
    
    def get_coordinator_tools(self) -> List[str]:
        """Obtiene herramientas exclusivas del coordinator"""
        return self.get("execution.coordinator_only_tools", [
            "Agent", "SendMessage", "TaskCreate", "TaskStop"
        ])
    
    def get_worker_banned_tools(self) -> List[str]:
        """Obtiene herramientas prohibidas para workers"""
        return self.get("execution.worker_banned_tools", ["Agent"])
    
    def get_max_concurrent_agents(self) -> int:
        """Obtiene el máximo de agentes concurrentes"""
        return self.get("execution.max_concurrent_agents", 2)
    
    def is_valid_task_state(self, state: str) -> bool:
        """Verifica si un estado de tarea es válido"""
        states = self.get_task_states()
        all_states = (
            states.get("active", []) + 
            states.get("terminal", [])
        )
        return state in all_states
    
    def is_active_state(self, state: str) -> bool:
        """Verifica si un estado es activo (no terminal)"""
        states = self.get_task_states()
        return state in states.get("active", [])
    
    def is_terminal_state(self, state: str) -> bool:
        """Verifica si un estado es terminal"""
        states = self.get_task_states()
        return state in states.get("terminal", [])
    
    def is_valid_presence_state(self, state: str) -> bool:
        """Verifica si un estado de presencia es válido"""
        return state in self.get_presence_states()
    
    def get_notification_config(self, event: str) -> bool:
        """Verifica si una notificación está habilitada"""
        return self.get(f"notifications.{event}", False)
    
    def reload(self) -> None:
        """Recarga configuración desde archivo"""
        self._load_settings()


_config_manager = None

def get_config_manager() -> ConfigManager:
    """Obtiene la instancia singleton del ConfigManager"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager

def get_config(key: str, default: Any = None) -> Any:
    """Alias rápido para get_config_manager().get()"""
    return get_config_manager().get(key, default)

def get_dirs() -> Dict[str, Path]:
    """Alias rápido para get_config_manager().get_dirs()"""
    return get_config_manager().get_dirs()

def get_roles() -> List[str]:
    """Alias rápido para get_config_manager().get_roles()"""
    return get_config_manager().get_roles()


if __name__ == "__main__":
    import sys
    
    cm = get_config_manager()
    
    if len(sys.argv) < 2:
        print("Usage: config_manager.py <command> [args]")
        print("")
        print("Commands:")
        print("  get <key>           Get config value")
        print("  dirs                Show all directories")
        print("  roles               List all roles")
        print("  states              Show task states")
        print("  tools               Show tool configurations")
        print("  all                 Show full config")
        print("")
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "get":
        if len(sys.argv) < 3:
            print("Usage: config_manager.py get <key>")
            sys.exit(1)
        key = sys.argv[2]
        value = cm.get(key)
        print(f"{key} = {value}")
    
    elif cmd == "dirs":
        print("\n=== Directories ===")
        for name, path in cm.get_dirs().items():
            print(f"  {name}: {path}")
        print()
    
    elif cmd == "roles":
        print("\n=== Roles ===")
        for role in cm.get_roles():
            print(f"  - {role}")
        print()
    
    elif cmd == "states":
        print("\n=== Task States ===")
        states = cm.get_task_states()
        for category, state_list in states.items():
            print(f"  {category}: {', '.join(state_list)}")
        print()
    
    elif cmd == "tools":
        print("\n=== Tool Configuration ===")
        print(f"  Worker tools: {', '.join(cm.get_worker_tools())}")
        print(f"  Coordinator tools: {', '.join(cm.get_coordinator_tools())}")
        print(f"  Banned for workers: {', '.join(cm.get_worker_banned_tools())}")
        print(f"  Max concurrent agents: {cm.get_max_concurrent_agents()}")
        print()
    
    elif cmd == "all":
        print("\n=== Full Configuration ===")
        print(json.dumps(cm.get_all(), indent=2))
        print()
    
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
