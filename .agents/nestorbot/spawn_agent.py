#!/usr/bin/env python3
"""
Agent Spawn for .agents/nestorbot

Spawn de agentes reales como subprocesos separados.

Características:
- Wrapper minimal
- Máximo 2 agentes simultáneos
- CLAUDE_CODE_SIMPLE=1 para workers simplificados
- Pool de agentes con tracking

Uso:
    from spawn_agent import AgentPool, spawn_agent
    
    pool = AgentPool()
    agent_id = pool.spawn("Backend", "Implementar login API")
    pool.list_agents()
    pool.kill(agent_id)
"""

import json
import os
import subprocess
import uuid
import signal
import time
import threading
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

AGENTS_DIR = Path(__file__).parent / "team" / "agents"
AGENTS_FILE = AGENTS_DIR / "agents.json"
MAX_AGENTS = 2
SIMPLE_MODE_TOOLS = ["Bash", "Read", "Glob", "Grep"]


class AgentStatus(Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    IDLE = "IDLE"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    KILLED = "KILLED"


@dataclass
class AgentProcess:
    agent_id: str
    role: str
    prompt: str
    status: str
    pid: Optional[int]
    started_at: Optional[str]
    completed_at: Optional[str]
    exit_code: Optional[int]
    assigned_task: Optional[int]
    tools: List[str]
    simple_mode: bool


class AgentPool:
    _agents: Dict[str, AgentProcess] = {}
    _processes: Dict[str, subprocess.Popen] = {}
    _lock: threading.Lock
    
    def __init__(self):
        self._lock = threading.Lock()
        AGENTS_DIR.mkdir(parents=True, exist_ok=True)
        self._load_agents()
        self._cleanup_dead()
    
    def _load_agents(self) -> None:
        """Carga agentes desde archivo"""
        if AGENTS_FILE.exists():
            with open(AGENTS_FILE, 'r') as f:
                data = json.load(f)
                for agent_data in data.get("agents", []):
                    agent = AgentProcess(**agent_data)
                    self._agents[agent.agent_id] = agent
        self._cleanup_dead()
    
    def _save_agents(self) -> None:
        """Guarda agentes a archivo"""
        with open(AGENTS_FILE, 'w') as f:
            json.dump({
                "agents": [asdict(a) for a in self._agents.values()]
            }, f, indent=2)
    
    def _cleanup_dead(self) -> None:
        """Limpia agentes que ya no están corriendo"""
        with self._lock:
            for agent_id, agent in list(self._agents.items()):
                if agent.status in (AgentStatus.COMPLETED.value, 
                                   AgentStatus.FAILED.value,
                                   AgentStatus.KILLED.value):
                    if agent_id in self._processes:
                        del self._processes[agent_id]
    
    def _count_active(self) -> int:
        """Cuenta agentes activos (RUNNING o IDLE)"""
        return sum(
            1 for a in self._agents.values()
            if a.status in (AgentStatus.RUNNING.value, AgentStatus.IDLE.value)
        )
    
    def can_spawn(self) -> Tuple[bool, str]:
        """Verifica si se puede spawear un nuevo agente"""
        active = self._count_active()
        if active >= MAX_AGENTS:
            return False, f"Agent pool full ({active}/{MAX_AGENTS})"
        return True, f"Available slots ({MAX_AGENTS - active}/{MAX_AGENTS})"
    
    def spawn(
        self,
        role: str,
        prompt: str,
        tools: Optional[List[str]] = None,
        simple_mode: bool = True,
        task_id: Optional[int] = None
    ) -> Tuple[bool, str, Optional[str]]:
        """
        Spawnea un nuevo agente.
        
        Args:
            role: Rol del agente (Backend, Frontend, etc.)
            prompt: Prompt/tarea para el agente
            tools: Lista de herramientas permitidas (default: Bash, Read, Glob, Grep)
            simple_mode: Usar CLAUDE_CODE_SIMPLE=1
            task_id: ID de tarea asociada
            
        Returns:
            (success, message, agent_id)
        """
        can_spawn, msg = self.can_spawn()
        if not can_spawn:
            return False, msg, None
        
        agent_id = f"agent_{uuid.uuid4().hex[:8]}"
        
        if tools is None:
            tools = SIMPLE_MODE_TOOLS
        
        agent = AgentProcess(
            agent_id=agent_id,
            role=role,
            prompt=prompt,
            status=AgentStatus.PENDING.value,
            pid=None,
            started_at=None,
            completed_at=None,
            exit_code=None,
            assigned_task=task_id,
            tools=tools,
            simple_mode=simple_mode
        )
        
        with self._lock:
            self._agents[agent_id] = agent
        
        success, msg = self._start_agent(agent)
        
        if success:
            agent.status = AgentStatus.RUNNING.value
            agent.started_at = datetime.now().isoformat()
            self._save_agents()
            return True, f"Agent {agent_id} spawned ({role})", agent_id
        else:
            agent.status = AgentStatus.FAILED.value
            agent.completed_at = datetime.now().isoformat()
            self._save_agents()
            return False, msg, None
    
    def _start_agent(self, agent: AgentProcess) -> Tuple[bool, str]:
        """Inicia el proceso del agente"""
        role_file = Path(__file__).parent / "team" / "roles" / f"{agent.role}.md"
        
        if role_file.exists():
            role_context = role_file.read_text()
        else:
            role_context = f"Rol: {agent.role}"
        
        full_prompt = f"""# Rol: {agent.role}

{role_context}

---

## Tarea Asignada

{agent.prompt}

---

## Reglas
- Actualiza el estado de la tarea en tasks.json
- Usa locks antes de editar archivos
- Escribe progreso en scratchpad.md
"""
        
        work_dir = Path.cwd()
        
        env = os.environ.copy()
        if agent.simple_mode:
            env["CLAUDE_CODE_SIMPLE"] = "1"
        
        tools_arg = ",".join(agent.tools)
        
        try:
            proc = subprocess.Popen(
                [
                    "claude", 
                    "-p", full_prompt,
                    "--output-format", "stream-json",
                    "--max-turns", "50"
                ],
                cwd=str(work_dir),
                env=env,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=False
            )
            
            self._processes[agent.agent_id] = proc
            agent.pid = proc.pid
            
            return True, f"Started with PID {proc.pid}"
        
        except FileNotFoundError:
            return False, "claude CLI not found"
        except Exception as e:
            return False, str(e)
    
    def list_agents(self) -> List[AgentProcess]:
        """Lista todos los agentes"""
        self._cleanup_dead()
        return list(self._agents.values())
    
    def get_agent(self, agent_id: str) -> Optional[AgentProcess]:
        """Obtiene un agente por ID"""
        self._cleanup_dead()
        return self._agents.get(agent_id)
    
    def get_status(self, agent_id: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Obtiene el status de un agente y su proceso.
        
        Returns:
            (status_string, process_info)
        """
        agent = self._agents.get(agent_id)
        if not agent:
            return None, None
        
        proc = self._processes.get(agent_id)
        
        if proc:
            if proc.poll() is not None:
                agent.status = AgentStatus.COMPLETED.value
                agent.exit_code = proc.returncode
                agent.completed_at = datetime.now().isoformat()
                self._save_agents()
                return agent.status, f"Exited with code {proc.returncode}"
            else:
                return AgentStatus.RUNNING.value, f"PID {proc.pid}"
        
        return agent.status, "Process not found"
    
    def kill(self, agent_id: str, force: bool = False) -> Tuple[bool, str]:
        """
        Mata un agente.
        
        Args:
            agent_id: ID del agente
            force: Usar SIGKILL en lugar de SIGTERM
            
        Returns:
            (success, message)
        """
        agent = self._agents.get(agent_id)
        if not agent:
            return False, "Agent not found"
        
        proc = self._processes.get(agent_id)
        
        if proc:
            try:
                sig = signal.SIGKILL if force else signal.SIGTERM
                os.kill(proc.pid, sig)
                agent.status = AgentStatus.KILLED.value
                agent.completed_at = datetime.now().isoformat()
                
                if proc.poll() is None:
                    proc.wait(timeout=5)
                
                self._save_agents()
                return True, f"Agent killed ({'force' if force else 'graceful'})"
            
            except ProcessLookupError:
                agent.status = AgentStatus.KILLED.value
                self._save_agents()
                return True, "Process already dead"
            
            except Exception as e:
                return False, f"Failed to kill: {e}"
        
        agent.status = AgentStatus.KILLED.value
        self._save_agents()
        return True, "Agent marked as killed"
    
    def wait(self, agent_id: str, timeout: Optional[float] = None) -> Tuple[bool, int]:
        """
        Espera a que un agente termine.
        
        Returns:
            (completed, exit_code)
        """
        proc = self._processes.get(agent_id)
        if not proc:
            agent = self._agents.get(agent_id)
            if agent:
                return True, agent.exit_code or 0
            return False, -1
        
        try:
            exit_code = proc.wait(timeout=timeout)
            agent = self._agents.get(agent_id)
            if agent:
                agent.status = AgentStatus.COMPLETED.value
                agent.exit_code = exit_code
                agent.completed_at = datetime.now().isoformat()
                self._save_agents()
            return True, exit_code
        except subprocess.TimeoutExpired:
            return False, -1
    
    def kill_all(self) -> List[Tuple[str, str]]:
        """Mata todos los agentes activos"""
        results = []
        for agent_id in list(self._agents.keys()):
            success, msg = self.kill(agent_id)
            results.append((agent_id, msg))
        return results
    
    def get_pool_status(self) -> Dict:
        """Obtiene status del pool completo"""
        self._cleanup_dead()
        
        agents = self.list_agents()
        by_status = {}
        for agent in agents:
            status = agent.status
            if status not in by_status:
                by_status[status] = []
            by_status[status].append({
                "agent_id": agent.agent_id,
                "role": agent.role,
                "pid": agent.pid,
                "task_id": agent.assigned_task
            })
        
        return {
            "max_agents": MAX_AGENTS,
            "active": self._count_active(),
            "total": len(agents),
            "by_status": by_status
        }


_agent_pool = None

def get_agent_pool() -> AgentPool:
    """Obtiene la instancia singleton del AgentPool"""
    global _agent_pool
    if _agent_pool is None:
        _agent_pool = AgentPool()
    return _agent_pool


def spawn_agent(
    role: str,
    prompt: str,
    tools: Optional[List[str]] = None,
    simple_mode: bool = True
) -> Tuple[bool, str, Optional[str]]:
    """
    Wrapper rápido para spawear un agente.
    """
    pool = get_agent_pool()
    return pool.spawn(role, prompt, tools, simple_mode)


if __name__ == "__main__":
    import sys
    
    pool = get_agent_pool()
    
    if len(sys.argv) < 2:
        print("Usage: spawn_agent.py <command> [args]")
        print("")
        print("Commands:")
        print("  spawn <role> <prompt>     Spawn new agent")
        print("  list                      List all agents")
        print("  status <agent_id>         Show agent status")
        print("  kill <agent_id>           Kill agent (graceful)")
        print("  kill -f <agent_id>       Force kill agent")
        print("  kill-all                  Kill all agents")
        print("  pool                      Show pool status")
        print("  wait <agent_id> [timeout] Wait for agent to finish")
        sys.exit(0)
    
    cmd = sys.argv[1]
    args = sys.argv[2:]
    
    if cmd == "spawn":
        if len(args) < 2:
            print("Usage: spawn <role> <prompt>")
            sys.exit(1)
        
        role = args[0]
        prompt = ' '.join(args[1:])
        
        tools = None
        simple_mode = True
        task_id = None
        
        i = 2
        while i < len(args):
            if args[i] == "--tools" and i + 1 < len(args):
                tools = args[i + 1].split(",")
                i += 2
            elif args[i] == "--full":
                simple_mode = False
                i += 1
            elif args[i] == "--task" and i + 1 < len(args):
                task_id = int(args[i + 1])
                i += 2
            else:
                i += 1
        
        success, msg, agent_id = pool.spawn(role, prompt, tools, simple_mode, task_id)
        print(f"{'✓' if success else '✗'} {msg}")
    
    elif cmd == "list":
        agents = pool.list_agents()
        
        if not agents:
            print("No agents")
        else:
            print(f"\n{'ID':<12} {'Role':<12} {'Status':<12} {'PID':<8} {'Task'}")
            print("-" * 70)
            
            for agent in sorted(agents, key=lambda a: a.started_at or ""):
                status = agent.status
                pid = str(agent.pid) if agent.pid else "-"
                task = f"#{agent.assigned_task}" if agent.assigned_task else "-"
                print(f"{agent.agent_id:<12} {agent.role:<12} {status:<12} {pid:<8} {task}")
    
    elif cmd == "status":
        if len(args) < 1:
            print("Usage: status <agent_id>")
            sys.exit(1)
        
        agent = pool.get_agent(args[0])
        if not agent:
            print(f"Agent {args[0]} not found")
        else:
            status, proc_info = pool.get_status(args[0])
            
            print(f"Agent ID: {agent.agent_id}")
            print(f"Role: {agent.role}")
            print(f"Status: {status}")
            print(f"Process: {proc_info}")
            print(f"Simple Mode: {agent.simple_mode}")
            print(f"Tools: {', '.join(agent.tools)}")
            
            if agent.started_at:
                print(f"Started: {agent.started_at}")
            if agent.completed_at:
                print(f"Completed: {agent.completed_at}")
            if agent.exit_code is not None:
                print(f"Exit Code: {agent.exit_code}")
            if agent.assigned_task:
                print(f"Task: #{agent.assigned_task}")
    
    elif cmd == "kill":
        force = False
        agent_id = None
        
        if args and args[0] == "-f":
            force = True
            agent_id = args[1] if len(args) > 1 else None
        else:
            agent_id = args[0] if args else None
        
        if not agent_id:
            print("Usage: kill [-f] <agent_id>")
            sys.exit(1)
        
        success, msg = pool.kill(agent_id, force)
        print(f"{'✓' if success else '✗'} {msg}")
    
    elif cmd == "kill-all":
        results = pool.kill_all()
        print(f"Killed {len(results)} agent(s)")
        for agent_id, msg in results:
            print(f"  - {agent_id}: {msg}")
    
    elif cmd == "pool":
        status = pool.get_pool_status()
        
        print(f"\nAgent Pool Status")
        print(f"================")
        print(f"Max agents: {status['max_agents']}")
        print(f"Active: {status['active']}")
        print(f"Total: {status['total']}")
        print(f"\nBy status:")
        for s, agents in status['by_status'].items():
            print(f"  {s}: {len(agents)}")
    
    elif cmd == "wait":
        if len(args) < 1:
            print("Usage: wait <agent_id> [timeout]")
            sys.exit(1)
        
        agent_id = args[0]
        timeout = float(args[1]) if len(args) > 1 else None
        
        completed, exit_code = pool.wait(agent_id, timeout)
        
        if completed:
            print(f"Agent finished with exit code {exit_code}")
        else:
            print("Agent still running (timeout)")
    
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
