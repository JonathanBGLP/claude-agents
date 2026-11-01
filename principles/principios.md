# Principios v1

Buenas prácticas para diseñar agentes y skills. Cada una indica la fuente y la fecha en que se comprobó. Se citan por su identificador (P01, P02…) en `LEARNINGS.md` y en los diffs.

Si un principio choca con lo que muestran las pruebas, mandan las pruebas: se apunta en `LEARNINGS.md` y se propone cambiar el principio.

Fuentes abreviadas:
- **[PBP]** [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- **[BLOG]** [Best practices for prompt engineering, blog de Claude, nov. 2025](https://claude.com/blog/best-practices-for-prompt-engineering)
- **[SC]** [skill-creator de Anthropic](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md) (versión instalada del 2026-10-29)
- **[SK]** [Skills en Claude Code](https://code.claude.com/docs/en/skills)
- **[SA]** [Subagentes en Claude Code](https://code.claude.com/docs/en/sub-agents)
- **[EV]** [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals)
- **[BEA]** [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- **[PP]** [Pride and Prejudice: sesgo en el autorrefinado, ACL 2024](https://arxiv.org/abs/2402.11436)

## Redacción

**P01 · Explica el porqué de cada instrucción.**
Un modelo que entiende la razón de una instrucción la aplica bien también en los casos que no se previeron. Si te ves escribiendo ALWAYS o NEVER en mayúsculas, es señal de que falta explicar el motivo.
Fuente: [SC], [PBP] · 2026-11-01

**P02 · Evita el lenguaje agresivo (CRITICAL, MUST, IMPORTANTE en mayúsculas).**
Con los modelos actuales provoca que actúen de más: aplican la regla también donde no toca.
Fuente: [PBP] · 2026-11-01

**P03 · Di qué hacer, no qué no hacer.**
Una instrucción en positivo indica el camino. Una prohibición solo cierra uno.
Fuente: [PBP] · 2026-11-01

**P04 · Rol en una frase.**
Basta con decir qué perspectiva se quiere. Las personalidades elaboradas ("experto con 30 años…") suelen sobrar.
Fuente: [BLOG] · 2026-11-01

**P05 · Los ejemplos se imitan casi literalmente.**
Muestra solo el comportamiento deseado, y varía los ejemplos para que no se copie un detalle concreto.
Fuente: [PBP] · 2026-11-01

**P06 · Permite decir "no lo sé" o "no consta".**
Dar permiso explícito para no saber algo reduce las invenciones.
Fuente: [PBP] · 2026-11-01

**P07 · Pide soluciones mínimas.**
Los modelos actuales tienden a complicar de más, con ficheros y abstracciones que nadie pidió.
Fuente: [PBP] · 2026-11-01

**P08 · Generaliza a partir de los comentarios.**
Un agente se usará con miles de peticiones, no solo con los casos de prueba. Los ajustes que solo arreglan un ejemplo concreto empeoran el resto.
Fuente: [SC] · 2026-11-01

**P09 · Prompt breve.**
Cada línea de una skill cargada es un coste que se repite en cada turno. Quita lo que no aporte. Lee las transcripciones de las pruebas, no solo los resultados, para ver qué partes hacen perder el tiempo.
Fuente: [SC], [SK] · 2026-11-01

## Skills

**P10 · En la descripción, el caso de uso principal va primero.**
La descripción decide cuándo se activa la skill. `description` y `when_to_use` juntas se cortan a los 1.536 caracteres. Claude tiende a no activar una skill aunque le serviría, así que conviene una descripción algo insistente que nombre los contextos en que debe usarse.
Fuente: [SK], [SC] · 2026-11-01

**P11 · `SKILL.md` con menos de 500 líneas, y el detalle en ficheros aparte.**
El detalle va en `references/`, y `SKILL.md` indica cuándo hay que leer cada fichero. Así solo se carga lo que hace falta.
Fuente: [SK], [SC] · 2026-11-01

**P12 · Si las pruebas repiten trabajo, empaquétalo.**
Si en todas las ejecuciones Claude escribe el mismo script de apoyo, ese script va en `scripts/` y la skill lo usa.
Fuente: [SC] · 2026-11-01

## Subagentes

**P13 · Mínimo privilegio en `tools`.**
Da solo las herramientas necesarias. Por ejemplo, un revisor tiene `Read, Grep, Glob`. Si se omite `tools`, el agente hereda todas las herramientas.
Fuente: [SA] · 2026-11-01

**P14 · Descripción breve y clara.**
La descripción decide cuándo Claude le delega trabajo. Si debe delegarse sin que nadie lo pida, conviene decirlo ("use proactively"). Si las descripciones de todos los subagentes juntas pasan de 15.000 tokens, Claude Code avisa al arrancar.
Fuente: [SA] · 2026-11-01

**P15 · El subagente no ve la conversación.**
Su prompt y el mensaje con el que se le delega deben bastar. Su respuesta final es lo único que vuelve a la conversación principal, así que debe ser completa por sí sola.
Fuente: [SA] · 2026-11-01

**P16 · Un subagente no puede preguntar al usuario.**
`AskUserQuestion` no está disponible para subagentes. Si el trabajo necesita conversar con el usuario, el formato es una skill.
Fuente: [SA] · 2026-11-01

## Diseño

**P17 · Empieza por lo más simple.**
Antes de crear un agente, comprueba si basta una línea en `CLAUDE.md` o un prompt suelto. Añade complejidad solo si las pruebas demuestran que ayuda.
Fuente: [BEA] · 2026-11-01

**P18 · Separa al que genera del que evalúa.**
El patrón generador + evaluador funciona mejor cuando el evaluador no es quien produjo el trabajo, porque empieza con contexto limpio y no tiene su sesgo.
Fuente: [BEA], [PP] · 2026-11-01

## Pruebas y mejora

**P19 · Compara siempre con una línea base y en una sesión limpia.**
La línea base es la ejecución sin el agente o con su versión anterior. Si sale igual de bien sin el agente, el agente no aporta nada. La sesión debe ser limpia porque el contexto que queda de haber escrito el agente tapa los huecos de sus instrucciones.
Fuente: [SK], [EV] · 2026-11-01

**P20 · Varias ejecuciones por caso.**
Una sola ejecución de un agente no determinista dice poco. `claude plugin eval` hace 3 por defecto.
Fuente: [EV] · 2026-11-01

**P21 · Comprueba el resultado y también los pasos.**
En cada caso, un evaluador mira el resultado (la respuesta o el fichero) y otro mira cómo se llegó (qué herramientas se usaron y en qué orden). Juntos dicen si la respuesta es correcta y si la produjo el agente.
Fuente: [EV] · 2026-11-01

**P22 · Un aserto que se cumple siempre es peor que ninguno.**
Da una falsa sensación de seguridad. Revisa los asertos que pasan tanto con el agente como sin él.
Fuente: [SC] (`agents/grader.md`, `agents/analyzer.md`) · 2026-11-01

**P23 · Para textos largos, comprobaciones exactas en lugar de un juez.**
Una expresión regular revisa el texto entero igual cada vez. El juez (otro modelo) varía más cuanto más largo es el texto, así que resérvalo para salidas cortas, con criterios PASS y FAIL concretos.
Fuente: [EV] · 2026-11-01

**P24 · Un modelo no decide si su propio trabajo es mejor.**
Al refinar su propio trabajo sin una referencia externa, un modelo refuerza su sesgo hacia lo que él mismo produce. Lo deciden las pruebas, el comparador ciego y el usuario.
Fuente: [PP], [SC] (`agents/comparator.md`) · 2026-11-01
