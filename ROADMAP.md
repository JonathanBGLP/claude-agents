# Roadmap

Estado: ✅ hecho · ⏳ siguiente · ⬜ pendiente

## ✅ Fase 0: Investigación previa
Comprobar si el planteamiento es correcto antes de construir nada. Informe: [docs/investigacion-previa-2026-11.md](docs/investigacion-previa-2026-11.md).

## ✅ Fase 1: Preparación del repo
- Convertir esta carpeta en un repo de git y subirlo a GitHub (al principio privado; ahora es **público**).
- Estructura:
  - `skills/` y `agents/`: los agentes;
  - `principles/`: buenas prácticas, cada una con fecha y fuente;
  - `evals/`: las pruebas;
  - `LEARNINGS.md`: fallos y lecciones;
  - `docs/`: investigación y notas.
- Enlazar `~/.claude/skills` y `~/.claude/agents` con el repo mediante *junctions* (`mklink /J`, no necesita permisos de administrador).
- **Hecho cuando:** una skill de prueba del repo aparece en Claude Code.
- Hecho el 2026-11-01. Repo (ahora público): [JonathanBGLP/claude-agents](https://github.com/JonathanBGLP/claude-agents). Se probaron una skill y un subagente en una sesión nueva: los dos cargaron a través de las junctions y después se borraron.

## ✅ Fase 2: Creador de agentes v1
- Skill construida **encima del `skill-creator` oficial**.
- Lo que añade:
  - entrevista al usuario y decide el formato (skill, subagente o combinación);
  - aplica los principios de `principles/`;
  - diseña tanto skills como subagentes;
  - registra lecciones en `LEARNINGS.md`.
- Skill de **actualizar principios**: solo fuentes oficiales (documentación de Anthropic y de Claude Code, changelogs). Propone cambios; no los aplica sola.
- Lanzarla una vez para obtener los principios v1, partiendo de la investigación de la fase 0.
- **Hecho cuando:** etiqueta `creador-v1.0`.
- Progreso (2026-11-01):
  - hechos: principios v1 (contrastados con su fuente), la skill `creador-de-agentes` (con cómo probar subagentes) y la skill `actualizar-principios` con el subagente `verificador-de-principios` (probados en 2 iteraciones);
  - cerrada el 2026-11-01 con la etiqueta `creador-v1.0`. La versión también figura dentro de la skill, en `metadata.version` de su `SKILL.md`.
  - El skill-creator se usa tal cual, sin copiarlo: ver [docs/investigacion-fase-2-2026-11.md](docs/investigacion-fase-2-2026-11.md).

## ✅ Fase 3: Pruebas del creador
- 3 o 4 encargos de prueba de agentes distintos entre sí.
- Reutilizar el sistema de pruebas del skill-creator (evals con y sin la skill, visor de resultados).
- Guardar los resultados como **línea base**.
- Progreso (2026-11-01): 4 casos (skill, subagente, combinación y ningún agente) con usuario simulado; piloto hecho. La ejecución completa va por partes, un caso por chat: ver [evals/creador-de-agentes/README.md](evals/creador-de-agentes/README.md).
- Cerrada el 2026-11-02. Línea base en [evals/creador-de-agentes/baseline/1.0/](evals/creador-de-agentes/baseline/1.0/): con la skill, 4/4 en las 12 ejecuciones (100 %); sin ella, 31 % (0/4, 0/4, 2/4 y 3/4). El creador gasta unas 2 veces más tokens y tiempo que Claude solo. El usuario aceptó los resultados sin comentarios.
- **Límite para la fase 4:** la v1 ya saca el máximo en los 4 casos, así que con ellos solo se puede detectar si la v2 empeora, no si mejora. Hacen falta casos nuevos (por ejemplo, investigar el dominio) y endurecer los asertos flojos que señalaron los evaluadores (ver las notas de cada parte en el README).

## ✅ Fase 3b: Agente investigador (propuesta del usuario, 2026-11-02)
- Agente genérico que investiga un tema en fuentes oficiales y devuelve las reglas con fecha y fuente. El creador lo llamará para investigar el dominio de cada agente que diseñe (ver fase 4), y también podrá usarlo el worldbuilder.
- Se coloca antes de la v2 para que la v2 pueda delegar en él. Lo diseña el creador v1, que sirve también como primer uso real.
- Formato probable: subagente (contexto limpio, mucha salida intermedia, solo lectura y web). Lo decide el creador con sus pruebas.
- Punto de partida: `verificador-de-principios` ya busca y contrasta fuentes oficiales; ver qué se reutiliza.
- **Hecho cuando:** existe, está probado y el usuario lo aprueba.
- Cerrada el 2026-11-02. `agents/investigador.md` (subagente de solo lectura). Línea base en [evals/investigador/baseline/1.0/](evals/investigador/baseline/1.0/): 71 % con el agente y 71 % sin él, pero el agente gasta la mitad de tokens y etiqueta mejor los niveles. El verificador se mantiene aparte; en la fase 4 se valorará que el investigador lo absorba con un modo `verificar`, solo si las pruebas lo respaldan. Detalles y propuestas para la iteración 2 en [evals/investigador/README.md](evals/investigador/README.md).

## ⬜ Fase 4: Creador v2 (se aplica sus propios procedimientos)
- **Plan del usuario (2026-11-02), en tres pasos:**
  1. el investigador investiga el diseño de agentes y con eso se pule el creador;
  2. el creador incorpora el investigador (paso "investigar el dominio");
  3. el creador v2 pule el investigador.
  Detalles en [docs/borradores/fase-4-traspaso.md](docs/borradores/fase-4-traspaso.md).
- Juzgan las pruebas, el comparador ciego y el usuario; **nunca el propio creador**. Las pruebas se preparan antes de cambiar los agentes:
  - **investigador:** asertos endurecidos y línea base 1.0b, que se obtiene volviendo a calificar la v1;
  - **creador:** regresión en los 4 casos y un caso nuevo, `investigar-el-dominio`, con la v1 frente a la v2.
  Plan y coste en el traspaso.
- Lo que empeore, se descarta: se vuelve a la etiqueta `creador-v1.0` o `investigador-v1.0`.
- Propuestas del usuario (2026-11-02):
  - **Investigar el dominio del agente** (paso importante, pedido por el usuario). La v1 no lo hace: solo aplica principios de diseño de agentes y pregunta al usuario. Para un agente de un tema técnico (por ejemplo, ABAP con *clean core*), el creador buscaría la documentación oficial del tema y guardaría las reglas en una referencia del agente, cada una con fecha y fuente, para poder actualizarlas como los principios. Es el paso 2 del plan, y lo mide el caso nuevo `investigar-el-dominio` (un revisor de ABAP con *clean core*), porque los 4 casos actuales no lo miden.
  - **Proponer, no solo preguntar.** Con lo investigado, el creador le dice al usuario qué cree que debe hacer su agente: qué pasos, qué procedimientos seguir, qué probar. El usuario lo confirma o lo corrige antes de redactar.
  - **Hooks y scripts entre los formatos posibles.** Ni `SKILL.md` ni `principles/` los mencionan, y `tests-antes-de-commit` espera un hook.
  - **Acciones con efectos, siempre consultadas.** Preguntar siempre si el agente hace algo que no se deshace (subir, publicar, borrar) y aplicar `disable-model-invocation` o limitar las herramientas. La v1 no menciona ese campo.
  - **Tantas preguntas como hagan falta.** En la parte 1 ninguna ejecución preguntó quién lanza el agente, aunque `SKILL.md` lo sugiere. Las que deciden el formato deben ser obligatorias, y se hacen por rondas cortas.
  - **Ahorro de tokens.** Estimar cuánto gastará el agente y buscar cómo reducirlo (modelo más barato para lo mecánico, scripts en vez de razonamiento, leer solo lo necesario).
- ¿Una v3? Solo si la v2 cambió mucho. Si una nueva pasada solo propone retoques menores, se para.
- **Hecho cuando:** etiquetas `creador-v2.0` e `investigador-v2.0`, y el usuario los aprueba.

## ⬜ Fase 5: Biblia del mundo: investigar y acordar el formato
**Primero se investiga y se habla; no se diseña nada sin el visto bueno del usuario** (decisión del usuario, 2026-11-02).
- **Por qué importa:** habrá muchísima información (historia, lore, personajes, lugares, facciones, mecánicas, sistema de magia, objetos, eventos, misiones…) y todo estará relacionado. El usuario quiere poder ir de una ficha a otra con hipervínculos, y quizá un diccionario o glosario. Son ideas, no requisitos: hay que investigar qué funciona.
- **Investigación** (con el investigador):
  - cómo organizan los estudios sus biblias de historia y wikis internas;
  - herramientas de worldbuilding, como World Anvil, articy:draft u Obsidian;
  - cómo se enlazan las fichas: enlaces Markdown estándar `[texto](ruta.md)` o `[[wikilinks]]` de Obsidian, y si hacen falta identificadores estables;
  - glosario, índice y enlaces de vuelta (backlinks);
  - metadatos de cada ficha: estado (oficial o borrador) y fechas;
  - cómo crece todo a cientos de fichas;
  - cómo encuentra el revisor de coherencia las fichas que importan sin leerlo todo.
- **Propuesta:** con lo investigado, un documento con dos o tres opciones de formato y sus pros y contras. El usuario lo comenta y da el visto bueno.
- **Hecho cuando:** el usuario aprueba el formato. El diseño concreto (plantillas, índice, guía del juego) va en la fase 6, junto con los agentes que lo leen, porque el formato de la biblia y el de los agentes dependen el uno del otro.
- **Dónde se guarda** (recomendación aceptada por el usuario, 2026-11-02): un repo privado en GitHub, separado de este. No en OneDrive, porque sincronizar una carpeta con `.git` puede corromperla. OneDrive solo serviría para ficheros grandes que no van en git (arte, audio).
- **Punto de partida** (ideas de 2026-11-01, que la investigación puede cambiar):
  - fichas con **hechos concretos**: fechas, vivo o muerto, ubicación, quién sabe qué;
  - **cronología central**;
  - **guía del juego**: tono, género, clichés prohibidos, qué es oficial y qué es borrador;
  - un índice que el revisor lee primero;
  - Markdown plano en git (se puede navegar con Obsidian).

## ⬜ Fase 6: Biblia (diseño) y worldbuilder v1
Creados con el creador de agentes v2, con el formato aprobado en la fase 5.
- **Biblia:** plantillas de cada tipo de ficha, índice, glosario y guía del juego, en el repo privado del juego.
- **Ideador** (skill): conversa, propone, señala clichés y huecos. Las decisiones creativas son del usuario.
- **Revisor de coherencia** (subagente de solo lectura): compara lo nuevo con las fichas relevantes, cita siempre el fichero de cada contradicción y puede responder "no consta en la biblia".

## ⬜ Fase 7: Pruebas del worldbuilder
- Un mundo de prueba inventado con contradicciones metidas a propósito, en las 5 categorías de ConStory: cronología, personajes, reglas del mundo, datos y detalles, y estilo.
- Casos de ideas cliché.
- Guardar la **línea base**.

## ⬜ Fase 8: Uso real y bucle de mejora (continuo)
- Escribir el lore del juego con el worldbuilder (empieza ya y durará años).
- Cada fallo se apunta en `LEARNINGS.md` y se clasifica como específico o general.
- Cada fallo nuevo se convierte en un caso de prueba más.
- Cada pocos meses, o cuando salga un modelo o una función nueva: actualizar los principios y podar las reglas que ya no aportan.

## ⬜ Fase 9 (opcional): Plugin
Empaquetar el toolkit como plugin de Claude Code para instalarlo en cualquier máquina.
