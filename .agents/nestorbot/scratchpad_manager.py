#!/usr/bin/env python3
"""
Scratchpad Manager for .agents/nestorbot

Gestiona la memoria compartida entre agentes con soporte para:
- Secciones por agente
- Lock de secciones
- Unlock global (SCRATCHPAD_READY)
- Backup automático

Uso:
    from scratchpad_manager import ScratchpadManager
    
    sm = ScratchpadManager()
    sm.write("[Backend]", "API implementada")
    sm.lock_section("[Frontend]")
    content = sm.read()
"""

import json
import re
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List, Tuple

SCRATCHPAD_FILE = Path(__file__).parent / "team" / "scratchpad.md"
SCRATCHPAD_LOCKS = Path(__file__).parent / "team" / "scratchpad_locks.json"
BACKUP_DIR = Path(__file__).parent / "team" / "scratchpad_backups"


class ScratchpadManager:
    _unlocked: bool = False
    _locks: Dict[str, Dict] = {}
    
    def __init__(self):
        self._load_locks()
    
    def _load_locks(self) -> None:
        """Carga locks de secciones desde archivo"""
        if SCRATCHPAD_LOCKS.exists():
            with open(SCRATCHPAD_LOCKS, 'r') as f:
                self._locks = json.load(f)
        else:
            self._locks = {}
    
    def _save_locks(self) -> None:
        """Guarda locks a archivo"""
        SCRATCHPAD_LOCKS.parent.mkdir(parents=True, exist_ok=True)
        with open(SCRATCHPAD_LOCKS, 'w') as f:
            json.dump(self._locks, f, indent=2)
    
    def _ensure_file(self) -> None:
        """Crea archivo scratchpad si no existe"""
        if not SCRATCHPAD_FILE.exists():
            SCRATCHPAD_FILE.parent.mkdir(parents=True, exist_ok=True)
            SCRATCHPAD_FILE.write_text("# Team Scratchpad\n\n---\n\n## [General]\n\n* scratchpad vacío - usar `unlock` para habilitar escritura\n")
    
    def is_unlocked(self) -> bool:
        """Verifica si el scratchpad está desbloqueado"""
        return self._unlocked
    
    def unlock(self) -> bool:
        """
        Desbloquea el scratchpad para escritura global.
        Una vez unlocked, permanece así hasta que se lockee explícitamente.
        """
        self._unlocked = True
        return True
    
    def lock(self) -> bool:
        """Bloquea el scratchpad para escritura"""
        self._unlocked = False
        return True
    
    def check_unlock_signal(self, text: str) -> bool:
        """
        Busca la señal SCRATCHPAD_READY en el texto.
        Si la encuentra, desbloquea el scratchpad.
        """
        if "SCRATCHPAD_READY" in text.upper():
            self._unlocked = True
            return True
        return False
    
    def read(self) -> str:
        """Lee el contenido completo del scratchpad"""
        self._ensure_file()
        return SCRATCHPAD_FILE.read_text()
    
    def write(self, section: str, content: str, agent: Optional[str] = None) -> bool:
        """
        Escribe contenido en una sección específica.
        
        Args:
            section: Nombre de sección (ej: "[Backend]")
            content: Contenido a escribir
            agent: Nombre del agente (para tracking)
            
        Returns:
            True si se escribió exitosamente, False si está bloqueado
        """
        if not self._unlocked:
            return False
        
        self._ensure_file()
        
        current = self.read()
        section_pattern = re.compile(rf'({re.escape(section)}.*?)(?=\n---\n|\n## \[|\Z)', re.DOTALL | re.IGNORECASE)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        header = f"\n### {agent or 'Agente'}: {timestamp}\n"
        new_entry = f"{content}{header}"
        
        match = section_pattern.search(current)
        if match:
            section_content = match.group(1)
            lines = section_content.rstrip().split('\n')
            
            if lines[-1].startswith('### '):
                lines.append(new_entry)
            else:
                last_header_idx = max(i for i, l in enumerate(lines) if l.startswith('### '))
                lines.insert(last_header_idx + 1, new_entry)
            
            new_section = '\n'.join(lines)
            current = current[:match.start()] + new_section + current[match.end():]
        else:
            new_section_block = f"\n## {section}\n{new_entry}\n"
            current = current.rstrip() + new_section_block
        
        SCRATCHPAD_FILE.write_text(current)
        return True
    
    def append(self, section: str, text: str) -> bool:
        """Agrega texto al final de una sección"""
        if not self._unlocked:
            return False
        
        self._ensure_file()
        current = self.read()
        
        section_pattern = re.compile(rf'({re.escape(section)}.*?)(?=\n---\n|\n## \[|\Z)', re.DOTALL | re.IGNORECASE)
        match = section_pattern.search(current)
        
        if match:
            section_content = match.group(1).rstrip()
            if not section_content.endswith('\n'):
                section_content += '\n'
            section_content += f"{text}\n"
            current = current[:match.start()] + section_content + current[match.end():]
            SCRATCHPAD_FILE.write_text(current)
            return True
        
        return False
    
    def read_section(self, section: str) -> Optional[str]:
        """Lee solo una sección específica"""
        content = self.read()
        section_pattern = re.compile(rf'({re.escape(section)}.*?)(?=\n---\n|\n## \[|\Z)', re.DOTALL | re.IGNORECASE)
        match = section_pattern.search(content)
        return match.group(1) if match else None
    
    def list_sections(self) -> List[str]:
        """Lista todas las secciones disponibles"""
        content = self.read()
        sections = re.findall(r'## \[([^\]]+)\]', content)
        return sections
    
    def lock_section(self, section: str, agent: str, ttl: int = 600) -> bool:
        """
        Bloquea una sección para un agente específico.
        
        Args:
            section: Nombre de sección (ej: "[Backend]")
            agent: Nombre del agente que bloquea
            ttl: Tiempo de vida del lock en segundos (default: 600 = 10min)
        """
        expires_at = datetime.now().timestamp() + ttl
        self._locks[section] = {
            "agent": agent,
            "locked_at": datetime.now().isoformat(),
            "expires_at": expires_at,
            "ttl": ttl
        }
        self._save_locks()
        return True
    
    def unlock_section(self, section: str) -> bool:
        """Desbloquea una sección"""
        if section in self._locks:
            del self._locks[section]
            self._save_locks()
        return True
    
    def is_section_locked(self, section: str) -> Tuple[bool, Optional[str]]:
        """
        Verifica si una sección está bloqueada.
        
        Returns:
            (is_locked, locked_by_agent)
        """
        if section not in self._locks:
            return False, None
        
        lock = self._locks[section]
        if lock["expires_at"] < datetime.now().timestamp():
            del self._locks[section]
            self._save_locks()
            return False, None
        
        return True, lock["agent"]
    
    def get_locks(self) -> Dict[str, Dict]:
        """Retorna todos los locks activos"""
        active = {}
        for section, lock in list(self._locks.items()):
            if lock["expires_at"] > datetime.now().timestamp():
                active[section] = lock
            else:
                del self._locks[section]
        
        if active != self._locks:
            self._save_locks()
        
        return active
    
    def cleanup_expired(self) -> int:
        """Limpia locks expirados y retorna count de removidos"""
        before = len(self._locks)
        self._locks = {
            s: l for s, l in self._locks.items()
            if l["expires_at"] > datetime.now().timestamp()
        }
        removed = before - len(self._locks)
        if removed > 0:
            self._save_locks()
        return removed
    
    def backup(self) -> Path:
        """Crea un backup del scratchpad"""
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = BACKUP_DIR / f"scratchpad_{timestamp}.md"
        
        self._ensure_file()
        backup_file.write_text(self.read())
        
        backups = sorted(BACKUP_DIR.glob("scratchpad_*.md"), key=lambda p: p.stat().st_mtime)
        if len(backups) > 10:
            for old in backups[:-10]:
                old.unlink()
        
        return backup_file
    
    def restore(self, backup_file: Path) -> bool:
        """Restaura desde un backup"""
        if not backup_file.exists():
            return False
        
        self._ensure_file()
        SCRATCHPAD_FILE.write_text(backup_file.read_text())
        return True
    
    def list_backups(self) -> List[Dict]:
        """Lista backups disponibles"""
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        backups = []
        
        for bp in sorted(BACKUP_DIR.glob("scratchpad_*.md"), key=lambda p: p.stat().st_mtime, reverse=True):
            stat = bp.stat()
            backups.append({
                "file": bp.name,
                "path": str(bp),
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
            })
        
        return backups


_scratchpad_manager = None

def get_scratchpad_manager() -> ScratchpadManager:
    """Obtiene la instancia singleton del ScratchpadManager"""
    global _scratchpad_manager
    if _scratchpad_manager is None:
        _scratchpad_manager = ScratchpadManager()
    return _scratchpad_manager


if __name__ == "__main__":
    import sys
    
    sm = get_scratchpad_manager()
    
    if len(sys.argv) < 2:
        print("Usage: scratchpad_manager.py <command> [args]")
        print("")
        print("Commands:")
        print("  read                  Read full scratchpad")
        print("  sections              List all sections")
        print("  section <name>        Read specific section")
        print("  write <section> <text> Write to section")
        print("  append <section> <text> Append to section")
        print("  unlock                Unlock scratchpad")
        print("  lock                  Lock scratchpad")
        print("  lock-section <sec> <agent>  Lock a section")
        print("  unlock-section <sec>  Unlock a section")
        print("  locks                 Show active locks")
        print("  check <text>          Check for SCRATCHPAD_READY signal")
        print("  backup                Create backup")
        print("  backups               List backups")
        print("  restore <file>        Restore from backup")
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "read":
        print(sm.read())
    
    elif cmd == "sections":
        for sec in sm.list_sections():
            locked, by = sm.is_section_locked(f"[{sec}]")
            status = f" 🔒 by {by}" if locked else ""
            print(f"  - [{sec}]{status}")
    
    elif cmd == "section":
        if len(sys.argv) < 3:
            print("Usage: section <name>")
            sys.exit(1)
        section = sm.read_section(f"[{sys.argv[2]}]")
        print(section if section else f"Section [{sys.argv[2]}] not found")
    
    elif cmd == "write":
        if len(sys.argv) < 4:
            print("Usage: write <section> <text>")
            sys.exit(1)
        section = sys.argv[2]
        text = ' '.join(sys.argv[3:])
        if sm.write(f"[{section}]", text):
            print(f"✓ Written to [{section}]")
        else:
            print(f"✗ Scratchpad is locked. Run 'unlock' first.")
    
    elif cmd == "append":
        if len(sys.argv) < 4:
            print("Usage: append <section> <text>")
            sys.exit(1)
        section = sys.argv[2]
        text = ' '.join(sys.argv[3:])
        if sm.append(f"[{section}]", text):
            print(f"✓ Appended to [{section}]")
        else:
            print(f"✗ Scratchpad is locked.")
    
    elif cmd == "unlock":
        sm.unlock()
        print("✓ Scratchpad unlocked")
    
    elif cmd == "lock":
        sm.lock()
        print("✓ Scratchpad locked")
    
    elif cmd == "check":
        if len(sys.argv) < 3:
            print("Usage: check <text>")
            sys.exit(1)
        text = ' '.join(sys.argv[2:])
        if sm.check_unlock_signal(text):
            print("✓ SCRATCHPAD_READY detected - scratchpad unlocked")
        else:
            print("✗ No unlock signal found")
    
    elif cmd == "lock-section":
        if len(sys.argv) < 4:
            print("Usage: lock-section <section> <agent>")
            sys.exit(1)
        sm.lock_section(f"[{sys.argv[2]}]", sys.argv[3])
        print(f"✓ Section [{sys.argv[2]}] locked by {sys.argv[3]}")
    
    elif cmd == "unlock-section":
        if len(sys.argv) < 3:
            print("Usage: unlock-section <section>")
            sys.exit(1)
        sm.unlock_section(f"[{sys.argv[2]}]")
        print(f"✓ Section [{sys.argv[2]}] unlocked")
    
    elif cmd == "locks":
        locks = sm.get_locks()
        if not locks:
            print("No active locks")
        else:
            print("Active section locks:")
            for section, lock in locks.items():
                print(f"  {section}: locked by {lock['agent']}")
    
    elif cmd == "backup":
        bp = sm.backup()
        print(f"✓ Backup created: {bp.name}")
    
    elif cmd == "backups":
        for bp in sm.list_backups():
            print(f"  {bp['file']} ({bp['size']} bytes) - {bp['modified']}")
    
    elif cmd == "restore":
        if len(sys.argv) < 3:
            print("Usage: restore <filename>")
            sys.exit(1)
        bp = BACKUP_DIR / sys.argv[2]
        if sm.restore(bp):
            print(f"✓ Restored from {sys.argv[2]}")
        else:
            print(f"✗ Backup not found: {sys.argv[2]}")
    
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
