# Investigación previa (fase 0), 2026-11-01

Objetivo: comprobar si el planteamiento del toolkit es correcto antes de construir nada.

## 1. Ya existe una base: el `skill-creator` de Anthropic

Qué hace:
- Entrevista al usuario y redacta la skill.
- Crea casos de prueba (`evals/evals.json`) y los ejecuta **con la skill y sin ella**, o contra la versión anterior.
- Itera a partir de los comentarios del usuario, con un visor de resultados.
- Tiene un **comparador ciego**: un agente que juzga dos versiones sin saber cuál es cuál.
- Optimiza la descripción que decide cuándo se activa la skill, con 20 consultas separadas en entrenamiento y prueba.

Principios que aplica:
- Explicar el porqué; ALWAYS/NEVER en mayúsculas es "señal de alarma".
- Generalizar a partir de los comentarios, sin ajustarse a ejemplos concretos.
- Mantener el prompt breve: menos de 500 líneas y el detalle en ficheros aparte.

Qué no hace:
- Solo crea skills: no diseña subagentes ni decide el formato.
- No tiene un fichero de principios actualizable.
- No tiene registro de lecciones entre agentes.

**Decisión:** construir el creador de agentes encima del skill-creator.

## 2. Skills frente a subagentes (Claude Code)

**Subagentes:**
- Ficheros Markdown con frontmatter (`name`, `description`, `tools`, `model`, `memory`, `skills`...) en `~/.claude/agents/` o `.claude/agents/`.
- Si dos tienen el mismo nombre, gana el del proyecto.
- Empiezan con **contexto limpio**: no ven la conversación.
- **No pueden usar `AskUserQuestion`**, así que no pueden hacer preguntas al usuario.
- Pueden lanzar otros subagentes (hasta 3 niveles por defecto).

**Skills:**
- Formato `SKILL.md` (estándar abierto Agent Skills) en `~/.claude/skills/<nombre>/` o `.claude/skills/<nombre>/`.
- Solo la descripción está siempre en contexto; el contenido se carga al usarse.
- Se ejecutan dentro de la conversación, salvo que se use `context: fork`.

**Decisión:**
- creador → skill;
- ideador → skill;
- revisor de coherencia → subagente de solo lectura.

## 3. Buenas prácticas oficiales actuales (base de los principios v1)

- **Rol:** sigue documentado, pero basta con una frase. Las personalidades elaboradas ("experto con 30 años...") suelen ser innecesarias; es mejor decir qué perspectiva se quiere.
- **Explicar el porqué** de cada instrucción.
- **Evitar el lenguaje agresivo** (CRITICAL, MUST): con los modelos actuales provoca que actúen de más.
- **Decir qué hacer**, no qué no hacer.
- **Los ejemplos se imitan casi literalmente:** solo deben mostrar el comportamiento deseado.
- **Permitir decir "no lo sé"** reduce las invenciones.
- **Los modelos actuales tienden a complicar de más** (ficheros y abstracciones de sobra): pedir soluciones mínimas.
- **Descripción específica**, con el caso de uso principal primero: es lo que decide cuándo se activa.
- **Mínimo privilegio en herramientas:** por ejemplo, un revisor con solo `Read, Grep, Glob`.
- **Empezar por lo más simple** y añadir complejidad solo si las pruebas demuestran que ayuda. El patrón generador + evaluador encaja con ideador + revisor.

## 4. Automejora

- Cuando un modelo refina su propio trabajo sin una referencia externa, **se refuerza su sesgo** hacia lo que él mismo produce, y a veces empeora. Lo que lo corrige es una referencia externa fiable.
- **Decisión:** la v2 del creador sale de sus propios procedimientos, pero la juzgan las pruebas, el comparador ciego y el usuario. El revisor de coherencia nunca es el ideador.

## 5. Worldbuilding y coherencia

- **FlawedFictions (COLM 2025):** detectando agujeros de guion, los modelos estaban casi al nivel del azar, y cuanto más largo el texto, peor.
- **ConStory-Bench (2026):**
  - Clasifica los errores en 5 categorías: cronología y lógica de la trama, personajes, reglas del mundo, datos y detalles, narrativa y estilo.
  - Los más frecuentes son los de **datos y detalles** y los de **cronología**.
  - El método que mejor funciona: extraer los fragmentos propensos a contradicción, compararlos de dos en dos y citar la evidencia.
- **Implicaciones:**
  - La biblia se organiza en fichas con hechos concretos y una cronología central.
  - El revisor compara lo nuevo solo con las fichas relevantes, cita siempre el fichero y puede decir "no consta".
  - Las 5 categorías de ConStory sirven de base para las pruebas.
- **Herramientas comerciales:** Sudowrite (Story Bible) y NovelCrafter (Codex) guardan la biblia, pero no se ha visto que detecten contradicciones de forma fiable.
- **Formato:** Markdown plano en git (se puede navegar con Obsidian). La biblia durará años; los agentes se rehacerán.

## Fuentes

- [Subagentes en Claude Code](https://code.claude.com/docs/en/sub-agents)
- [Skills en Claude Code](https://code.claude.com/docs/en/skills)
- [skill-creator (Anthropic)](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md)
- [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- [Best practices for prompt engineering (blog de Claude, nov. 2025)](https://claude.com/blog/best-practices-for-prompt-engineering)
- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- [Pride and Prejudice: sesgo en el autorrefinado (ACL 2024)](https://arxiv.org/abs/2402.11436)
- [Self-Improvement of LLMs: overview (2026)](https://arxiv.org/pdf/2603.25681)
- [Finding Flawed Fictions (COLM 2025)](https://arxiv.org/abs/2504.11900v2)
- [ConStory-Bench (2026)](https://arxiv.org/html/2603.05890)
- [Sudowrite: plantilla de story bible](https://sudowrite.com/blog/story-bible-template/)
- [Claude Code + Obsidian](https://dev.to/starmorph/obsidian-claude-code-the-complete-integration-guide-8c7)
