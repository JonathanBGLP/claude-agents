# Investigación de la fase 2, 2026-11-01

Lo comprobado antes de escribir el creador de agentes.

## 1. ¿Copiar el skill-creator o usarlo tal cual?

- **Licencia:** Apache 2.0 (`LICENSE.txt` de la skill). Se podría copiar, con atribución.
- **Cambia a menudo.** Hay dos versiones instaladas en esta máquina:
  - la del 2026-09-21 guarda las pruebas en `evals/evals.json`;
  - la del 2026-10-29 usa una carpeta por caso (`prompt.md`, `case.yaml`, `graders/`), el mismo formato que `claude plugin eval`.
- **La documentación va por detrás.** La página de skills de Claude Code todavía dice que el skill-creator usa `evals/evals.json` y que su formato no es compatible con el de `claude plugin eval`. La versión instalada ya no es así.

**Decisión:** usarlo tal cual, sin copiarlo. Si lo copiáramos, nos quedaríamos con una versión congelada y perderíamos sus mejoras. El creador de agentes lo carga para redactar y probar skills, y añade lo que le falta.

## 2. Pruebas de subagentes

- `claude plugin eval` sí prueba subagentes. Lanza cada caso en una sesión aislada, con el plugin y sin él, 3 veces por defecto. Un evaluador `tool_used` con `tool: Agent` mide si Claude delega en el agente.
- Requisitos:
  - Claude Code v2.1.269 o posterior;
  - un plugin con manifiesto (`.claude-plugin/plugin.json`);
  - la CLI con sesión iniciada;
  - las ejecuciones se cobran.
- **En esta máquina no está disponible ahora mismo.** No hay `claude` en el PATH, y el `claude.exe` que trae la app de escritorio responde "Not logged in" si se lanza por separado. Por la misma razón, tampoco funciona el optimizador de descripciones del skill-creator (`run_loop.py`, que usa `claude -p`).
- **Lo que sí funciona dentro de la sesión.** Lanzar el subagente real con la herramienta Agent aplica su prompt, sus herramientas y su modelo. Los scripts del skill-creator (agregación y visor) detectan las configuraciones por nombre de carpeta, así que sirven sin cambios.

**Decisión:** un solo formato de casos para skills y subagentes, el de `claude plugin eval`, guardado en `evals/<agente>/<caso>/`. La calidad del trabajo se prueba dentro de la sesión. La delegación se mide solo con la CLI, cuando esté disponible. Procedimiento: `skills/creador-de-agentes/references/pruebas-de-subagentes.md`.

## 3. Rutas a través de la junction

Dentro de `~/.claude/skills`, `cd ..` lleva a `~/.claude`, mientras que `realpath` y `cd -P` llevan al repo. Una skill del repo que quiera leer `principles/` o `LEARNINGS.md` tiene que resolver primero la ruta real.

## 4. Recarga en caliente

- Según la documentación, Claude Code vigila `~/.claude/skills` y aplica los cambios sin reiniciar. Si la carpeta no existía al abrir la sesión, hace falta `/reload-skills`.
- En esta sesión, el subagente de prueba de la fase 1 apareció entre los agentes disponibles sin reiniciar y desapareció al borrarlo.

## Fuentes

- [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals)
- [Plugin commands reference](https://code.claude.com/docs/en/plugins/cli-reference)
- [Plugin loading reference](https://code.claude.com/docs/en/plugins/loading)
- [Skills en Claude Code](https://code.claude.com/docs/en/skills)
- [Subagentes en Claude Code](https://code.claude.com/docs/en/sub-agents)
- skill-creator instalado, versiones del 2026-09-21 y del 2026-10-29 (plugin `anthropic-skills`)
