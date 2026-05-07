#!/usr/bin/env python3
"""
Feature Gates System for .agents/nestorbot

Permite consultar y controlar features del sistema multi-agente.
Los features pueden ser habilitados via:
1. config/features.json (default)
2. Variables de entorno ANTIGRAVITY_FEATURE_<NAME>

Uso:
    from feature_gate import is_feature_enabled, get_feature, list_features
    is_feature_enabled("SCRATCHPAD")
"""

import json
import os
from pathlib import Path
from typing import Optional, Dict, Any, List

TEAM_DIR = Path(__file__).parent / "team"
CONFIG_DIR = Path(__file__).parent / "config"
FEATURES_FILE = CONFIG_DIR / "features.json"


class FeatureGate:
    _instance = None
    _features: Dict[str, Any] = {}
    _loaded: bool = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._loaded:
            self._load_features()
            self._loaded = True
    
    def _load_features(self) -> None:
        """Carga features desde config/features.json"""
        if FEATURES_FILE.exists():
            with open(FEATURES_FILE, 'r') as f:
                data = json.load(f)
                self._features = data.get("features", {})
        else:
            self._features = {}
    
    def _check_env_override(self, feature_name: str, env_var: str) -> Optional[bool]:
        """Verifica si hay override por variable de entorno"""
        env_value = os.environ.get(env_var)
        if env_value is None:
            return None
        
        truthy = {"1", "true", "yes", "on"}
        return env_value.lower() in truthy
    
    def is_enabled(self, name: str) -> bool:
        """
        Verifica si un feature está habilitado.
        
        Args:
            name: Nombre del feature (ej: "SCRATCHPAD", "SWARM")
            
        Returns:
            True si el feature está habilitado, False si no
        """
        name = name.upper()
        
        if name not in self._features:
            env_var = f"ANTIGRAVITY_FEATURE_{name}"
            env_value = self._check_env_override(name, env_var)
            if env_value is not None:
                return env_value
            return False
        
        feature = self._features[name]
        
        env_var = feature.get("env_var")
        if env_var:
            env_override = self._check_env_override(name, env_var)
            if env_override is not None:
                return env_override
        
        return feature.get("enabled", False)
    
    def get_feature(self, name: str) -> Optional[Dict[str, Any]]:
        """Obtiene la configuración completa de un feature"""
        name = name.upper()
        return self._features.get(name)
    
    def get_all_features(self) -> Dict[str, Dict[str, Any]]:
        """Retorna todos los features con su estado actual"""
        result = {}
        for name, config in self._features.items():
            result[name] = {
                "enabled": self.is_enabled(name),
                "description": config.get("description", ""),
                "env_var": config.get("env_var"),
                **config
            }
        return result
    
    def list_enabled(self) -> List[str]:
        """Lista todos los features habilitados"""
        return [name for name in self._features if self.is_enabled(name)]
    
    def list_disabled(self) -> List[str]:
        """Lista todos los features deshabilitados"""
        return [name for name in self._features if not self.is_enabled(name)]
    
    def enable(self, name: str) -> bool:
        """Habilita un feature (solo afecta runtime, no el archivo)"""
        name = name.upper()
        if name in self._features:
            self._features[name]["enabled"] = True
            return True
        return False
    
    def disable(self, name: str) -> bool:
        """Deshabilita un feature (solo afecta runtime, no el archivo)"""
        name = name.upper()
        if name in self._features:
            self._features[name]["enabled"] = False
            return True
        return False
    
    def requires_unlock(self, name: str) -> bool:
        """Verifica si un feature requiere unlock"""
        name = name.upper()
        feature = self.get_feature(name)
        if feature:
            return feature.get("requires_unlock", False)
        return False
    
    def get_unlock_signal(self, name: str) -> Optional[str]:
        """Obtiene la señal de unlock para un feature"""
        name = name.upper()
        feature = self.get_feature(name)
        if feature:
            return feature.get("unlock_signal")
        return None
    
    def reload(self) -> None:
        """Recarga features desde archivo"""
        self._load_features()


_feature_gate = None

def get_feature_gate() -> FeatureGate:
    """Obtiene la instancia singleton del FeatureGate"""
    global _feature_gate
    if _feature_gate is None:
        _feature_gate = FeatureGate()
    return _feature_gate

def is_feature_enabled(name: str) -> bool:
    """
    Verifica si un feature está habilitado.
    
    Alias rápido para get_feature_gate().is_enabled(name)
    """
    return get_feature_gate().is_enabled(name)

def get_feature(name: str) -> Optional[Dict[str, Any]]:
    """Obtiene configuración de un feature"""
    return get_feature_gate().get_feature(name)

def list_features() -> Dict[str, Dict[str, Any]]:
    """Lista todos los features"""
    return get_feature_gate().get_all_features()

def list_enabled() -> List[str]:
    """Lista features habilitados"""
    return get_feature_gate().list_enabled()

def list_disabled() -> List[str]:
    """Lista features deshabilitados"""
    return get_feature_gate().list_disabled()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: feature_gate.py <command> [args]")
        print("")
        print("Commands:")
        print("  list                  List all features")
        print("  enabled               List enabled features")
        print("  disabled              List disabled features")
        print("  check <feature>       Check if feature is enabled")
        print("  require <feature>     Exit 0 if enabled, 1 if disabled")
        print("")
        sys.exit(0)
    
    cmd = sys.argv[1]
    gate = get_feature_gate()
    
    if cmd == "list":
        features = list_features()
        print("\n=== Feature Gates ===")
        for name, info in sorted(features.items()):
            status = "✅" if info["enabled"] else "❌"
            print(f"  {status} {name}: {info.get('description', '')}")
        print()
    
    elif cmd == "enabled":
        print("Enabled features:", ", ".join(list_enabled()) or "None")
    
    elif cmd == "disabled":
        print("Disabled features:", ", ".join(list_disabled()) or "None")
    
    elif cmd == "check":
        if len(sys.argv) < 3:
            print("Usage: feature_gate.py check <feature>")
            sys.exit(1)
        name = sys.argv[2]
        enabled = is_feature_enabled(name)
        print(f"{name}: {'ENABLED' if enabled else 'DISABLED'}")
    
    elif cmd == "require":
        if len(sys.argv) < 3:
            print("Usage: feature_gate.py require <feature>")
            sys.exit(1)
        name = sys.argv[2]
        if not is_feature_enabled(name):
            print(f"Feature '{name}' is disabled")
            sys.exit(1)
    
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
