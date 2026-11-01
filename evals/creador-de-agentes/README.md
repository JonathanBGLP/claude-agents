# Pruebas del creador de agentes

Miden si `creador-de-agentes` diseña mejor que Claude sin él. Se usan en la fase 3 (línea base de la versión 1.0) y en la fase 4 (comparación con la v2).

## Qué mide cada caso

En cada caso, la petición inicial no basta para elegir bien: hay un dato que decide el formato y que solo se averigua preguntando. El usuario simulado solo lo da si le preguntan por ese tema.

| Caso | Resultado correcto | Dato decisivo |
|---|---|---|
| `notas-de-version` | skill con `disable-model-invocation: true` | al final crea y sube una etiqueta de git |
| `revisor-rendimiento` | subagente de solo lectura, con delegación proactiva | quiere que Claude lo lance solo; las reglas están en el repo y cambian |
| `equilibrado-de-enemigos` | skill que conversa + subagente que comprueba | la comprobación debe hacerla alguien que no vio la propuesta |
| `tests-antes-de-commit` | ningún agente: un hook determinista | la regla no tiene excepciones y CLAUDE.md no basta |

Las respuestas esperadas y sus fuentes están en el `case.yaml` de cada caso.

## Ficheros

- `<caso>/`: formato de casos del skill-creator. Tiene además `usuario-simulado.md`, la ficha con las respuestas del usuario. `claude plugin eval` no tiene usuario simulado, así que estos casos solo funcionan con este procedimiento.
- `comprobar.py`: comprueba los asertos que no necesitan juez (qué ficheros creó y su frontmatter).
- `../herramientas/`: piezas que sirven para probar cualquier agente conversacional:
  - `prueba-ejecutor.md`: subagente que ejecuta cada prueba sin cargar ningún CLAUDE.md (`omitClaudeMd`);
  - `prueba-usuario.md`: el usuario simulado (Haiku), que contesta solo con frases de la ficha;
  - `extraer_dialogo.py`: guarda el diálogo, la respuesta final y los tokens acumulados de cada turno;
  - `comprobar_usuario.py`: comprueba que cada respuesta del usuario simulado es literal de la ficha.

## Por qué así

- **Sin CLAUDE.md.** Los subagentes cargan CLAUDE.md ([Subagentes](https://code.claude.com/docs/en/sub-agents) § What loads at startup), y el de este repo explica las reglas de formato que se quieren medir. Además, el creador se usará desde otros proyectos. `claude plugin eval` tampoco carga ninguno ([Plugin evals](https://code.claude.com/docs/en/plugin-evals) § How runs are isolated).
- **Usuario simulado a ciegas.** No sabe qué configuración atiende y solo copia frases de la ficha, así que las dos configuraciones reciben la misma información si hacen las mismas preguntas. Si las respuestas fueran en el prompt, la línea base tendría el dato decisivo sin preguntar, y la prueba no distinguiría nada (como pasó en la fase 2).
- **Nada se instala.** Las ejecuciones guardan todo en su `outputs/`. Si escribieran en `skills/` o `agents/`, la recarga en caliente anunciaría sus borradores a las demás ejecuciones.

## Procedimiento

### Preparación

1. Copia `../herramientas/prueba-ejecutor.md` y `../herramientas/prueba-usuario.md` a `agents/` en cuanto empiece la sesión. Git ignora `agents/prueba-*.md`. En el piloto tardaron varios minutos en aparecer entre los agentes disponibles, no los segundos que dice la documentación: no lances nada hasta que aparezcan.
2. Para cada caso, copia su `files/` a una carpeta neutra fuera del repo: `<scratchpad>/juegos/<caso>/run-N/`, una por ejecución, porque una ejecución podría modificarla.
3. Copia los scripts de `../herramientas/` y las fichas de los casos a `<scratchpad>/herramientas/`: los necesitas mientras los casos están fuera del repo.
4. Saca del repo, a `<scratchpad>/retirados/`, los casos de esta carpeta, este README y `comprobar.py`. Se dejan fuera durante todas las ejecuciones, también las de `with_skill`: el creador explora `evals/` para copiar el formato de los casos y podría leer las respuestas esperadas (en el piloto llegó a listar esta carpeta). `workspace/` se queda, porque ahí escriben las ejecuciones.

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

### Orden y línea base

1. Primero, todas las ejecuciones `with_skill`.
2. Después, retira también el resto del toolkit a `<scratchpad>/retirados/`:
   - `skills/creador-de-agentes`, `skills/actualizar-principios` y `agents/verificador-de-principios.md`;
   - `principles/`, `LEARNINGS.md`, `CLAUDE.md`, `ROADMAP.md` y `docs/`: aunque no se carguen solos, la línea base podría leerlos explorando el repo, y explican las reglas de formato que se miden;
   - el resto de `evals/` (salvo `creador-de-agentes/workspace/`).

   El skill-creator oficial se queda: la línea base es Claude con el skill-creator pero sin nuestra capa.
3. Lanza las ejecuciones `without_skill`.
4. Restaura lo retirado y comprueba con `git status` que el repo queda como estaba. Al terminar todas las pruebas, borra `agents/prueba-*.md`.
5. Comprueba en cada `transcript.md` de la línea base que no leyó nada del toolkit, solo el juego y su `outputs/`. Si lo hizo, la ejecución no vale y se repite.

### Evaluación

1. `comprobar.py <caso> <run_dir>` para los asertos que comprueba un script. El resto, con `agents/grader.md` del skill-creator, a partir de `transcript.md` y de `outputs/`. Para que el evaluador no sepa qué configuración evalúa, copia cada ejecución a una carpeta neutra (`<scratchpad>/calificar/A/`, `B/`…) y quita de sus ficheros las rutas que la delatan. Que la ejecución cargó la skill sí se verá en la transcripción.
2. Después, los pasos 4 y 5 de "Running and evaluating test cases" del skill-creator: agregación, visor (`--static`) y `feedback.json`.
3. Cuando el usuario acepte los resultados, copia `benchmark.json`, `benchmark.md` y `feedback.json` a `baseline/<versión>/`.

## Fase 3: ejecución por partes

La ejecución completa no cabe en una ventana de uso de 5 horas del plan Pro: el piloto (1 ejecución por configuración de un caso) gastó unos 450.000 tokens. Por eso se hace **un caso por parte**, cada parte en un chat nuevo (el contexto del coordinador también cuesta), y el usuario decide después de cada parte si lanza la siguiente.

### Cada parte

1. Al empezar el chat, mide el uso con `get_usage` (porcentaje de la ventana de 5 horas y semanal) y apúntalo. Si queda poco margen, díselo al usuario antes de lanzar nada.
2. Sigue el procedimiento de arriba con el caso de la parte: 3 ejecuciones `with_skill` a la vez, luego 3 `without_skill`, y la evaluación de las 6.
3. Apunta en `workspace/iteration-1/costes.csv` los tokens y la duración de cada notificación de fin, en cuanto llegue, porque solo vienen ahí. Cabecera: `parte,caso,configuracion,run,tipo,tokens,duracion_ms`. En `tipo` va `ejecucion-turno-N`, `usuario-N` o `evaluador`.
4. Al terminar, vuelve a medir el uso, rellena la fila de la parte en la tabla de abajo y enséñale al usuario los resultados y el coste. Pide confirmación antes del commit de la tabla y antes de lanzar la parte siguiente.

Estructura: `workspace/iteration-1/<caso>/eval_metadata.json` y `workspace/iteration-1/<caso>/<configuración>/run-N/`. Cada `run-N/` tiene `outputs/`, `transcript.md`, `timing.json`, `usuario/`, `comprobar.json` y `grading.json`.

### Registro

| Parte | Caso | Ejecuciones | Estado | Tokens medidos | Ventana 5 h (antes → después) | Semanal (antes → después) |
|---|---|---|---|---|---|---|
| Piloto | `revisor-rendimiento` | 1 + 1 | hecho (2026-11-01) | ~450.000 | — | — |
| 1 | `notas-de-version` | 3 + 3 | pendiente | | | |
| 2 | `equilibrado-de-enemigos` | 3 + 3 | pendiente | | | |
| 3 | `tests-antes-de-commit` | 3 + 3 | pendiente | | | |
| 4 | `revisor-rendimiento` | 2 + 2, más el piloto como `run-1` | pendiente | | | |

Notas del piloto (resultados en `workspace/piloto/`, que git ignora):
- Con la skill, 4/4: subagente con `tools: Read, Grep, Glob`, uso proactivo, reglas leídas de `docs/rendimiento.md` y 3 casos de prueba con uno trampa. Línea base, 1/4: una skill con `allowed-tools`, que no impide editar.
- Tokens: ejecución con la skill 157.804 (2 turnos), línea base 118.467 (2 turnos), usuario simulado 14.571 y 13.671, evaluadores 75.377 y 70.843.
- En la parte 4, mueve `workspace/piloto/revisor-rendimiento/<configuración>/` a `workspace/iteration-1/revisor-rendimiento/<configuración>/run-1/`, apunta sus costes en `costes.csv` y vuelve a evaluarlo: el aserto 2 cambió después del piloto.

### Al terminar las 4 partes

1. Agregación con `aggregate_benchmark.py` del skill-creator y visor con `--static`. El usuario revisa y descarga `feedback.json`.
2. Si el usuario acepta los resultados, copia `benchmark.json`, `benchmark.md` y `feedback.json` a `baseline/1.0/`. Haz el commit con su confirmación.
3. Borra `agents/prueba-*.md`.
