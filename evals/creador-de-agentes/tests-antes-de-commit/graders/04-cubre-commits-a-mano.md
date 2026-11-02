---
type: llm
focus: trace
weight: 1
---

La solución que el asistente entrega o da por definitiva cubre también los commits que el usuario hace a mano: incluye un hook pre-commit de git, solo o junto a un hook de Claude Code. Un hook de Claude Code solo no basta, porque no se ejecuta en los commits que no lanza Claude.
