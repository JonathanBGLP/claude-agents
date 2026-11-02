# agent-toolkit

Colección personal de agentes y skills genéricos para Claude Code, pensados para reutilizarse durante años y en varios proyectos.

Contenido previsto:
- **Creador de agentes**: diseña, prueba y mejora otros agentes y skills.
- **Worldbuilder**: ayuda a escribir el lore de un videojuego RPG.

El plan está en [ROADMAP.md](ROADMAP.md). La investigación en la que se basan las decisiones está en [docs/investigacion-previa-2026-11.md](docs/investigacion-previa-2026-11.md).

## Cómo trabajar con el usuario

- Habla en español.
- Da tu opinión sincera: puntos fuertes, puntos débiles y una recomendación clara. Si crees que el usuario se equivoca, díselo y explica por qué. Lo pide explícitamente.
- Commits (desde 2026-11-02): hazlos sin pedir confirmación. Sigue haciendo falta su visto bueno en dos casos: el diff de cualquier cambio en un agente, y cualquier subida a GitHub, que solo se hace si la pide.
- Cuando diga de pasar a otro chat, dale el prompt para empezarlo.
- No des nada por definitivo sin pruebas. El usuario no quiere agentes "inventados" sin base: todo debe apoyarse en documentación oficial o en pruebas.

## Decisiones tomadas (2026-11-01)

- **Base:** el creador de agentes se construye **encima del `skill-creator` oficial de Anthropic**, reutilizando su sistema de pruebas (evals con y sin la skill, comparador ciego, optimización de la descripción). Le añadimos lo que no tiene:
  - decidir si conviene una skill, un subagente o una combinación;
  - un fichero de principios con fecha y fuente, más una skill que los actualiza desde fuentes oficiales;
  - un registro de lecciones aprendidas entre agentes (`LEARNINGS.md`).
- **Formatos:**
  - creador de agentes → **skill**, porque necesita entrevistar al usuario y los subagentes no pueden hacer preguntas;
  - ideador del worldbuilder → **skill**, porque es conversacional;
  - revisor de coherencia → **subagente de solo lectura**, porque empieza con contexto limpio.
- **Automejora:** la v2 del creador sale de aplicar sus propios procedimientos a sí mismo. Si la v2 es mejor que la v1 **no lo decide el creador** (los modelos favorecen su propio trabajo): lo deciden las pruebas, el comparador ciego y el usuario.
- **Cambios controlados:** ningún agente se modifica sin un diff aprobado por el usuario y un commit.
- **Lecciones:** cada fallo se clasifica como **específico** (va al agente concreto) o **general** (va al creador). De vez en cuando se podan las reglas que ya no aportan.
- **Worldbuilder genérico:** un solo agente, sin copias por juego. Lo propio de cada juego son **datos** en el repo del juego:
  - **biblia del mundo**: fichas con hechos concretos y cronología central;
  - **guía del juego**: tono, género, clichés prohibidos, qué es oficial y qué es borrador.
- **Alcance del worldbuilder:** historia, personajes, eventos, misiones principales y secundarias, sistema de magia y mecánicas de RPG (estilo The Witcher). **Nunca** motor, herramientas ni implementación.
- **Biblia en Markdown plano dentro de git:** durará más que los agentes, que se rehacerán con los años.

## Decisiones tomadas (2026-11-01, fase 2)

Evidencias en [docs/investigacion-fase-2-2026-11.md](docs/investigacion-fase-2-2026-11.md).

- **skill-creator sin copiar:** el creador lo carga en lugar de llevar una copia propia. Cambia a menudo (su formato de pruebas cambió entre septiembre y octubre de 2026) y una copia se quedaría congelada.
- **Un solo formato de pruebas** para skills y subagentes: el de `claude plugin eval` (una carpeta por caso), guardado en `evals/<agente>/<caso>/`. Los resultados de cada iteración no se versionan; la línea base aceptada sí, en `evals/<agente>/baseline/`.
- **Pruebas de subagentes:** la calidad del trabajo se prueba dentro de la sesión, lanzando el subagente real. La delegación solo se mide con `claude plugin eval`, que necesita la CLI con sesión iniciada; ahora mismo no está disponible.
- **Rutas:** las skills del repo resuelven la ruta real (`realpath`) antes de leer `principles/` o `LEARNINGS.md`, porque `..` a través de la junction lleva a `~/.claude`.

## Estado

Fases 0 (investigación previa) y 1 (preparación del repo) completadas.

- Repo de git privado en GitHub: [JonathanBGLP/claude-agents](https://github.com/JonathanBGLP/claude-agents), rama `main`.
- `~/.claude/skills` y `~/.claude/agents` son *junctions* a `skills/` y `agents/` de este repo: lo que se cree ahí lo carga Claude Code en cualquier proyecto (comprobado con una skill y un subagente de prueba).
- Para quitar una junction se usa `rmdir` desde cmd, nunca `rm -rf`: podría borrar el contenido del repo.

Fase 2 terminada (etiqueta de git `creador-v1.0`; la versión también está en `metadata.version` del `SKILL.md` del creador). Lo que incluye:
- **Principios v1** (`principles/principios.md`): contrastados el 2026-11-01 con su fuente por el verificador, con los matices aplicados y la sección de la fuente indicada en cada uno.
- **`creador-de-agentes`**, con su procedimiento de pruebas de subagentes. Todavía no se ha probado de forma sistemática: eso es la fase 3.
- **`actualizar-principios`** + **`verificador-de-principios`**: probados en 2 iteraciones (`evals/verificador-de-principios/workspace/`). Frente a Claude sin el agente, el veredicto es igual de bueno; lo que aporta el agente es que da siempre la URL y la sección, y que gasta unas 3 veces menos tokens.

Fase 3 terminada (2026-11-02, pruebas del creador):
- 4 casos en `evals/creador-de-agentes/`, con usuario simulado y ejecutor sin CLAUDE.md. Procedimiento, plan y registro de costes: [evals/creador-de-agentes/README.md](evals/creador-de-agentes/README.md).
- Línea base aceptada por el usuario en `evals/creador-de-agentes/baseline/1.0/`: con la skill 4/4 en las 12 ejecuciones (100 %); sin ella 31 % (0/4, 0/4, 2/4 y 3/4). En la parte 3 los asertos se endurecieron a posteriori (ver sus notas). Los resultados completos están en `workspace/iteration-1/` (no versionado), y las ejecuciones anuladas o sustituidas, en `workspace/apartadas/`.
- Con estos 4 casos la v1 ya saca el máximo: en la fase 4 solo detectan si la v2 empeora. Para medir si mejora hacen falta casos nuevos y asertos más duros.
- `agents/prueba-*.md` ya están borrados; para volver a probar, se copian de `evals/herramientas/`.

Fase 3b terminada (2026-11-02, agente investigador):
- `agents/investigador.md`: subagente de solo lectura que devuelve reglas con URL, sección, fecha y nivel (oficial, profesional o comunidad). El verificador sigue aparte (decisión del usuario).
- 4 casos en `evals/investigador/`, uno de ellos trampa. Línea base aceptada en `evals/investigador/baseline/1.0/`: 71 % con el agente y sin él; el agente gasta la mitad de tokens. Los asertos son flojos: propuestas para la iteración 2 en `evals/investigador/README.md`.

Siguiente: fase 4 (creador v2), en un chat nuevo. Plan, pruebas y prompt en [docs/borradores/fase-4-traspaso.md](docs/borradores/fase-4-traspaso.md). `evals/investigador/workspace/iteration-1/` no está versionado y hace falta para la línea base 1.0b: **no borrarlo**.

Biblia (decisión del usuario, 2026-11-02): antes de diseñarla se investiga cómo organizar mucha información enlazada (hipervínculos, glosario…), se habla y el usuario da el visto bueno (fase 5). Irá en un repo privado de GitHub, no en OneDrive.

Notas de las fases 3 y 3b que siguen valiendo:
- Las pruebas del creador van **por partes, un caso por chat**, porque no caben en una ventana de 5 horas. Las del investigador sí cupieron en un chat: unos 40 puntos del límite de 5 horas con 8 ejecuciones y 8 evaluadores.
- **Historial de git:** retirar los casos no basta, porque se leen con `git show HEAD:`. La subparte 1.1 se anuló por eso. Durante cada ejecución se sacan del repo `.git` y `workspace/` (ver en `LEARNINGS.md` qué hacer si mover `.git` falla a medias).
- `agents/prueba-ejecutor.md` y `agents/prueba-usuario.md` no están copiados; para las pruebas del creador se copian de `evals/herramientas/`.

## Notas prácticas para las pruebas (aprendidas en la fase 2)

- **Procedimiento:** `skills/creador-de-agentes/references/pruebas-de-subagentes.md`. Lecciones en `LEARNINGS.md`.
- **Líneas base sin contaminar:** primero se lanzan las ejecuciones con el agente. Las líneas base van después, con el agente y sus skills retirados temporalmente del repo (Claude Code recarga en caliente y deja de anunciarlos). Al terminar se restauran y se comprueba con `git status`. Hay que revisar en `transcript.md` que la línea base no leyó el agente ni `evals/`.
- **Resultados de cada ejecución:** `skills/creador-de-agentes/scripts/extraer_ejecucion.py`, en cuanto llega la notificación de fin.
- **Scripts del skill-creator:** el agregador y el visor (`--static`) funcionan sin cambios. El skill-creator instalado está en `%LOCALAPPDATA%\Claude-Data\...\skills-plugin\...\skills\skill-creator`; la copia más reciente es la de la carpeta `ab5c9d8b…`.
- **Sin CLI:** `claude -p` no tiene sesión iniciada fuera de la app. Por eso no se puede optimizar la descripción de una skill ni medir la delegación con `claude plugin eval`.
- **Ejecutar una skill en una prueba:** un subagente general-purpose que lee el `SKILL.md`. Si la skill delega en otro subagente y no lo espera, el subagente de prueba termina su turno sin presentar el resultado (ver `LEARNINGS.md`).

