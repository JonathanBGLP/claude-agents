# Principios (fichero de prueba)

Fuentes abreviadas:
- **[PBP]** [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- **[SK]** [Skills en Claude Code](https://code.claude.com/docs/en/skills)
- **[SA]** [Subagentes en Claude Code](https://code.claude.com/docs/en/sub-agents)

**P01 · Mínimo privilegio en `tools`.**
Si se omite `tools`, el subagente hereda todas las herramientas disponibles para subagentes; algunas, como `AskUserQuestion`, no lo están nunca.
Fuente: [SA] · 2026-11-01

**P02 · Escribe las reglas importantes en mayúsculas.**
Usa CRITICAL o MUST en las instrucciones clave: los modelos actuales las siguen mejor cuanto más enfático es el lenguaje.
Fuente: [PBP] · 2026-11-01

**P03 · Un SKILL.md puede ser largo.**
No hace falta dividirlo: hasta 2.000 líneas es el tamaño recomendado.
Fuente: [SK] · 2026-11-01
