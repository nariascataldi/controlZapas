### Contenido de `commit.md`

**Descripción:** Agrupar todos los cambios actuales en commits semánticos significativos y realizar un push a la rama actual.

**Contexto opcional (Argumentos):** `{{arguments}}`,.

**Reglas:**
*   **Inspección inicial:** Primero, inspecciona el estado completo del repositorio ejecutando `git status --short`, `git diff --stat`, `git diff` y `git log --oneline -10`.
*   **Identificación por intención:** Clasifica los archivos en grupos según su propósito: `feature`, `fix`, `refactor`, `tests`, `docs`, `chore`, `release` o `config`.
*   **Commits independientes:** Crea múltiples commits si hay cambios que no están relacionados entre sí. No mezcles cambios distintos en un mismo commit.
*   **Uso de argumentos:** Si el usuario proporciona texto en `{{arguments}}`, utilízalo como contexto para ajustar los mensajes, pero prioriza la descripción precisa de los cambios reales,.
*   **Check de seguridad:** Antes de realizar el commit, verifica si hay archivos sensibles o sospechosos (como `.env`, tokens, credenciales o secretos). Si detectas alguno, detente y pregunta al usuario.
*   **Restricciones:** No uses `--no-verify`, no modifiques commits existentes (*amend*) y no realices *force push*.

**Flujo de ejecución:**
1.  **Plan de commit:** Muestra al usuario una propuesta con los archivos incluidos en cada commit sugerido.
2.  **Confirmación:** Si el agrupamiento es claro, continúa. Si hay ambigüedad, pide aclaraciones antes de proceder.
3.  **Ejecución por grupo:** Para cada grupo identificado, añade solo sus archivos con `git add <archivos>` y crea el commit con un mensaje semántico y conciso,.
4.  **Push:** Una vez creados todos los commits, ejecuta `git push`.
5.  **Resumen final:** Al terminar, resume los commits creados y la rama a la que se subieron los cambios.