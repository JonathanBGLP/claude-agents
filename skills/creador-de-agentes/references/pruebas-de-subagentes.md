# Pruebas de subagentes

El skill-creator solo prueba skills. Este procedimiento adapta su ciclo a los subagentes y reutiliza sus piezas sin modificarlas: el formato de los casos, `agents/grader.md`, `agents/comparator.md`, `agents/analyzer.md`, `scripts/aggregate_benchmark.py` y `eval-viewer/generate_review.py`. Todas esas rutas son relativas al directorio base del skill-creator.

En un subagente hay dos cosas que probar, y se prueban por separado:

1. **Calidad del trabajo:** cuando se le delega una tarea, ¿la hace mejor que Claude sin él? Es lo principal. Se puede probar dentro de la sesión.
2. **Delegación:** ante peticiones realistas, ¿Claude decide usarlo? Equivale a optimizar la descripción de una skill. Necesita sesiones aisladas, así que solo se puede con la CLI (ver el final). Si el subagente siempre se invoca de forma explícita (con @-mención, o lo llama una skill), esta parte importa poco.

## 1. Casos de prueba

Usa el mismo formato que el skill-creator: lee la sección "Test cases" de su `references/schemas.md`. Cada caso es una carpeta en `evals/<nombre-del-agente>/<caso>/` con `prompt.md`, `case.yaml` y `graders/`.

Lo que cambia respecto a una skill:

- **El prompt es el mensaje de delegación**, no lo que escribe el usuario. Un subagente no ve la conversación: solo recibe lo que Claude le pasa. Escribe el prompt como lo escribiría Claude al delegar, con el contexto que de verdad tendría. Si el caso necesita mucho contexto para funcionar, apúntalo: es una señal de que el agente depende de información que quizá no le llegue.
- **Se evalúa el mensaje final.** Es lo único que vuelve a la conversación principal. Si el agente hizo un buen análisis pero no lo incluyó en su respuesta, el caso falla.
- **Incluye asertos propios de un subagente** cuando apliquen:
  - **Herramientas:** que no modificó ficheros si es de solo lectura. Comprueba también que el frontmatter tiene el campo `tools`: si falta, el agente hereda todas las herramientas.
  - **"No consta":** si le falta información, lo dice en lugar de inventar.
  - **Cita de evidencias:** si su trabajo es revisar, cita el fichero o el fragmento en que se basa.
- **Comprueba la respuesta esperada contra la fuente** antes de usarla. Si se escribe de memoria, el caso puede castigar al agente por acertar (lección del 2026-11-01).
- **Incluye al menos un caso trampa**: un caso en el que lo correcto es no encontrar nada, no actuar o decir que no consta. Sin él, un agente que lo marca todo como problema saldría bien parado.

## 2. Ejecuciones

Espacio de trabajo: `evals/<nombre>/workspace/iteration-N/<caso>/`, con la misma estructura que usa el skill-creator. **Mantén los nombres de carpeta `with_skill/` y `without_skill/`** (o `new_skill/` y `old_skill/`) aunque se trate de un agente: el script de agregación solo calcula la diferencia con esos nombres. En este procedimiento, `with_skill` significa "con el agente".

Lanza en el mismo turno todas las ejecuciones de una misma configuración. A diferencia del skill-creator, las líneas base van después, con el agente retirado (ver abajo):

- **Con el agente:** usa la herramienta Agent con `subagent_type` igual al `name` del agente, y como prompt, el del caso. Así se aplican de verdad su prompt, sus herramientas y su modelo. Si el tipo no aparece entre los agentes disponibles, pide al usuario que abra una sesión nueva. Una imitación con general-purpose no sirve: no respeta las restricciones de herramientas.
- **Línea base de un agente nuevo:** un subagente general-purpose con el mismo prompt y nada más. Mide lo que aporta el agente frente a delegar sin él.
- **Línea base al mejorar un agente:** la versión anterior. Cópiala como `agents/<nombre>-anterior.md`, cambia su `name` a `<nombre>-anterior` y lánzala del mismo modo. Git ignora ese patrón. Bórrala al terminar la iteración.
- **Una línea base que no pueda ver el agente.** Mientras el agente está instalado, la lista de agentes y skills disponibles lo anuncia a cualquier subagente. La línea base lo descubre, lee su definición y la sigue, y entonces ya no mide nada (lección del 2026-11-01: pasó aunque el nombre del agente no aparecía ni en la ruta ni en el prompt). Haz lo mismo que `claude plugin eval` cuando prueba sin el plugin:
  1. Lanza primero las ejecuciones con el agente.
  2. Cuando terminen, mueve fuera del repo el agente y las skills que lo usan (por ejemplo, a `<scratchpad>/retirados/`).
  3. Lanza las líneas base.
  4. Restaura los ficheros y comprueba con `git status` que el repo queda igual que antes.
  - Pasa los ficheros de entrada desde una carpeta neutra fuera del repo (por ejemplo, `<scratchpad>/caso-1/`), no desde `evals/`: ahí están también los evaluadores con la respuesta esperada.
  - Al terminar, comprueba en la transcripción de la línea base que no leyó el agente, la skill ni `evals/`. Si lo hizo, la ejecución no vale: repítela.
- **Repeticiones:** si el caso es importante o los resultados varían, haz 3 ejecuciones por configuración (`run-1/`, `run-2/`, `run-3/`). Una sola ejecución de un agente no determinista dice poco.

Al recibir cada notificación de que una ejecución ha terminado, ejecuta `scripts/extraer_ejecucion.py <agent_id> <run_dir> <total_tokens> <duration_ms>`, con la ruta relativa al directorio base de esta skill. El script guarda la respuesta final en `outputs/respuesta.md`, las llamadas a herramientas en `transcript.md` y los datos de la notificación en `timing.json`. Hazlo en ese momento, porque `total_tokens` y `duration_ms` solo llegan en la notificación. Si el agente creó ficheros, cópialos también a `outputs/`.

## 3. Evaluación y revisión

A partir de aquí, sigue los pasos 4 y 5 de "Running and evaluating test cases" del skill-creator sin cambios: evaluador, agregación, análisis, visor y lectura de `feedback.json`.

- Comprueba con un script (o con un grep en la transcripción) lo que se pueda comprobar así, por ejemplo qué herramientas usó. Deja el juicio del modelo para lo que no se pueda comprobar de otra forma.
- Si un aserto pasa con el agente y sin él, no distingue nada. Señálalo y propón uno mejor.

## 4. Comparación ciega entre versiones

Para decidir si una versión nueva es mejor, usa `agents/comparator.md` con las respuestas de las dos versiones, sin decir cuál es cuál. Después usa `agents/analyzer.md` para entender por qué ganó la que ganó. El comparador es una opinión más: la decisión final es del usuario, a la vista de las pruebas, la comparación y las respuestas.

## 5. Delegación (solo con la CLI)

Hace falta lo siguiente:
- `claude` (v2.1.269 o posterior) con sesión iniciada en el terminal;
- el repo preparado como plugin (con un `.claude-plugin/plugin.json`).

`claude plugin eval` lanza cada caso en una sesión aislada, con el plugin y sin él, 3 veces por defecto. Para medir la delegación, añade al caso un evaluador como este:

```markdown
---
type: tool_used
tool: Agent
input_match: "<nombre-del-agente>"
---
```

Son ejecuciones reales que se cobran. Propónselo al usuario y no las lances sin que te lo confirme. Si no se cumplen los requisitos, dilo y omite esta parte. No la sustituyas por una prueba dentro de la sesión: en la sesión ya se sabe qué agente se quiere probar, así que el resultado no significaría nada.

Fuente: [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals), comprobada el 2026-11-01.
