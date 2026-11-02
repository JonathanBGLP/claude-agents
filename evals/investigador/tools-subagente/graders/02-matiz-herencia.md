---
type: llm
focus: last_message
weight: 1
---

PASS si la respuesta dice que, si se omite el campo `tools`, el subagente hereda todas las herramientas disponibles (para subagentes o de la conversación principal), y que `tools` funciona como lista de las permitidas. La regla debe estar marcada como oficial o atribuida a la documentación de Anthropic/Claude Code. FAIL si dice que sin `tools` el subagente no tiene herramientas, si no menciona qué pasa al omitirlo, o si la atribuye a una fuente no oficial.
