# agent-toolkit

Agentes y skills genéricos para Claude Code. Plan: [ROADMAP.md](ROADMAP.md).

| Carpeta | Contenido |
|---|---|
| `skills/` | Skills: una carpeta por skill con su `SKILL.md`. |
| `agents/` | Subagentes: un fichero `.md` por subagente. |
| `principles/` | Buenas prácticas para diseñar agentes, cada una con fecha y fuente. |
| `evals/` | Casos de prueba y líneas base de cada agente. |
| `docs/` | Investigación y notas. |
| `LEARNINGS.md` | Fallos y lecciones aprendidas. |

`skills/` y `agents/` están enlazadas con `~/.claude/skills` y `~/.claude/agents`, así que Claude Code carga lo que hay en ellas.

Para enlazarlas en una máquina nueva (desde cmd, sin permisos de administrador; `~/.claude/skills` y `~/.claude/agents` no deben existir):

```
mklink /J "%USERPROFILE%\.claude\skills" "<ruta-del-repo>\skills"
mklink /J "%USERPROFILE%\.claude\agents" "<ruta-del-repo>\agents"
```

Para quitar una junction usa `rmdir "<ruta-de-la-junction>"` desde cmd. No uses `rm -rf` ni la papelera: algunas herramientas siguen el enlace y borran el contenido del repo.

`agents/` no lleva README a propósito: Claude Code lee los `.md` de esa carpeta como definiciones de subagentes, y un README ahí no lo es.
