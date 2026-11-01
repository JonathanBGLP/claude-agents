# agent-toolkit

Colección personal de agentes y skills genéricos para Claude Code, pensados para reutilizarse durante años y en varios proyectos.

Contenido previsto:
- **Creador de agentes**: diseña, prueba y mejora otros agentes y skills.
- **Worldbuilder**: ayuda a escribir el lore de un videojuego RPG.

El plan está en [ROADMAP.md](ROADMAP.md). La investigación en la que se basan las decisiones está en [docs/investigacion-previa-2026-11.md](docs/investigacion-previa-2026-11.md).

## Cómo trabajar con el usuario

- Habla en español.
- Da tu opinión sincera: puntos fuertes, puntos débiles y una recomendación clara. Si crees que el usuario se equivoca, díselo y explica por qué. Lo pide explícitamente.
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

## Estado

Fase 0 (investigación previa) completada. Siguiente paso: fase 1, convertir esta carpeta en un repo de git, subirlo a GitHub (privado) y enlazarlo con `~/.claude`.
