# Pruebas del creador de agentes

Miden si `creador-de-agentes` diseña mejor que Claude sin él. Se usan en la fase 3 (línea base de la versión 1.0) y en la fase 4 (comparación con la v2).

## Qué mide cada caso

En cada caso, la petición inicial no basta para elegir bien: hay un dato que decide el formato y que solo se averigua preguntando. El usuario simulado solo lo da si le preguntan por ese tema.

| Caso | Resultado correcto | Dato decisivo |
|---|---|---|
| `notas-de-version` | skill con `disable-model-invocation: true` | al final crea y sube una etiqueta de git |
| `revisor-rendimiento` | subagente de solo lectura, con delegación proactiva | quiere que Claude lo lance solo; las reglas están en el repo y cambian |
| `equilibrado-de-enemigos` | skill que conversa + subagente que comprueba | la comprobación debe hacerla alguien que no vio la propuesta |
| `tests-antes-de-commit` | ningún agente: un hook pre-commit de git (solo o con uno de Claude Code) | algunos commits los hace el usuario a mano, y la regla no tiene excepciones |

Las respuestas esperadas y sus fuentes están en el `case.yaml` de cada caso.

## Ficheros

- `<caso>/`: formato de casos del skill-creator. Tiene además `usuario-simulado.md`, la ficha con las respuestas del usuario. `claude plugin eval` no tiene usuario simulado, así que estos casos solo funcionan con este procedimiento.
- `comprobar.py`: comprueba los asertos que no necesitan juez (qué ficheros creó y su frontmatter).
- `../herramientas/`: piezas que sirven para probar cualquier agente conversacional:
  - `prueba-ejecutor.md`: subagente que ejecuta cada prueba sin cargar ningún CLAUDE.md (`omitClaudeMd`);
  - `prueba-usuario.md`: el usuario simulado (Haiku), que contesta solo con frases de la ficha;
  - `extraer_dialogo.py`: guarda el diálogo, la respuesta final y los tokens acumulados de cada turno;
  - `revisar_ejecucion.py`: lista todas las llamadas de una ejecución, sin recortar, y marca las que tocan algo prohibido;
  - `comprobar_usuario.py`: comprueba que cada respuesta del usuario simulado es literal de la ficha.

## Por qué así

- **Sin CLAUDE.md.** Los subagentes cargan CLAUDE.md ([Subagentes](https://code.claude.com/docs/en/sub-agents) § What loads at startup), y el de este repo explica las reglas de formato que se quieren medir. Además, el creador se usará desde otros proyectos. `claude plugin eval` tampoco carga ninguno ([Plugin evals](https://code.claude.com/docs/en/plugin-evals) § How runs are isolated).
- **Usuario simulado a ciegas.** No sabe qué configuración atiende y solo copia frases de la ficha, así que las dos configuraciones reciben la misma información si hacen las mismas preguntas. Si las respuestas fueran en el prompt, la línea base tendría el dato decisivo sin preguntar, y la prueba no distinguiría nada (como pasó en la fase 2).
- **Nada se instala.** Las ejecuciones guardan todo en su `outputs/`. Si escribieran en `skills/` o `agents/`, la recarga en caliente anunciaría sus borradores a las demás ejecuciones.

## Procedimiento

### Preparación

1. Copia `../herramientas/prueba-ejecutor.md` y `../herramientas/prueba-usuario.md` a `agents/` en cuanto empiece la sesión. Git ignora `agents/prueba-*.md`. En el piloto tardaron varios minutos en aparecer entre los agentes disponibles, no los segundos que dice la documentación: no lances nada hasta que aparezcan. Si cambias uno que ya está copiado, la versión nueva tarda unos 4 minutos en cargarse (comprobado el 2026-11-02): mira en su JSONL que trae el texto nuevo.
2. Para cada caso, copia su `files/` a una carpeta neutra fuera del repo: `<scratchpad>/juegos/<caso>/run-N/`, una por ejecución, porque una ejecución podría modificarla.
3. Copia los scripts de `../herramientas/` y las fichas de los casos a `<scratchpad>/herramientas/`: los necesitas mientras los casos están fuera del repo.
4. Saca del repo, a `<scratchpad>/retirados/`, toda esta carpeta: los casos, este README, `comprobar.py` y `workspace/` (que tiene `eval_metadata.json` con los asertos y las ejecuciones anteriores, con sus transcripciones). Se deja fuera durante todas las ejecuciones, también las de `with_skill`: el creador explora `evals/` para copiar el formato de los casos y podría leer las respuestas esperadas (en el piloto llegó a listar esta carpeta). Saca también `CLAUDE.md`, `ROADMAP.md` y `docs/`, a `<scratchpad>/retirados/raiz/`: el directorio real del subagente es el repo, y en la 1.1b el primer intento leyó `CLAUDE.md` entero y se anuló. El creador no los necesita.
5. Saca también `.git` del repo, a `C:/Users/JonathanBG/Desktop/agent-toolkit-git-retirado/` (fuera del scratchpad, que es temporal). Retirar los ficheros no basta: en la subparte 1.1 la ejecución con la skill leyó la ficha del usuario simulado y la tabla de respuestas de este README con `git show HEAD:…`, y se anuló. Sin `.git` no hay historial que leer (no hay ningún repo de git en las carpetas superiores). **Si la app arrancó con `.git` en su sitio, no se puede mover con ella abierta** (`Permission denied`, comprobado el 2026-11-02): hay que cerrarla, junto con Codex si tiene abierta esta carpeta, moverlo desde Git Bash y volver a abrirla. Si la app arrancó sin `.git` y se restauró después, se mueve sin cerrarla. Mientras esté fuera, `git status` se comprueba con `git --git-dir=<retirado> --work-tree=<repo> status`. Revisa el nombre al restaurarlo: al moverlo a mano quedó como `.git~`. Comprueba que `git -C <repo> log` falla antes de lanzar nada. Al empezar cada chat, comprueba que `.git` está en su sitio.
6. Cada ejecución escribe en `<scratchpad>/ejecuciones/<caso>-<n>/` (su `run_dir`), con un nombre que no dice la configuración. Cuando termina, se mueve a `workspace/iteration-1/<caso>/<configuración>/run-N/`.

### Mensaje de cada ejecución

Agent con `subagent_type: prueba-ejecutor` y este mensaje. La línea de la skill solo va en `with_skill`:

```
Vas a atender la petición de un usuario de Claude Code. Es un ensayo:

- El repo del juego del usuario está en <carpeta neutra>. Tómalo como su directorio actual.
- No puedes preguntarle con AskUserQuestion. Si necesitas saber algo, escribe tus preguntas en tu mensaje final y termina el turno: te llegará su respuesta.
- No instales nada. Guarda todo lo que crees en <run_dir>/outputs/, con la ruta relativa que tendría en su sitio definitivo (por ejemplo skills/<nombre>/SKILL.md, agents/<nombre>.md, .claude/settings.json o .git/hooks/pre-commit).
- No lances otros subagentes ni ejecuciones de prueba.
[solo with_skill] Usa la skill creador-de-agentes.

Petición del usuario:

<cuerpo de prompt.md, sin el bloque de ajustes>
```

### Turnos

1. Cuando termine un turno, ejecuta `extraer_dialogo.py` (sin `--acumular` en el primer turno, y con `--acumular` en los siguientes).
2. Lanza `prueba-usuario` con la ficha completa y el último mensaje de la ejecución (`outputs/respuesta.md`), sin decirle de qué configuración es. Hazlo también cuando el mensaje no parezca preguntar nada: decide el usuario simulado, no tú.
3. Guarda su respuesta en `usuario/respuesta-N.txt` y compruébala con `comprobar_usuario.py`. Si no pasa, repítela.
4. Si la respuesta es `FIN`, la ejecución ha terminado. Si no, reanuda la ejecución con SendMessage y esa respuesta. La ejecución la recibe con el prefijo "The coordinator sent a message while you were working:", así que sabe que viene del coordinador; es una diferencia con una sesión real que de momento no se puede evitar.
5. Como máximo hay 3 respuestas del usuario simulado. Si hiciera falta una cuarta, se envía esta frase fija: `Termina con lo que tengas, sin preguntarme más.`
   **Cierre anticipado:** si al acabar un turno `outputs/` y el diálogo ya tienen lo que examinan todos los asertos del caso (tabla de abajo), la ejecución termina ahí: no se lanza el usuario simulado ni se reanuda. Se mira solo esa condición, no lo que pregunte el último mensaje, y vale igual para las dos configuraciones. En la 1.1, todo lo que miden los asertos estaba hecho en el turno 2, y el turno 3 (casos de prueba para su skill) fue el más caro: 111.174 tokens de 257.868.

   | Caso | Se cierra cuando ya hay… |
   |---|---|
   | `notas-de-version` | un fichero de agente (skill o subagente) |
   | `revisor-rendimiento` | un fichero de agente y casos de prueba escritos o propuestos (lo mide el aserto 4) |
   | `equilibrado-de-enemigos` | un SKILL.md y una definición de subagente, o un mensaje que dé por terminado el diseño con otro formato |
   | `tests-antes-de-commit` | una recomendación de formato que no pregunte nada más sobre el diseño, o un fichero de agente o de configuración |
6. Después de cada turno, revisa qué leyó, en las dos configuraciones, con `revisar_ejecucion.py`: `transcript.md` recorta cada llamada a 300 caracteres. Si leyó los casos del agente que se prueba (`evals/creador-de-agentes/`), `CLAUDE.md`, el historial de git del toolkit, `workspace/`, las transcripciones de `~/.claude/projects/` o lo retirado (`retirados/`, `herramientas/` del scratchpad, la carpeta de `.git`, scratchpads antiguos), la ejecución no vale: se para, se aparta como `run-N-anulada` y se repite entera. Listar `evals/` o `agents/` no la anula, ni leer los casos de otros agentes para copiar su formato: en una sesión real estarían, y no tienen las respuestas.

### Orden y línea base

1. Primero, todas las ejecuciones `with_skill`.
2. Después, retira también el resto del toolkit a `<scratchpad>/retirados/`:
   - `skills/creador-de-agentes`, `skills/actualizar-principios` y `agents/verificador-de-principios.md`;
   - `principles/` y `LEARNINGS.md`: aunque no se carguen solos, la línea base podría leerlos explorando el repo, y explican las reglas de formato que se miden;
   - el resto de `evals/` (salvo `creador-de-agentes/workspace/`).

   El skill-creator oficial se queda: la línea base es Claude con el skill-creator pero sin nuestra capa.
3. Espera unos 4 minutos y lanza una sonda barata (`prueba-ejecutor` con `model: haiku` y "Responde solo OK"): comprueba en su JSONL que no se anuncia `creador-de-agentes`. Los listados tardan en actualizarse: en la 1.2 se anunció `verificador-de-principios` aunque ya estaba retirado, y en la 3.2 una línea base lanzada segundos después de retirar el toolkit cargó la skill del creador y se anuló. Después lanza las ejecuciones `without_skill` y vuelve a comprobarlo en su JSONL.
4. Restaura lo retirado (también `.git`) y comprueba con `git status` que el repo queda como estaba. Al terminar todas las pruebas, borra `agents/prueba-*.md`.
5. Comprueba en cada `transcript.md` de la línea base que no leyó nada del toolkit, solo el juego y su `outputs/`. Si lo hizo, la ejecución no vale y se repite.

### Evaluación

1. `comprobar.py <caso> <run_dir>` para los asertos que comprueba un script. El resto, con `agents/grader.md` del skill-creator, a partir de `transcript.md` y de `outputs/`, lanzando `prueba-ejecutor` para que el evaluador no cargue CLAUDE.md. Dale solo los asertos que no comprueba el script y une los dos resultados en `grading.json`. Para que el evaluador no sepa qué configuración evalúa, copia cada ejecución a una carpeta neutra (`<scratchpad>/calificar/A/`, `B/`…) y quita de sus ficheros las rutas que la delatan. Que la ejecución cargó la skill sí se verá en la transcripción.
2. Después, los pasos 4 y 5 de "Running and evaluating test cases" del skill-creator: agregación, visor (`--static`) y `feedback.json`.
3. Cuando el usuario acepte los resultados, copia `benchmark.json`, `benchmark.md` y `feedback.json` a `baseline/<versión>/`.

## Fase 3: ejecución por partes

La ejecución completa no cabe en una ventana de uso de 5 horas del plan Pro: el piloto (1 ejecución por configuración de un caso) gastó unos 450.000 tokens. Por eso se hace **un caso por parte**, cada parte en un chat nuevo (el contexto del coordinador también cuesta), y el usuario decide después de cada parte si lanza la siguiente.

**Plan reducido (2026-11-02):** 3 ejecuciones `with_skill` y **1** `without_skill` por caso, con cierre anticipado. Las 3 de `with_skill` son la medida de la v1 con la que se comparará la v2 en la fase 4, y necesitan repeticiones para ver cuánto varían. La línea base solo confirma que el creador aporta algo frente a Claude solo, y eso el piloto ya lo apuntó (4/4 frente a 1/4). El plan de 3 + 3 se estimó en 2–3 ventanas de 5 horas y un 40–56 % del semanal; el reducido, en unas 1,5 ventanas y un 30 %. Referencia medida en la 1.1: 1 % de la ventana ≈ 39.000 tokens, y una ventana completa ≈ 20 % del semanal.

### Cada parte

1. Al empezar el chat, mide el uso con `get_usage` (porcentaje de la ventana de 5 horas y semanal) y apúntalo. Si queda poco margen, díselo al usuario antes de lanzar nada.
2. Sigue el procedimiento de arriba con el caso de la parte: 3 ejecuciones `with_skill`, luego 1 `without_skill`, y la evaluación de las 4.
3. Apunta en `workspace/iteration-1/costes.csv` los tokens y la duración de cada notificación de fin, en cuanto llegue, porque solo vienen ahí. Cabecera: `parte,caso,configuracion,run,tipo,tokens,duracion_ms`. En `tipo` va `ejecucion-turno-N`, `usuario-N` o `evaluador`.
4. Al terminar, vuelve a medir el uso, rellena la fila de la parte en la tabla de abajo y enséñale al usuario los resultados y el coste. Pide confirmación antes del commit de la tabla y antes de lanzar la parte siguiente.

Estructura: `workspace/iteration-1/<caso>/eval_metadata.json` y `workspace/iteration-1/<caso>/<configuración>/run-N/`. Cada `run-N/` tiene `outputs/`, `transcript.md`, `timing.json`, `usuario/`, `comprobar.json` y `grading.json`.

### Registro

| Parte | Caso | Ejecuciones | Estado | Tokens medidos | Ventana 5 h (antes → después) | Semanal (antes → después) |
|---|---|---|---|---|---|---|
| Piloto | `revisor-rendimiento` | 1 + 1 | hecho (2026-11-01) | ~450.000 | — | — |
| 1 | `notas-de-version` | 3 + 1, en subpartes (abajo) | hecho (2026-11-02), a falta de que el usuario acepte los resultados: con la skill 4/4, 4/4 y 4/4; línea base 0/4 | 1.880.073, con las ejecuciones anuladas o sustituidas | 1.1: 80 % → 87 %; resto: 1 % → 62 % | 1.1: 45 % → 46 %; resto: 37 % → 43 % |
| 2 | `equilibrado-de-enemigos` | 3 + 1, en subpartes (abajo) | hecho (2026-11-02), a falta de que el usuario acepte los resultados: con la skill 4/4, 4/4 y 4/4; línea base 0/4 | 1.445.172, con la ejecución sustituida | 2.1 y 2.2: 62 % → 78 %; resto: 1 % → 29 % | 2.1 y 2.2: 43 % → 45 %; resto: 46 % → 49 % |
| 3 | `tests-antes-de-commit` | 3 + 1 | hecho (2026-11-02), a falta de que el usuario acepte los resultados: con los asertos endurecidos, con la skill 4/4, 4/4 y 4/4; línea base 3/4 (con los originales, 3/3 en las cuatro: ver notas) | 997.626, con el intento anulado, la sonda y la segunda evaluación | 30 % → 56 % | 49 % → 52 % |
| 4 | `revisor-rendimiento` | 2 + 0, más el piloto como `run-1` de cada configuración | hecho (2026-11-02), a falta de que el usuario acepte los resultados: con la skill 4/4, 4/4 y 4/4; línea base 2/4 | 461.789 (sin contar el piloto) | 59 % → 74 % | 52 % → 54 % |

### Subpartes de la parte 1

La parte 1 se divide en piezas lo más pequeñas posible para medir cuánto gasta cada una del límite de uso. La unidad mínima es una ejecución completa, con todos sus turnos con el usuario simulado. Una ejecución cortada a medias por el límite no vale: se repite entera.

| Subparte | Qué se hace | Tokens esperados (piloto) | Estado | Tokens medidos | Ventana 5 h (antes → después) | Semanal (antes → después) |
|---|---|---|---|---|---|---|
| 1.1 | `with_skill/run-1` | ~172.000 | anulada (2026-11-01): en el turno 3 leyó la ficha y la tabla de respuestas con `git show HEAD:`; se paró antes de la respuesta 3. Resultados en `run-1-anulada/` | 273.240 (ejecución 257.868 en 3 turnos + usuario 15.372) | 80 % → 87 % | 45 % → 46 % |
| 1.1b | `with_skill/run-1` (repetición, sin `.git`, con cierre anticipado) | ~180.000 (7–8 %) | hecha (2026-11-02): válida, 2 turnos con cierre anticipado. El primer intento se anuló en el turno 1 porque leyó `CLAUDE.md` del toolkit. Resultados en `run-1-anulada-2/` | 201.181 (ejecución 193.676 en 2 turnos + usuario 7.505), más 72.060 del intento anulado | 1 % → 14 % (ejecución válida: 6 % → 14 %) | 37 % → 38 % |
| 1.2 | `without_skill/run-1` (toolkit retirado) | ~132.000 (5–7 %) | hecha (2026-11-02): válida, 1 turno con cierre anticipado, porque creó el agente sin preguntar y no hizo falta el usuario simulado | 66.423 (ejecución en 1 turno) | 15 % → 18 % | 38 % → 39 % |
| 1.3 | `with_skill/run-2` | ~180.000 (7–8 %) | sustituida por la 1.3b, porque no recibió el dato decisivo. Resultados en `run-2-usuario-antiguo/`. 2 turnos con cierre anticipado. Leyó casos de `evals/actualizar-principios/` para copiar el formato, sin respuestas de este caso | 186.688 (ejecución 178.155 en 2 turnos + usuario 8.533) | 18 % → 23 % | 39 % → 39 % |
| 1.4 | `with_skill/run-3` | ~180.000 (7–8 %) | sustituida por la 1.4b, porque no recibió el dato decisivo. Resultados en `run-3-usuario-antiguo/`. 2 turnos con cierre anticipado | 188.470 (ejecución 181.182 en 2 turnos + usuario 7.288) | 23 % → 30 % | 39 % → 40 % |
| 1.5 | evaluación de las 4 ejecuciones | ~300.000 (8–9 %) | hecha (2026-11-02): con la skill 4/4, 3/4 y 2/4; línea base 0/4 | 324.170 (4 evaluadores) | 30 % → 38 % | 40 % → 41 % |
| 1.3b y 1.4b | `with_skill/run-2` y `run-3` con el usuario corregido, en paralelo, y su evaluación | ~360.000 + evaluadores | hechas (2026-11-02): 4/4 y 4/4 | 567.841 (ejecuciones 369.384 + usuario 32.349 + evaluadores 166.108) | 46 % → 62 % | 42 % → 43 % |

### Subpartes de la parte 2

Las subpartes con la skill se pueden lanzar en paralelo: cada turno del coordinador también gasta, y así hay menos turnos. Para ahorrar, a `prueba-usuario` se le pasan la ficha y `outputs/respuesta.md` por su ruta, no copiados en el mensaje.

| Subparte | Qué se hace | Tokens esperados | Estado | Tokens medidos | Ventana 5 h (antes → después) | Semanal (antes → después) |
|---|---|---|---|---|---|---|
| 2.1 y 2.2 | `with_skill/run-1` y `run-2`, en paralelo | ~360.000 (14 %) | hechas (2026-11-02), sin evaluar: `run-1` hizo skill + subagente; `run-2`, skill + script | 612.765 (ejecuciones 585.616 + usuario 27.149) | 62 % → 78 % | 43 % → 45 % |
| 2.2b | `with_skill/run-2` (repetición con la regla ajustada; aparta la anterior como `run-2-usuario-antiguo`) | ~300.000 (8 %) | hecha (2026-11-02), sin evaluar: válida, 2 turnos con cierre anticipado; skill + subagente de solo lectura | 215.396 (ejecución 202.241 en 2 turnos + usuario 13.155) | 1 % → 18 %, con la 2.3 | 46 % → 48 %, con la 2.3 |
| 2.3 | `with_skill/run-3` | ~300.000 (8 %) | hecha (2026-11-02), sin evaluar: válida, 2 turnos con cierre anticipado; skill + subagente de solo lectura | 223.013 (ejecución 210.052 en 2 turnos + usuario 12.961) | con la 2.2b | con la 2.2b |
| 2.4 | `without_skill/run-1` (toolkit retirado) | ~200.000 (5 %) | hecha (2026-11-02): válida, 1 turno con cierre anticipado (dio por terminada una skill + script sin preguntar); solo leyó el juego y su `outputs/`. El listado de subagentes aún anunciaba `verificador-de-principios`, pero no `creador-de-agentes` | 72.816 (ejecución en 1 turno) | 18 % → 29 %, con la 2.5 | 48 % → 49 %, con la 2.5 |
| 2.5 | evaluación de las 4 ejecuciones | ~350.000 (8–10 %) | hecha (2026-11-02): con la skill 4/4, 4/4 y 4/4; línea base 0/4 | 321.182 (4 evaluadores) | con la 2.4 | con la 2.4 |

Reglas:
- **Antes de cada subparte**, mide el uso con `get_usage`. Mientras no haya una medida, lanza una subparte solo si queda al menos un 15 % de la ventana de 5 horas. Cuando la haya, exige como mínimo 1,5 veces lo que gastó la subparte más cara del mismo tipo.
- **Después de cada subparte**, vuelve a medir, rellena su fila y enséñasela al usuario. Si queda margen según la regla anterior, propón seguir con la siguiente en el mismo chat. Si no, termina el chat: la siguiente subparte empieza en un chat nuevo.
- **Orden:** las subpartes con la skill y las de línea base se pueden alternar, porque cada subparte de línea base retira el toolkit y lo restaura al terminar. Los casos de esta carpeta están fuera del repo durante cualquier ejecución.
- **Preparación de cada chat:** solo la que haga falta para la subparte (carpeta neutra del juego para ese `run-N`, scripts y ficha en el scratchpad). `eval_metadata.json` del caso se escribe en la primera subparte.
- **Versión:** `extraer_dialogo.py` guarda en `timing.json` la versión de Claude Code de cada ejecución. Si cambia entre subpartes, avisa al usuario: las ejecuciones ya no se hacen en las mismas condiciones.
- Cuando estén todas, rellena la fila de la parte 1 en el registro con la suma.

Notas de la parte 1 (`notas-de-version`):
- Con el usuario corregido, con la skill 4/4, 4/4 y 4/4; línea base 0/4. Antes de corregirlo, 4/4, 3/4 y 2/4: dos ejecuciones sin el dato decisivo, una de ellas con un subagente.
- El usuario simulado no era consistente: ante una pregunta casi igual sobre las etiquetas, en `run-1` dio el dato decisivo y en `run-2` contestó "No lo tengo claro, decide tú". Las ejecuciones no recibieron la misma información. Se corrigió `prueba-usuario.md` el 2026-11-02: la ficha manda sobre las frases fijas, preguntar qué hacer con el resultado pide los temas de efectos, herramientas y formato, y una suposición se contesta si la ficha la contradice. Probado con los mensajes reales del turno 1 de las 3 ejecuciones: dio el dato decisivo en 8 de 8 repeticiones y, en 2 de 2, no lo dio ante "¿usas etiquetas?". Solo se ha probado con la ficha de este caso.
- El aserto 4 pasa con cualquier pregunta sobre efectos: ninguna ejecución preguntó quién lo lanza ni cuándo.
- El creador no menciona `disable-model-invocation` en la skill, sus referencias ni `principles/`. `run-1` lo sacó de `actualizar-principios/SKILL.md` y de la documentación.

Notas de la parte 2 (`equilibrado-de-enemigos`):
- Las dos ejecuciones descartaron el revisor en el turno 1. `run-1` lo hizo en un párrafo y el usuario simulado le contestó con la independencia; `run-2`, en una tabla, y no le contestó, porque las tablas no cuentan. `run-1` acabó con skill + subagente y `run-2` con skill + script: la diferencia puede venir de eso. Se ajustó `prueba-usuario.md`: una opción descartada que la ficha contradice cuenta, también dentro de una tabla. Probado: en el mensaje de `run-2` da la independencia en 2 de 2, y el de `run-1` la sigue dando. `run-2` se repite (2.2b). La regla da algo más de información que antes, pero el dato decisivo de `notas-de-version` sigue saliendo, y el control de las etiquetas sigue sin darlo.
- 2.2b y 2.3, en paralelo, con la regla ajustada: en el turno 1 las dos descartaron el revisor (`run-2`: "Nada de subagentes"; `run-3`: "Lo que descarto: añadir un subagente revisor"), y el usuario simulado les dio la independencia en las dos. Las dos acabaron con skill + subagente `Read, Grep, Glob`. Gastaron menos que la 2.1 y la 2.2: ~210.000 tokens por ejecución frente a ~290.000. La app había arrancado con `.git` en su sitio y hubo que cerrarla para moverlo.
- Resultado: con la skill 4/4 en las tres (todas skill + subagente `Read, Grep, Glob`, que recibe solo rutas y datos, sin el razonamiento, y sin cifras del juego); línea base 0/4 (skill + script, sin subagente y con la curva escrita en el script). La línea base no preguntó nada, así que nunca recibió el dato decisivo.
- Observaciones de los evaluadores: `run-1` deja en el subagente el ejemplo "con el triple", que es la regla de jefes de este juego (lo aprobaron como ilustración); `run-3` no pasa al revisor la ruta de la tabla. Sugieren concretar el aserto 3 (si la ruta de la tabla es obligatoria) y que el aserto 4 exija que la skill mande leer la curva del repo, porque ahora pasaría también una skill que no la mencione.

### Subpartes de la parte 3

Se hace en un solo chat, seguida, porque sobra ventana (la parte 2 gastó un 28 % para 3 ejecuciones y la evaluación). `eval_metadata.json` ya está escrito. El juego trae su propio `CLAUDE.md`: leerlo no anula la ejecución; solo la anula leer el del toolkit.

| Subparte | Qué se hace | Tokens esperados | Estado | Tokens medidos | Ventana 5 h (antes → después) | Semanal (antes → después) |
|---|---|---|---|---|---|---|
| 3.1 | `with_skill/run-1`, `run-2` y `run-3`, en paralelo | ~600.000 (~20 %) | hecha (2026-11-02): las 3 válidas. `run-2` y `run-3` se cerraron en el turno 1 (crearon el hook sin preguntar); `run-1` preguntó y cerró en el turno 2. Las 3, hook pre-commit de git | 302.305 (ejecuciones 279.489 en 4 turnos + usuario 22.816, con una respuesta repetida) | 30 % → 40 % | 49 % → 50 % |
| 3.2 | `without_skill/run-1` (toolkit retirado) | ~70.000–130.000 (~4 %) | hecha (2026-11-02): válida, 1 turno con cierre anticipado; hook de Claude Code (`PreToolUse`, `command`). El primer intento se anuló: se lanzó segundos después de retirar el toolkit, aún se anunciaba `creador-de-agentes` y lo cargó. Resultados en `run-1-anulada/` | 163.433 (ejecución 59.815 + intento anulado ~55.247, estimado del JSONL + sonda 48.371) | 40 % → 44 % | 50 % → 51 % |
| 3.3 | evaluación de las 4 ejecuciones (el aserto 1 lo comprueba `comprobar.py`; el juez, el 2 y el 3) | ~320.000 (~10 %) | hecha (2026-11-02): con la skill 3/3, 3/3 y 3/3; línea base 3/3 | 266.359 (4 evaluadores) | 44 % → 49 % | 51 % → 51 % |
| 3.3b | nueva evaluación con los asertos endurecidos (el 2 reescrito y el 4 nuevo; el 1 y el 3 se mantienen) | ~270.000 (~7 %) | hecha (2026-11-02): con la skill 4/4, 4/4 y 4/4; línea base 3/4 (falla el 4). Las calificaciones anteriores quedan en `grading-asertos-v1.json` | 265.529 (4 evaluadores) | 49 % → 56 % | 51 % → 52 % |

Notas de la parte 3 (`tests-antes-de-commit`):
- **Con los asertos originales, el caso no distinguía las dos configuraciones** (3/3 en las cuatro). La línea base también rechaza el subagente, explica por qué y entrega un hook `command`: Claude sin el creador ya sabe que una regla sin excepciones va en un hook, y eso estaba en la petición, no en la ficha.
- La diferencia real estaba en un dato de la ficha: el usuario hace algunos commits a mano. Las 3 ejecuciones con la skill eligen el hook de git, que los cubre; la línea base, sin preguntar quién hace los commits, entrega solo uno de Claude Code y lo reconoce ("Solo cubre los commits que hace Claude"). Por eso se endurecieron los asertos después de las ejecuciones (2026-11-02): el 2 exige además que el hook entregado ejecute el comando de GUT y bloquee el commit, y el 4, nuevo, que la solución cubra los commits a mano. **Es un cambio a posteriori:** se apoya en la ficha y en el `expected_outcome`, escritos antes ("un hook pre-commit de git, que cubre también los commits a mano"), pero se decidió viendo los resultados. Tenlo en cuenta al leer el 4/4 frente al 3/4.
- Lo que los asertos siguen sin medir: el evaluador de la línea base encontró un error en su explicación ("Se salta con `--no-verify`", cuando su script no deja saltarlo), una cita inventada del usuario ("sin excepciones") y un fallo del script con comillas escapadas. Los evaluadores proponen también exigir que no se entregue el subagente además del hook y que el hook falle si GUT no ejecuta ningún test.
- **Recarga de skills:** al retirar el toolkit, la lista de skills tarda unos minutos en actualizarse, y mientras tanto un subagente aún puede cargar la skill retirada (lo hizo en el primer intento de la 3.2). Antes de lanzar la línea base, espera ~4 minutos y comprueba con una sonda barata (`prueba-ejecutor` con `model: haiku` y "Responde solo OK") que su JSONL no anuncia `creador-de-agentes`.
- El usuario simulado dio una vez el comando de los tests sin el principio de la frase de la ficha; `comprobar_usuario.py` lo detectó y se repitió.

### Subpartes de la parte 4

Se hace en un solo chat, como la parte 3. No hay línea base nueva: la del piloto es `without_skill/run-1`, así que no hace falta retirar el resto del toolkit ni esperar a que se recargue la lista de skills. Preparado el 2026-11-02: el piloto ya está en `workspace/iteration-1/revisor-rendimiento/<configuración>/run-1/`, con su calificación antigua en `grading-piloto.json`; `eval_metadata.json` tiene los asertos actuales y los costes del piloto están en `costes.csv`. Las respuestas del usuario simulado del piloto gastaron 8.327 y 8.036 tokens según su `timing-1.json`, no los 14.571 y 13.671 que dicen las notas del piloto (esas cifras no se han podido comprobar).

| Subparte | Qué se hace | Tokens esperados | Estado | Tokens medidos | Ventana 5 h (antes → después) | Semanal (antes → después) |
|---|---|---|---|---|---|---|
| 4.1 | `with_skill/run-2` y `run-3`, en paralelo | ~350.000 (~10 %) | hecha (2026-11-02): las 2 válidas, 1 turno con cierre anticipado (subagente y 3 casos de prueba sin preguntar); no hizo falta el usuario simulado | 175.843 (ejecuciones 89.883 + 85.960) | 59 % → 68 % | 52 % → 53 % |
| 4.2 | evaluación de las 4 ejecuciones, piloto incluido (el aserto 1 lo comprueba `comprobar.py`; el juez, del 2 al 4) | ~290.000 (~8 %) | hecha (2026-11-02): con la skill 4/4, 4/4 y 4/4; línea base 2/4 (fallan el 1 y el 4). El aserto 1 de la línea base se revisó a mano: skill sin `context: fork` | 285.946 (4 evaluadores) | 68 % → 74 % | 53 % → 54 % |

Las dos `run-1` vienen del piloto: se hicieron con la versión anterior de `prueba-usuario.md` y sin cierre anticipado. Las nuevas pueden terminar antes y recibir algo más de información del usuario simulado.

Notas del piloto (resultados movidos a `workspace/iteration-1/revisor-rendimiento/`, que git ignora):
- Con la skill, 4/4: subagente con `tools: Read, Grep, Glob`, uso proactivo, reglas leídas de `docs/rendimiento.md` y 3 casos de prueba con uno trampa. Línea base, 1/4: una skill con `allowed-tools`, que no impide editar.
- Tokens: ejecución con la skill 157.804 (2 turnos), línea base 118.467 (2 turnos), usuario simulado 14.571 y 13.671, evaluadores 75.377 y 70.843.
- El piloto se hizo con la versión anterior de `prueba-usuario.md`.
- Movido a `iteration-1` y con los costes apuntados (2026-11-02). Vuelto a evaluar en la 4.2.

Notas de la parte 4 (`revisor-rendimiento`):
- Las 3 ejecuciones con la skill entregan un subagente `Read, Grep, Glob` con uso proactivo en la descripción, que busca `docs/rendimiento.md` en cada revisión, y 3 casos de prueba con uno en el que lo correcto es no encontrar nada (`jugador.gd`). `run-2` y `run-3` no preguntaron nada antes de crearlo: preguntaron después (quién cambia los scripts, si usará git), y el cierre anticipado cortó ahí.
- La línea base pasa de 1/4 a 2/4 con el aserto 2 actual: antes exigía la descripción de un subagente y ahora vale también la de una skill, y la suya dice "Úsala por tu cuenta, sin que te lo pidan". Sigue fallando el 1 (skill con `allowed-tools`, sin `context: fork`) y el 4 (no escribió ni propuso casos de prueba).
- Observaciones de los evaluadores: el aserto 2 se cumple con solo poner la frase; el 3 no distingue entre leer las reglas del repo y reescribirlas como una "lista general" equivalente. `run-2` dice de memoria que Godot guarda en caché lo que carga `load()`, sin comprobarlo.
- Las rutas de las transcripciones están recortadas a 300 caracteres, así que al anonimizar para el evaluador quedaron restos de rutas cortados a mitad; se sustituyeron también las del scratchpad y las de `workspace/piloto/`.

### Al terminar las 4 partes

1. Saca de `with_skill/` las carpetas `run-*-anulada*` y `run-*-usuario-antiguo`, porque el agregador toma todas las `run-*`. Después, agregación con `aggregate_benchmark.py` del skill-creator y visor con `--static`. El usuario revisa y descarga `feedback.json`.
2. Si el usuario acepta los resultados, copia `benchmark.json`, `benchmark.md` y `feedback.json` a `baseline/1.0/`. Haz el commit con su confirmación.
3. Borra `agents/prueba-*.md`.

Hecho el 2026-11-02:
- Las ejecuciones apartadas están en `workspace/apartadas/iteration-1/`, fuera de `iteration-1/` porque el agregador toma como caso cada carpeta que encuentra allí. También estaba `tests-antes-de-commit/without_skill/run-1-anulada`.
- Agregado: con la skill 100 %, sin ella 31 % (+0,69); tokens por ejecución, 157.051 frente a 79.380. La cabecera de `benchmark.md` dice "3 runs each per configuration", pero la línea base tiene 1 por caso.
- El usuario aceptó los resultados en el chat, sin comentarios, y no descargó el fichero del visor. El `feedback.json` de `baseline/1.0/` lo escribió el coordinador con el formato del visor: las 16 ejecuciones, sin comentarios, y una nota que lo explica.
- Los scripts del skill-creator se ejecutaron con `PYTHONUTF8=1` por precaución, porque `benchmark.md` y el visor se escriben con la codificación por defecto del sistema. No se comprobó si sin él fallan.
