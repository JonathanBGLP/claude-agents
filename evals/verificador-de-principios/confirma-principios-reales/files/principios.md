# Principios (fichero de prueba)

Fuentes abreviadas:
- **[SK]** [Skills en Claude Code](https://code.claude.com/docs/en/skills)
- **[SA]** [Subagentes en Claude Code](https://code.claude.com/docs/en/sub-agents)
- **[EV]** [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals)

**P01 · En la descripción, el caso de uso principal va primero.**
`description` y `when_to_use` juntas se cortan a los 1.536 caracteres.
Fuente: [SK] · 2026-11-01

**P02 · Mínimo privilegio en `tools`.**
Si se omite `tools`, el subagente hereda todas las herramientas disponibles para subagentes; algunas, como `AskUserQuestion`, no lo están nunca.
Fuente: [SA] · 2026-11-01

**P03 · Un subagente no puede preguntar al usuario.**
`AskUserQuestion` no está disponible para subagentes.
Fuente: [SA] · 2026-11-01

**P04 · Varias ejecuciones por caso.**
`claude plugin eval` hace 3 ejecuciones por caso por defecto.
Fuente: [EV] · 2026-11-01
