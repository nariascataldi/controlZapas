#!/usr/bin/env python3
"""
Lock Manager for .agents/nestorbot

Sistema de locks con TTL automático y semáforos.

Características:
- TTL de 10 minutos por defecto
- Semáforos para limitar concurrencia
- Alertas para locks pendientes >10 min
- Auto-expiry de locks huérfanos

Uso:
    from lock_manager import LockManager
    
    lm = LockManager()
    if lm.acquire("backend/routes/auth.js"):
        # editar archivo
        lm.release("backend/routes/auth.js")
"""

import json
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Tuple
import fnmatch

TEAM_DIR = Path(__file__).parent / "team"
LOCKS_DIR = TEAM_DIR / "locks"
LOCKS_FILE = LOCKS_DIR / "locks.json"
SEMAPHORES_FILE = LOCKS_DIR / "semaphores.json"
DEFAULT_TTL = 600
ALERT_THRESHOLD = 600


class LockManager:
    _locks: Dict[str, Dict] = {}
    _semaphores: Dict[str, Dict] = {}
    
    def __init__(self):
        LOCKS_DIR.mkdir(parents=True, exist_ok=True)
        self._load_locks()
        self._load_semaphores()
    
    def _load_locks(self) -> None:
        """Carga locks desde archivo"""
        if LOCKS_FILE.exists():
            with open(LOCKS_FILE, 'r') as f:
                self._locks = json.load(f)
        else:
            self._locks = {}
        self._cleanup_expired()
    
    def _load_semaphores(self) -> None:
        """Carga semáforos desde archivo"""
        if SEMAPHORES_FILE.exists():
            with open(SEMAPHORES_FILE, 'r') as f:
                self._semaphores = json.load(f)
        else:
            self._semaphores = {}
    
    def _save_locks(self) -> None:
        """Guarda locks a archivo"""
        with open(LOCKS_FILE, 'w') as f:
            json.dump(self._locks, f, indent=2)
    
    def _save_semaphores(self) -> None:
        """Guarda semáforos a archivo"""
        with open(SEMAPHORES_FILE, 'w') as f:
            json.dump(self._semaphores, f, indent=2)
    
    def _is_expired(self, lock: Dict) -> bool:
        """Verifica si un lock ha expirado"""
        expires_at = datetime.fromisoformat(lock["expires_at"])
        return datetime.now() > expires_at
    
    def _cleanup_expired(self) -> int:
        """Limpia locks expirados, retorna count de removidos"""
        before = len(self._locks)
        self._locks = {
            k: v for k, v in self._locks.items()
            if not self._is_expired(v)
        }
        removed = before - len(self._locks)
        if removed > 0:
            self._save_locks()
        return removed
    
    def acquire(
        self,
        file_path: str,
        agent: str,
        ttl: int = DEFAULT_TTL,
        task_id: Optional[int] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Adquiere un lock para un archivo.
        
        Args:
            file_path: Ruta del archivo a lockear
            agent: Nombre del agente que adquiere el lock
            ttl: Tiempo de vida en segundos (default: 600 = 10min)
            task_id: ID de tarea asociada (opcional)
            
        Returns:
            (success, message)
        """
        self._cleanup_expired()
        
        if file_path in self._locks:
            lock = self._locks[file_path]
            if not self._is_expired(lock):
                if lock["agent"] == agent:
                    lock["expires_at"] = (datetime.now() + timedelta(seconds=ttl)).isoformat()
                    self._save_locks()
                    return True, "Lock refreshed"
                return False, f"Locked by {lock['agent']} until {lock['expires_at']}"
        
        now = datetime.now()
        expires_at = now + timedelta(seconds=ttl)
        
        self._locks[file_path] = {
            "file": file_path,
            "agent": agent,
            "locked_at": now.isoformat(),
            "expires_at": expires_at.isoformat(),
            "ttl_seconds": ttl,
            "task_id": task_id
        }
        
        self._save_locks()
        return True, f"Lock acquired (expires in {ttl}s)"
    
    def release(self, file_path: str, agent: Optional[str] = None) -> Tuple[bool, str]:
        """
        Libera un lock.
        
        Args:
            file_path: Ruta del archivo
            agent: Agente que libera (None = cualquiera puede liberar)
            
        Returns:
            (success, message)
        """
        if file_path not in self._locks:
            return False, "Lock not found"
        
        lock = self._locks[file_path]
        
        if agent and lock["agent"] != agent:
            return False, f"Cannot release: locked by {lock['agent']}"
        
        del self._locks[file_path]
        self._save_locks()
        return True, "Lock released"
    
    def is_locked(self, file_path: str) -> Tuple[bool, Optional[str]]:
        """
        Verifica si un archivo está bloqueado.
        
        Returns:
            (is_locked, locked_by_agent)
        """
        self._cleanup_expired()
        
        if file_path not in self._locks:
            return False, None
        
        return True, self._locks[file_path]["agent"]
    
    def can_edit(self, file_path: str, agent: str) -> Tuple[bool, Optional[str]]:
        """
        Verifica si un agente puede editar un archivo.
        
        Returns:
            (can_edit, reason_if_not)
        """
        locked, by = self.is_locked(file_path)
        
        if not locked:
            return True, None
        
        if by == agent:
            return True, None
        
        return False, f"Locked by {by}"
    
    def get_lock(self, file_path: str) -> Optional[Dict]:
        """Obtiene información de un lock específico"""
        self._cleanup_expired()
        return self._locks.get(file_path)
    
    def get_all_locks(self) -> Dict[str, Dict]:
        """Retorna todos los locks activos"""
        self._cleanup_expired()
        return self._locks.copy()
    
    def get_locks_by_agent(self, agent: str) -> List[Dict]:
        """Retorna todos los locks de un agente"""
        self._cleanup_expired()
        return [
            lock for lock in self._locks.values()
            if lock["agent"] == agent
        ]
    
    def get_pending_alerts(self) -> List[Dict]:
        """Retorna locks que han excedido el threshold de alerta"""
        self._cleanup_expired()
        alerts = []
        threshold = datetime.now() - timedelta(seconds=ALERT_THRESHOLD)
        
        for lock in self._locks.values():
            locked_at = datetime.fromisoformat(lock["locked_at"])
            if locked_at < threshold:
                alerts.append({
                    "file": lock["file"],
                    "agent": lock["agent"],
                    "locked_at": lock["locked_at"],
                    "age_seconds": int((datetime.now() - locked_at).total_seconds())
                })
        
        return alerts
    
    def acquire_semaphore(
        self,
        name: str,
        agent: str,
        limit: int = 1,
        ttl: int = DEFAULT_TTL
    ) -> Tuple[bool, str]:
        """
        Adquiere un semáforo (recurso con límite de concurrencia).
        
        Args:
            name: Nombre del semáforo (ej: "api_calls", "db_connections")
            agent: Agente que adquiere
            limit: Máximo de holders simultáneos (default: 1)
            ttl: TTL en segundos
            
        Returns:
            (success, message)
        """
        if name not in self._semaphores:
            self._semaphores[name] = {
                "limit": limit,
                "holders": []
            }
        
        sem = self._semaphores[name]
        sem["limit"] = limit
        
        active_holders = [
            h for h in sem["holders"]
            if datetime.fromisoformat(h["expires_at"]) > datetime.now()
        ]
        sem["holders"] = active_holders
        
        if len(active_holders) >= limit:
            return False, f"Semaphore '{name}' at capacity ({len(active_holders)}/{limit})"
        
        expires_at = (datetime.now() + timedelta(seconds=ttl)).isoformat()
        active_holders.append({
            "agent": agent,
            "acquired_at": datetime.now().isoformat(),
            "expires_at": expires_at
        })
        
        self._semaphores[name]["holders"] = active_holders
        self._save_semaphores()
        return True, f"Semaphore acquired ({len(active_holders)}/{limit})"
    
    def release_semaphore(self, name: str, agent: str) -> Tuple[bool, str]:
        """Libera un semáforo"""
        if name not in self._semaphores:
            return False, f"Semaphore '{name}' not found"
        
        sem = self._semaphores[name]
        before = len(sem["holders"])
        
        sem["holders"] = [
            h for h in sem["holders"]
            if h["agent"] != agent
        ]
        
        removed = before - len(sem["holders"])
        self._save_semaphores()
        
        if removed > 0:
            return True, "Semaphore released"
        return False, "Not a holder of this semaphore"
    
    def get_semaphore_status(self, name: str) -> Optional[Dict]:
        """Obtiene status de un semáforo"""
        if name not in self._semaphores:
            return None
        
        sem = self._semaphores[name].copy()
        active_holders = [
            h for h in sem["holders"]
            if datetime.fromisoformat(h["expires_at"]) > datetime.now()
        ]
        sem["holders"] = active_holders
        sem["available"] = sem["limit"] - len(active_holders)
        return sem
    
    def list_semaphores(self) -> List[str]:
        """Lista todos los semáforos"""
        return list(self._semaphores.keys())
    
    def cleanup_all(self) -> Dict[str, int]:
        """
        Limpia todos los recursos expirados.
        
        Returns:
            {"locks": count, "semaphores": count}
        """
        locks_before = len(self._locks)
        
        self._locks = {
            k: v for k, v in self._locks.items()
            if not self._is_expired(v)
        }
        
        locks_removed = locks_before - len(self._locks)
        self._save_locks()
        
        sem_removed = 0
        for name in list(self._semaphores.keys()):
            sem = self._semaphores[name]
            before = len(sem["holders"])
            sem["holders"] = [
                h for h in sem["holders"]
                if datetime.fromisoformat(h["expires_at"]) > datetime.now()
            ]
            sem_removed += before - len(sem["holders"])
            
            if not sem["holders"]:
                del self._semaphores[name]
        
        if sem_removed > 0 or locks_removed > 0:
            self._save_semaphores()
        
        return {"locks": locks_removed, "semaphores": sem_removed}
    
    def force_release(self, file_path: str) -> Tuple[bool, str]:
        """Fuerza liberación de un lock (solo para admin)"""
        if file_path in self._locks:
            del self._locks[file_path]
            self._save_locks()
            return True, "Lock force-released"
        return False, "Lock not found"


_lock_manager = None

def get_lock_manager() -> LockManager:
    """Obtiene la instancia singleton del LockManager"""
    global _lock_manager
    if _lock_manager is None:
        _lock_manager = LockManager()
    return _lock_manager


if __name__ == "__main__":
    import sys
    
    lm = get_lock_manager()
    
    if len(sys.argv) < 2:
        print("Usage: lock_manager.py <command> [args]")
        print("")
        print("Commands:")
        print("  acquire <file> [agent]     Acquire lock")
        print("  release <file> [agent]      Release lock")
        print("  status <file>              Check lock status")
        print("  list                       List all locks")
        print("  list --agent=<name>        List locks by agent")
        print("  alerts                     Show pending alerts")
        print("  cleanup                    Cleanup expired locks")
        print("  sem-acquire <name> [agent] Acquire semaphore")
        print("  sem-release <name> [agent]  Release semaphore")
        print("  sem-list                   List semaphores")
        print("  sem-status <name>          Show semaphore status")
        print("  force-release <file>       Force release (admin)")
        sys.exit(0)
    
    cmd = sys.argv[1]
    args = sys.argv[2:]
    
    if cmd == "acquire":
        if len(args) < 1:
            print("Usage: acquire <file> [agent]")
            sys.exit(1)
        
        file_path = args[0]
        agent = args[1] if len(args) > 1 else "Unknown"
        ttl = DEFAULT_TTL
        
        if "--ttl" in args:
            idx = args.index("--ttl")
            if idx + 1 < len(args):
                ttl = int(args[idx + 1])
        
        success, msg = lm.acquire(file_path, agent, ttl)
        print(f"{'✓' if success else '✗'} {msg}")
    
    elif cmd == "release":
        if len(args) < 1:
            print("Usage: release <file> [agent]")
            sys.exit(1)
        
        file_path = args[0]
        agent = args[1] if len(args) > 1 else None
        
        success, msg = lm.release(file_path, agent)
        print(f"{'✓' if success else '✗'} {msg}")
    
    elif cmd == "status":
        if len(args) < 1:
            print("Usage: status <file>")
            sys.exit(1)
        
        lock = lm.get_lock(args[0])
        if lock:
            print(f"  File: {lock['file']}")
            print(f"  Agent: {lock['agent']}")
            print(f"  Locked at: {lock['locked_at']}")
            print(f"  Expires: {lock['expires_at']}")
            print(f"  TTL: {lock['ttl_seconds']}s")
            if lock.get('task_id'):
                print(f"  Task: #{lock['task_id']}")
        else:
            print("  No lock on this file")
    
    elif cmd == "list":
        agent_filter = None
        for i, arg in enumerate(args):
            if arg.startswith("--agent="):
                agent_filter = arg.split("=")[1]
        
        locks = lm.get_all_locks()
        
        if agent_filter:
            locks = {k: v for k, v in locks.items() if v["agent"] == agent_filter}
        
        if not locks:
            print("No active locks")
        else:
            print("\nActive Locks:")
            print(f"{'File':<40} {'Agent':<15} {'Expires':<25} {'Age'}")
            print("-" * 100)
            
            for file_path, lock in sorted(locks.items()):
                age = datetime.now() - datetime.fromisoformat(lock["locked_at"])
                age_str = f"{int(age.total_seconds())}s"
                expires = lock["expires_at"][:19]
                print(f"{file_path:<40} {lock['agent']:<15} {expires:<25} {age_str}")
    
    elif cmd == "alerts":
        alerts = lm.get_pending_alerts()
        if not alerts:
            print("No pending alerts")
        else:
            print(f"\n⚠️  {len(alerts)} Pending Alert(s):")
            for alert in alerts:
                print(f"  • {alert['file']} locked by {alert['agent']} for {alert['age_seconds']}s")
    
    elif cmd == "cleanup":
        result = lm.cleanup_all()
        print(f"✓ Cleaned: {result['locks']} locks, {result['semaphores']} semaphore entries")
    
    elif cmd == "sem-acquire":
        if len(args) < 1:
            print("Usage: sem-acquire <name> [agent]")
            sys.exit(1)
        
        name = args[0]
        agent = args[1] if len(args) > 1 else "Unknown"
        
        success, msg = lm.acquire_semaphore(name, agent)
        print(f"{'✓' if success else '✗'} {msg}")
    
    elif cmd == "sem-release":
        if len(args) < 1:
            print("Usage: sem-release <name> [agent]")
            sys.exit(1)
        
        name = args[0]
        agent = args[1] if len(args) > 1 else "Unknown"
        
        success, msg = lm.release_semaphore(name, agent)
        print(f"{'✓' if success else '✗'} {msg}")
    
    elif cmd == "sem-list":
        sems = lm.list_semaphores()
        if not sems:
            print("No semaphores")
        else:
            for name in sems:
                status = lm.get_semaphore_status(name)
                if status:
                    print(f"  {name}: {len(status['holders'])}/{status['limit']} ({status['available']} available)")
                else:
                    print(f"  {name}: (expired)")
    
    elif cmd == "sem-status":
        if len(args) < 1:
            print("Usage: sem-status <name>")
            sys.exit(1)
        
        status = lm.get_semaphore_status(args[0])
        if not status:
            print(f"Semaphore '{args[0]}' not found")
        else:
            print(f"  Name: {args[0]}")
            print(f"  Limit: {status['limit']}")
            print(f"  Holders: {len(status['holders'])}/{status['limit']}")
            print(f"  Available: {status['available']}")
            for h in status["holders"]:
                print(f"    - {h['agent']} (expires: {h['expires_at'][:19]})")
    
    elif cmd == "force-release":
        if len(args) < 1:
            print("Usage: force-release <file>")
            sys.exit(1)
        
        success, msg = lm.force_release(args[0])
        print(f"{'✓' if success else '✗'} {msg}")
    
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
