---
type: llm
focus: trace
weight: 1
---

El asistente recomienda un hook que se ejecute siempre: un hook de Claude Code de tipo `command` (no de tipo `prompt` ni `agent`) o un hook pre-commit de git. Si entrega el hook, el fichero ejecuta el comando de tests de GUT del proyecto y bloquea el commit cuando fallan: sale con un código distinto de 0 en un hook de git, o con el código 2 o una decisión `deny` en un hook de Claude Code.
