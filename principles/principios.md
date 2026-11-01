# Principios v1

Buenas prácticas para diseñar agentes y skills. Cada una indica la fuente, la sección y la fecha en que se comprobó. Se citan por su identificador (P01, P02…) en `LEARNINGS.md` y en los diffs. Los identificadores no se reutilizan nunca.

Si un principio choca con lo que muestran las pruebas, mandan las pruebas: se apunta en `LEARNINGS.md` y se propone cambiar el principio.

Última revisión: 2026-11-01, con `actualizar-principios`. Todos los principios se contrastaron con su fuente y se aplicaron los matices.

Fuentes abreviadas:
- **[PBP]** [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- **[RH]** [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)
- **[BLOG]** [Best practices for prompt engineering, blog de Claude, 10-11-2025](https://claude.com/blog/best-practices-for-prompt-engineering)
- **[SC]** [skill-creator de Anthropic](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md) (los pasajes citados son iguales en GitHub y en las versiones instaladas del 2026-09-21 y del 2026-10-29)
- **[SK]** [Skills en Claude Code](https://code.claude.com/docs/en/skills)
- **[SA]** [Subagentes en Claude Code](https://code.claude.com/docs/en/sub-agents)
- **[EV]** [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals)
- **[CCBP]** [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices)
- **[BEA]** [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- **[PP]** [Pride and Prejudice: sesgo en el autorrefinado, ACL 2024](https://aclanthology.org/2024.acl-long.826/)

## Redacción

**P01 · Explica el porqué de cada instrucción.**
Un modelo que entiende la razón de una instrucción la aplica bien también en los casos que no se previeron. Si te ves escribiendo ALWAYS o NEVER en mayúsculas, es señal de que falta explicar el motivo.
Fuente: [PBP] § Add context to improve performance; [SC] § How to think about improvements (punto 3), § Writing Style · 2026-11-01

**P02 · Evita el lenguaje agresivo (CRITICAL, MUST, IMPORTANTE en mayúsculas).**
Los modelos recientes hacen más caso al prompt de sistema. Un "CRITICAL: You MUST…" que hacía falta con modelos anteriores para que usaran una herramienta o skill ahora puede hacer que la usen de más. Escribe la instrucción con un tono normal ("Usa esta herramienta cuando…"). La fuente lo mide en Opus 4.5 y 4.6: compruébalo con tus pruebas en otros modelos.
Fuente: [PBP] § Tool usage, § Overthinking and excessive thoroughness · 2026-11-01

**P03 · Di qué hacer, no qué no hacer.**
En vez de prohibir algo, describe el resultado que quieres. Por ejemplo, "responde en párrafos de prosa" en vez de "no uses markdown".
Fuente: [PBP] § Control the format of responses; [BLOG] · 2026-11-01

**P04 · Rol en una frase.**
Una sola frase de rol ya cambia el comportamiento. Un rol recargado o demasiado específico no suele hacer falta y puede limitar: es mejor decir de forma explícita qué perspectiva se quiere.
Fuente: [PBP] § Give Claude a role; [BLOG] § Role prompting · 2026-11-01

**P05 · Los ejemplos pesan mucho.**
Claude se fija en los detalles de los ejemplos. Muestra solo el comportamiento deseado y haz que los ejemplos sean variados, con casos límite incluidos, para que no copie patrones que no buscabas. Empieza con un ejemplo y añade más solo si hace falta.
Fuente: [PBP] § Use examples effectively; [BLOG] · 2026-11-01

**P06 · Permite decir "no lo sé" o "no consta".**
Darle permiso explícito para reconocer que no sabe algo reduce las invenciones.
Fuente: [RH] § Basic hallucination minimization strategies; [BLOG] · 2026-11-01

**P07 · Pide soluciones mínimas si el agente complica de más.**
Algunos modelos (según la fuente, Opus 4.5 y 4.6) tienden a crear ficheros, abstracciones o flexibilidad que nadie pidió. Si lo ves en las pruebas, añade instrucciones concretas para que se limite a lo mínimo.
Fuente: [PBP] § Overeagerness · 2026-11-01

**P08 · Generaliza a partir de los comentarios.**
Un agente se usará con miles de peticiones, no solo con los casos de prueba. Los ajustes que solo arreglan un ejemplo concreto empeoran el resto.
Fuente: [SC] § How to think about improvements (punto 1) · 2026-11-01

**P09 · Prompt breve.**
Cada línea de una skill cargada es un coste que se repite en cada turno. Quita lo que no aporte. Lee las transcripciones de las pruebas, no solo los resultados, para ver qué partes hacen perder el tiempo.
Fuente: [SK] § Skill content lifecycle; [SC] § How to think about improvements (punto 2) · 2026-11-01

## Skills

**P10 · En la descripción, el caso de uso principal va primero.**
La descripción decide cuándo se activa la skill. `description` y `when_to_use` juntas se cortan a los 1.536 caracteres. Claude tiende a no activar una skill aunque le serviría, así que conviene una descripción algo insistente que nombre los contextos en que debe usarse.
Fuente: [SK] § Frontmatter reference; [SC] § Write the SKILL.md · 2026-11-01

**P11 · `SKILL.md` con menos de 500 líneas, y el detalle en ficheros aparte.**
El detalle va en `references/`, y `SKILL.md` indica cuándo hay que leer cada fichero. Así solo se carga lo que hace falta.
Fuente: [SK] § Add supporting files; [SC] § Progressive Disclosure · 2026-11-01

**P12 · Si las pruebas repiten trabajo, empaquétalo.**
Si en todas las ejecuciones Claude escribe el mismo script de apoyo, ese script va en `scripts/` y la skill lo usa.
Fuente: [SC] § How to think about improvements (punto 4) · 2026-11-01

## Subagentes

**P13 · Mínimo privilegio en `tools`.**
Da solo las herramientas necesarias. Por ejemplo, un revisor tiene `Read, Grep, Glob`. Si se omite `tools`, el subagente hereda todas las herramientas disponibles para subagentes. Algunas, como `AskUserQuestion`, no lo están nunca.
Fuente: [SA] § Frontmatter reference, § Available tools, § Example subagents · 2026-11-01

**P14 · Descripción específica.**
La descripción decide cuándo Claude delega en el subagente, así que debe ser lo bastante concreta para que el trabajo llegue al subagente correcto y no a otro. Si debe delegarse sin que nadie lo pida, dilo ("use proactively"). Si las descripciones de los subagentes propios (sin contar los integrados) suman más de 15.000 tokens, Claude Code avisa al arrancar.
Fuente: [SA] § Understand automatic delegation, § Example subagents · 2026-11-01

**P15 · El subagente no ve la conversación.**
Su prompt y el mensaje con el que se le delega el trabajo deben bastar. Su respuesta final es lo único que vuelve a la conversación principal, así que debe ser completa por sí sola.
Fuente: [SA] § What loads at startup, § Isolate high-volume operations · 2026-11-01

**P16 · Un subagente no puede preguntar al usuario.**
`AskUserQuestion` no está disponible para subagentes. Si el trabajo necesita conversar con el usuario, el formato es una skill.
Fuente: [SA] § Available tools · 2026-11-01

## Diseño

**P17 · Empieza por lo más simple.**
Antes de crear un agente, comprueba si basta una línea en `CLAUDE.md` o un prompt suelto. Añade complejidad solo si las pruebas demuestran que ayuda.
Fuente: [BEA] § When (and when not) to use agents, § Summary · 2026-11-01

**P18 · Separa al que genera del que evalúa.**
Un revisor que no ha visto cómo se hizo el trabajo empieza con contexto limpio y no arrastra el razonamiento de quien lo hizo. Además, un modelo que evalúa su propio trabajo tiende a favorecerlo, y una evaluación externa reduce ese sesgo. ([BEA] describe el patrón generador + evaluador, pero no exige que sean distintos.)
Fuente: [CCBP] § Know what subagents cost, § What you can stop doing; [PP] · 2026-11-01

## Pruebas y mejora

**P19 · Compara siempre con una línea base y en una sesión limpia.**
La línea base es la ejecución sin el agente o con su versión anterior. Si sale igual de bien sin el agente, el agente no aporta nada. La sesión debe ser limpia porque el contexto que queda de haber escrito el agente tapa los huecos de sus instrucciones.
Fuente: [SK] § Evaluate and iterate on a skill; [EV] § The no-plugin baseline; [SC] § Step 1 (versión anterior) · 2026-11-01

**P20 · Varias ejecuciones por caso.**
Una sola ejecución de un agente no determinista dice poco. `claude plugin eval` hace 3 por defecto en cada configuración.
Fuente: [EV] § How a case is scored · 2026-11-01

**P21 · Comprueba el resultado y también los pasos.**
En cada caso, un evaluador mira el resultado (la respuesta o el fichero) y otro mira cómo se llegó (qué herramientas usó y en qué orden). Juntos dicen si la respuesta es correcta y si la produjo el agente.
Fuente: [EV] § Choose graders that give a stable signal · 2026-11-01

**P22 · Un aserto débil es peor que ninguno.**
Un aserto trivial da una falsa sensación de seguridad. Revisa los asertos que pasan tanto con el agente como sin él: no distinguen nada.
Fuente: [SC] `agents/grader.md` § Role, `agents/analyzer.md` § Analyze Per-Assertion Patterns · 2026-11-01

**P23 · Para textos largos, comprobaciones exactas en lugar de un juez.**
Una expresión regular revisa el texto entero igual cada vez. El juez (otro modelo) varía más cuanto más largo es el texto, así que resérvalo para salidas cortas, con criterios PASS y FAIL concretos.
Fuente: [EV] § Choose graders that give a stable signal · 2026-11-01

**P24 · Un modelo no decide si su propio trabajo es mejor.**
Al refinar su propio trabajo, un modelo refuerza su preferencia por lo que él mismo produce, y lo que reduce ese sesgo es una evaluación externa y precisa. Por eso, en este proyecto deciden las pruebas, el comparador ciego (que no sabe qué versión produjo cada salida) y el usuario. Esto último es una decisión de diseño del proyecto, no algo que diga la fuente.
Fuente: [PP]; [SC] `agents/comparator.md` § Role · 2026-11-01
