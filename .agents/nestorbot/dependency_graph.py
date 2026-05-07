#!/usr/bin/env python3
"""
Dependency Graph Manager for .agents/nestorbot

Sistema de dependencias entre tareas con:
- Detección de ciclos (previene deadlocks)
- can_start() - Verifica si una tarea puede iniciar
- Auto-estado BLOCKED para tareas con dependencias incompletas
- Visualización de gráfica de dependencias

Uso:
    from dependency_graph import DependencyGraph
    
    dg = DependencyGraph()
    dg.load_from_tasks()
    can_start = dg.can_start(task_id=5)
    cycle = dg.detect_cycles()
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from collections import deque

TASKS_FILE = Path(__file__).parent / "team" / "tasks.json"


class DependencyGraph:
    _tasks: Dict[int, Dict] = {}
    _graph: Dict[int, Set[int]]
    _reverse_graph: Dict[int, Set[int]]
    
    def __init__(self):
        self._graph = {}
        self._reverse_graph = {}
        self._load_tasks()
        self._build_graph()
    
    def _load_tasks(self) -> None:
        """Carga tareas desde tasks.json"""
        if TASKS_FILE.exists():
            with open(TASKS_FILE, 'r') as f:
                data = json.load(f)
                self._tasks = {t["id"]: t for t in data.get("tasks", [])}
        else:
            self._tasks = {}
    
    def _build_graph(self) -> None:
        """Construye el grafo de dependencias desde las tareas"""
        self._graph = {tid: set() for tid in self._tasks}
        self._reverse_graph = {tid: set() for tid in self._tasks}
        
        for task_id, task in self._tasks.items():
            deps = task.get("dependencies", [])
            if not isinstance(deps, list):
                deps = []
            
            for dep_id in deps:
                if dep_id in self._tasks:
                    self._graph[dep_id].add(task_id)
                    self._reverse_graph[task_id].add(dep_id)
    
    def reload(self) -> None:
        """Recarga tareas y reconstruye el grafo"""
        self._load_tasks()
        self._build_graph()
    
    def get_task(self, task_id: int) -> Optional[Dict]:
        """Obtiene una tarea por ID"""
        return self._tasks.get(task_id)
    
    def get_all_tasks(self) -> Dict[int, Dict]:
        """Retorna todas las tareas"""
        return self._tasks.copy()
    
    def get_dependencies(self, task_id: int) -> List[int]:
        """Obtiene las dependencias directas de una tarea"""
        return list(self._reverse_graph.get(task_id, set()))
    
    def get_dependents(self, task_id: int) -> List[int]:
        """Obtiene las tareas que dependen de esta"""
        return list(self._graph.get(task_id, set()))
    
    def get_all_dependencies(self, task_id: int) -> Set[int]:
        """
        Obtiene todas las dependencias (transitivas) de una tarea.
        Incluye dependencias de dependencias.
        """
        all_deps = set()
        queue = deque(self.get_dependencies(task_id))
        
        while queue:
            dep = queue.popleft()
            if dep not in all_deps:
                all_deps.add(dep)
                queue.extend(self.get_dependencies(dep))
        
        return all_deps
    
    def get_all_dependents(self, task_id: int) -> Set[int]:
        """
        Obtiene todas las tareas dependientes (transitivas) de esta.
        """
        all_deps = set()
        queue = deque(self.get_dependents(task_id))
        
        while queue:
            dep = queue.popleft()
            if dep not in all_deps:
                all_deps.add(dep)
                queue.extend(self.get_dependents(dep))
        
        return all_deps
    
    def are_dependencies_met(self, task_id: int) -> bool:
        """Verifica si todas las dependencias están completadas"""
        if task_id not in self._reverse_graph:
            return True
        
        for dep_id in self._reverse_graph[task_id]:
            task = self._tasks.get(dep_id)
            if not task or task.get("status") != "COMPLETED":
                return False
        
        return True
    
    def can_start(self, task_id: int) -> Tuple[bool, List[Tuple[int, str]]]:
        """
        Verifica si una tarea puede iniciar.
        
        Returns:
            (can_start, list_of_blocking_dependencies)
            donde blocking es [(dep_id, reason), ...]
        """
        blocking = []
        
        task = self._tasks.get(task_id)
        if not task:
            return False, [(task_id, "Task not found")]
        
        if task.get("status") in ("COMPLETED", "DELETED"):
            return False, [(task_id, f"Already {task['status']}")]
        
        if task.get("status") == "IN_PROGRESS":
            return False, [(task_id, "Already in progress")]
        
        for dep_id in self.get_dependencies(task_id):
            dep_task = self._tasks.get(dep_id)
            if not dep_task:
                blocking.append((dep_id, "Dependency task not found"))
            elif dep_task.get("status") != "COMPLETED":
                blocking.append((dep_id, f"Status: {dep_task.get('status')}"))
        
        return len(blocking) == 0, blocking
    
    def detect_cycles(self) -> List[List[int]]:
        """
        Detecta ciclos en el grafo de dependencias.
        Usa DFS para encontrar ciclos.
        
        Returns:
            Lista de ciclos, donde cada ciclo es una lista de task IDs
        """
        cycles = []
        visited = set()
        rec_stack = set()
        path = []
        
        def dfs(node: int) -> bool:
            visited.add(node)
            rec_stack.add(node)
            path.append(node)
            
            for neighbor in self._graph.get(node, set()):
                if neighbor not in visited:
                    if dfs(neighbor):
                        return True
                elif neighbor in rec_stack:
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:] + [neighbor]
                    cycles.append(cycle)
                    return True
            
            path.pop()
            rec_stack.remove(node)
            return False
        
        for node in self._tasks:
            if node not in visited:
                dfs(node)
        
        unique_cycles = []
        seen = set()
        for cycle in cycles:
            normalized = tuple(sorted(cycle))
            if normalized not in seen:
                seen.add(normalized)
                unique_cycles.append(cycle)
        
        return unique_cycles
    
    def validate_dag(self) -> Tuple[bool, List[str]]:
        """
        Valida que el grafo sea un DAG válido.
        
        Returns:
            (is_valid, list_of_errors)
        """
        errors = []
        
        cycles = self.detect_cycles()
        if cycles:
            errors.append(f"Found {len(cycles)} cycle(s) in dependency graph:")
            for cycle in cycles:
                errors.append(f"  Cycle: {' -> '.join(map(str, cycle))}")
        
        for task_id, task in self._tasks.items():
            deps = task.get("dependencies", [])
            for dep_id in deps:
                if dep_id not in self._tasks:
                    errors.append(f"Task #{task_id} depends on non-existent task #{dep_id}")
        
        for task_id in self._tasks:
            deps = self.get_all_dependencies(task_id)
            if task_id in deps:
                errors.append(f"Task #{task_id} has circular dependency on itself")
        
        return len(errors) == 0, errors
    
    def get_ready_tasks(self) -> List[int]:
        """
        Obtiene todas las tareas que pueden iniciar (dependencias cumplidas).
        """
        ready = []
        for task_id, task in self._tasks.items():
            if task.get("status") == "PENDING":
                can, _ = self.can_start(task_id)
                if can:
                    ready.append(task_id)
        return sorted(ready)
    
    def get_blocked_tasks(self) -> List[int]:
        """
        Obtiene todas las tareas bloqueadas.
        """
        blocked = []
        for task_id, task in self._tasks.items():
            if task.get("status") == "PENDING":
                can, blockers = self.can_start(task_id)
                if not can:
                    blocked.append(task_id)
        return sorted(blocked)
    
    def auto_block(self) -> List[int]:
        """
        Cambia automáticamente el estado de tareas PENDING a BLOCKED
        si sus dependencias no están completadas.
        
        Returns:
            Lista de task IDs que fueron bloqueados
        """
        blocked = []
        self.reload()
        
        for task_id, task in self._tasks.items():
            if task.get("status") == "PENDING":
                can, blockers = self.can_start(task_id)
                if not can:
                    task["status"] = "BLOCKED"
                    task["blocking_reasons"] = [
                        {"dep_id": dep_id, "reason": reason}
                        for dep_id, reason in blockers
                    ]
                    blocked.append(task_id)
        
        if blocked:
            self._save_tasks()
        
        return blocked
    
    def unblock(self, task_id: int) -> bool:
        """
        Desbloquea una tarea (cambia BLOCKED -> PENDING).
        """
        task = self._tasks.get(task_id)
        if task and task.get("status") == "BLOCKED":
            task["status"] = "PENDING"
            if "blocking_reasons" in task:
                del task["blocking_reasons"]
            self._save_tasks()
            return True
        return False
    
    def _save_tasks(self) -> None:
        """Guarda tareas a archivo"""
        data = {"tasks": list(self._tasks.values())}
        
        if TASKS_FILE.exists():
            with open(TASKS_FILE, 'r') as f:
                existing = json.load(f)
                if "members" in existing:
                    data["members"] = existing["members"]
        
        with open(TASKS_FILE, 'w') as f:
            json.dump(data, f, indent=2)
    
    def render_text(self, task_id: Optional[int] = None) -> str:
        """
        Renderiza la gráfica de dependencias como texto.
        
        Args:
            task_id: Si se especifica, solo muestra esa tarea y sus relacionadas
        """
        lines = []
        
        if task_id:
            task = self._tasks.get(task_id)
            if not task:
                return f"Task #{task_id} not found"
            
            lines.append(f"\nTask #{task_id}: \"{task.get('title', 'N/A')}\"")
            lines.append(f"Status: {task.get('status')}")
            lines.append(f"Assigned: {task.get('assigned_to', 'N/A')}")
            
            deps = self.get_dependencies(task_id)
            if deps:
                lines.append("\nDependencies:")
                for dep_id in deps:
                    dep = self._tasks.get(dep_id)
                    status_icon = "✅" if dep and dep.get("status") == "COMPLETED" else "❌"
                    lines.append(f"  {status_icon} #{dep_id}: {dep.get('title', 'N/A') if dep else 'N/A'} ({dep.get('status', 'N/A') if dep else 'N/A'})")
            else:
                lines.append("\nNo dependencies")
            
            dependents = self.get_dependents(task_id)
            if dependents:
                lines.append("\nDependents:")
                for dep_id in dependents:
                    dep = self._tasks.get(dep_id)
                    lines.append(f"  → #{dep_id}: {dep.get('title', 'N/A') if dep else 'N/A'}")
            
            can, blockers = self.can_start(task_id)
            lines.append(f"\nCan start: {'✅ YES' if can else '❌ NO'}")
            if blockers:
                lines.append("Blocking:")
                for dep_id, reason in blockers:
                    lines.append(f"  - #{dep_id}: {reason}")
        
        else:
            lines.append("\n=== Full Dependency Graph ===\n")
            
            levels = self._compute_levels()
            for level, task_ids in sorted(levels.items()):
                lines.append(f"Level {level}:")
                for tid in sorted(task_ids):
                    task = self._tasks[tid]
                    deps = self.get_dependencies(tid)
                    dep_str = f" (deps: {', '.join(map(str, deps))})" if deps else ""
                    lines.append(f"  #{tid}: {task.get('title', 'N/A')[:50]}{dep_str}")
                lines.append("")
            
            cycles = self.detect_cycles()
            if cycles:
                lines.append("\n⚠️  Cycles detected:")
                for cycle in cycles:
                    lines.append(f"  {' -> '.join(map(str, cycle))}")
        
        return "\n".join(lines)
    
    def _compute_levels(self) -> Dict[int, List[int]]:
        """Computa los niveles de cada tarea (topological sort)"""
        levels = {}
        in_degree = {tid: len(self.get_dependencies(tid)) for tid in self._tasks}
        queue = deque([tid for tid, deg in in_degree.items() if deg == 0])
        
        while queue:
            level = len(levels)
            next_queue = deque()
            
            for _ in range(len(queue)):
                task_id = queue.popleft()
                
                if task_id not in levels:
                    levels[task_id] = level
                
                for dependent in self.get_dependents(task_id):
                    in_degree[dependent] -= 1
                    if in_degree[dependent] == 0:
                        next_queue.append(dependent)
            
            queue = next_queue
        
        return levels
    
    def render_dot(self, output_file: Optional[Path] = None) -> str:
        """
        Renderiza la gráfica en formato DOT (para Graphviz).
        """
        lines = [
            "digraph dependencies {",
            "  rankdir=TB;",
            "  node [shape=box];",
            ""
        ]
        
        for task_id, task in self._tasks.items():
            status = task.get("status", "UNKNOWN")
            color = {
                "COMPLETED": "green",
                "IN_PROGRESS": "blue",
                "BLOCKED": "red",
                "PENDING": "gray"
            }.get(status, "gray")
            
            label = f"#{task_id}\\n{task.get('title', 'N/A')[:30]}"
            lines.append(f'  {task_id} [label="{label}" color={color}];')
        
        lines.append("")
        
        for task_id, deps in self._reverse_graph.items():
            for dep_id in deps:
                lines.append(f"  {dep_id} -> {task_id};")
        
        lines.append("}")
        
        dot = "\n".join(lines)
        
        if output_file:
            output_file.write_text(dot)
        
        return dot


_dependency_graph = None

def get_dependency_graph() -> DependencyGraph:
    """Obtiene la instancia singleton del DependencyGraph"""
    global _dependency_graph
    if _dependency_graph is None:
        _dependency_graph = DependencyGraph()
    return _dependency_graph


if __name__ == "__main__":
    import sys
    
    dg = get_dependency_graph()
    
    if len(sys.argv) < 2:
        print("Usage: dependency_graph.py <command> [args]")
        print("")
        print("Commands:")
        print("  canstart <task_id>        Check if task can start")
        print("  deps <task_id>            Show dependencies")
        print("  dependents <task_id>      Show dependent tasks")
        print("  all-deps <task_id>        Show all transitive deps")
        print("  graph [task_id]           Show dependency graph")
        print("  validate                  Validate DAG integrity")
        print("  cycles                    Detect cycles")
        print("  ready                     List tasks ready to start")
        print("  blocked                   List blocked tasks")
        print("  auto-block                Auto-block pending tasks")
        print("  unblock <task_id>         Unblock a task")
        print("  dot [output.dot]          Generate DOT file")
        sys.exit(0)
    
    cmd = sys.argv[1]
    args = sys.argv[2:]
    
    if cmd == "canstart":
        if len(args) < 1:
            print("Usage: canstart <task_id>")
            sys.exit(1)
        
        task_id = int(args[0])
        can, blockers = dg.can_start(task_id)
        
        task = dg.get_task(task_id)
        if task:
            print(f"Task #{task_id}: \"{task.get('title', 'N/A')}\"")
            print(f"Status: {task.get('status')}")
            print(f"Can start: {'✅ YES' if can else '❌ NO'}")
            
            if blockers:
                print("\nBlocking dependencies:")
                for dep_id, reason in blockers:
                    print(f"  - #{dep_id}: {reason}")
        else:
            print(f"Task #{task_id} not found")
    
    elif cmd == "deps":
        if len(args) < 1:
            print("Usage: deps <task_id>")
            sys.exit(1)
        
        task_id = int(args[0])
        deps = dg.get_dependencies(task_id)
        
        if deps:
            print(f"Dependencies of #{task_id}:")
            for dep_id in deps:
                dep = dg.get_task(dep_id)
                status = dep.get("status") if dep else "N/A"
                icon = "✅" if status == "COMPLETED" else "❌"
                print(f"  {icon} #{dep_id}: {dep.get('title', 'N/A') if dep else 'N/A'} ({status})")
        else:
            print(f"No dependencies for #{task_id}")
    
    elif cmd == "dependents":
        if len(args) < 1:
            print("Usage: dependents <task_id>")
            sys.exit(1)
        
        task_id = int(args[0])
        deps = dg.get_dependents(task_id)
        
        if deps:
            print(f"Tasks depending on #{task_id}:")
            for dep_id in deps:
                dep = dg.get_task(dep_id)
                print(f"  → #{dep_id}: {dep.get('title', 'N/A') if dep else 'N/A'}")
        else:
            print(f"No tasks depend on #{task_id}")
    
    elif cmd == "all-deps":
        if len(args) < 1:
            print("Usage: all-deps <task_id>")
            sys.exit(1)
        
        task_id = int(args[0])
        all_deps = dg.get_all_dependencies(task_id)
        
        print(f"All dependencies of #{task_id} (transitive):")
        if all_deps:
            for dep_id in sorted(all_deps):
                dep = dg.get_task(dep_id)
                print(f"  #{dep_id}: {dep.get('title', 'N/A') if dep else 'N/A'}")
        else:
            print("  None")
    
    elif cmd == "graph":
        task_id = int(args[0]) if args else None
        print(dg.render_text(task_id))
    
    elif cmd == "validate":
        valid, errors = dg.validate_dag()
        
        if valid:
            print("✅ DAG is valid")
        else:
            print("❌ DAG has errors:")
            for error in errors:
                print(f"  - {error}")
    
    elif cmd == "cycles":
        cycles = dg.detect_cycles()
        
        if cycles:
            print(f"⚠️  Found {len(cycles)} cycle(s):")
            for i, cycle in enumerate(cycles, 1):
                print(f"  {i}. {' -> '.join(map(str, cycle))}")
        else:
            print("✅ No cycles detected")
    
    elif cmd == "ready":
        ready = dg.get_ready_tasks()
        
        if ready:
            print("Tasks ready to start:")
            for task_id in ready:
                task = dg.get_task(task_id)
                print(f"  #{task_id}: {task.get('title', 'N/A') if task else 'N/A'}")
        else:
            print("No tasks ready to start")
    
    elif cmd == "blocked":
        blocked = dg.get_blocked_tasks()
        
        if blocked:
            print(f"Blocked tasks ({len(blocked)}):")
            for task_id in blocked:
                task = dg.get_task(task_id)
                can, blockers = dg.can_start(task_id)
                reasons = ", ".join([r for _, r in blockers]) if blockers else ""
                title = task.get('title', 'N/A')[:40] if task else 'N/A'
                print(f"  #{task_id}: {title} - {reasons}")
        else:
            print("No blocked tasks")
    
    elif cmd == "auto-block":
        blocked = dg.auto_block()
        
        if blocked:
            print(f"✅ {len(blocked)} task(s) blocked:")
            for task_id in blocked:
                task = dg.get_task(task_id)
                print(f"  - #{task_id}: {task.get('title', 'N/A')[:50] if task else 'N/A'}")
        else:
            print("No tasks needed blocking")
    
    elif cmd == "unblock":
        if len(args) < 1:
            print("Usage: unblock <task_id>")
            sys.exit(1)
        
        task_id = int(args[0])
        if dg.unblock(task_id):
            print(f"✅ Task #{task_id} unblocked")
        else:
            print(f"❌ Task #{task_id} not blocked or not found")
    
    elif cmd == "dot":
        output_file = Path(args[0]) if args else None
        dot = dg.render_dot(output_file)
        
        if output_file:
            print(f"✅ DOT file written to {output_file}")
        else:
            print(dot)
    
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
