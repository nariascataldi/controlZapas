# Tarea: Limpieza de historial Git

## Objetivo
Eliminar archivos sensibles del historial de Git para que no sean visibles en el repositorio remoto.

## Archivos a eliminar del historial
- `.antigravity/`
- `AGENT.md`
- `Docu.md`
- `NESTORBOT_PROMPT.md`

## Backup
Los archivos ya fueron respaldados en: `~/backup_controlZapas/`

## Pasos a ejecutar

### 1. Verificar/instalar git-filter-repo
```bash
pip install git-filter-repo
# o
brew install git-filter-repo
```

### 2. Clonar mirror (en carpeta temporal)
```bash
cd /tmp
git clone --mirror https://github.com/nariascataldi/controlZapas.git controlZapas.git
cd controlZapas.git
```

### 3. Eliminar archivos del historial
```bash
git filter-repo --path .antigravity --path AGENT.md --path Docu.md --path NESTORBOT_PROMPT.md --invert-paths --force
```

### 4. Verificar resultado
```bash
git log --oneline | head -20
git ls-files | grep -E "(antigravity|AGENT|Docu|NESTORBOT)" || echo "Archivos eliminados correctamente"
```

### 5. Reemplazar remote y forzar push
```bash
git remote set-url origin https://github.com/nariascataldi/controlZapas.git
git push --force --mirror
```

### 6. Limpiar
```bash
cd ~/Projects/controlZapas
rm -rf .antigravity AGENT.md Docu.md NESTORBOT_PROMPT.md
cp -r ~/backup_controlZapas/.antigravity .
cp ~/backup_controlZapas/*.md .
git status
```

## Importante
- Esto reescribirá el historial de commits
- Las URLs de commits cambiarán
- Todas las ramas se verán afectadas
- Reportar éxito/fallo al finalizar

---
Tarea asignada por Nestorbot | ID: 29
