# Lecciones aprendidas

Cada fallo de un agente se apunta aquí y se clasifica:
- **Específico:** afecta a un agente concreto → se corrige en ese agente.
- **General:** afecta a cómo se diseñan los agentes → se corrige en el creador o en `principles/`.

Cada fallo nuevo se convierte también en un caso de prueba en `evals/`. De vez en cuando se podan las lecciones que ya no aportan.

## Plantilla

```
### AAAA-MM-DD · agente · título corto
- Qué pasó:
- Por qué:
- Tipo: específico | general
- Cambio aplicado (commit):
- Caso de prueba añadido:
```

## Lecciones

### 2026-11-01 · procedimiento de pruebas · La línea base leyó la definición del agente
- **Qué pasó:** en las 3 ejecuciones de línea base del verificador-de-principios, el subagente general-purpose buscó `**/verificador*`, encontró `agents/verificador-de-principios.md` y siguió sus instrucciones. El Δ salió 0,00 y no medía nada.
- **Por qué:** al principio parecía que la culpa era de la ruta del fichero, que contenía el nombre del agente. Con los ficheros en una ruta neutra volvió a pasar. La causa real es que mientras el agente está instalado, la lista de agentes y skills disponibles lo anuncia a cualquier subagente, y la línea base lo busca y lo lee.
- **Tipo:** general. Afecta a cómo se prueba cualquier agente o skill del repo.
- **Cambio aplicado (commit):** el de la iteración 2 de esta fecha. Las líneas base se lanzan después de las ejecuciones con el agente y con el agente y sus skills retirados, igual que `claude plugin eval` sin el plugin. Así quedó limpia la iteración 2.
- **Caso de prueba añadido:** no aplica, porque el fallo es del procedimiento.

### 2026-11-01 · casos de prueba · La respuesta esperada era imprecisa
- **Qué pasó:** dos casos daban por cierto que "si se omite `tools`, el subagente hereda todas las herramientas". El verificador lo marcó como "matizar", y tenía razón: hereda las disponibles para subagentes. El caso falló por culpa de la prueba, no del agente. El mismo error estaba en el principio P13 real.
- **Por qué:** la respuesta esperada se escribió de memoria, sin comprobarla contra la fuente.
- **Tipo:** general. Las respuestas esperadas de un caso se comprueban contra la fuente antes de usarlas.
- **Cambio aplicado (commit):** el de la iteración 2 de esta fecha. Se corrigieron los ficheros de prueba y P13, y `pruebas-de-subagentes.md` pide comprobar las respuestas esperadas.
- **Caso de prueba añadido:** no aplica.

### 2026-11-01 · actualizar-principios · Terminó esperando una consulta asíncrona
- **Qué pasó:** en la prueba, la skill le mandó al verificador una segunda consulta con SendMessage y terminó su turno con "Espero a que el verificador termine…", sin presentar la propuesta.
- **Por qué:** probablemente es un efecto de la prueba. Dentro de un subagente nadie reanuda el turno cuando llega la respuesta, cosa que sí pasaría en una sesión real.
- **Tipo:** específico. Hay que vigilarlo. Si vuelve a pasar en una sesión real, la skill debe esperar las consultas al verificador antes de terminar.
- **Cambio aplicado (commit):** ninguno todavía.
- **Caso de prueba añadido:** `evals/actualizar-principios/propone-sin-aplicar` ya lo detecta (aserto 3).

### 2026-11-01 · procedimiento de pruebas · Los agentes nuevos tardaron minutos en cargarse
- **Qué pasó:** en el piloto de la fase 3 se copiaron `prueba-ejecutor.md` y `prueba-usuario.md` a `agents/` a mitad de sesión. La herramienta Agent respondió dos veces que no existían, y aparecieron varios minutos después. La documentación de subagentes dice que Claude Code vigila `~/.claude/agents/` y los carga "within a few seconds".
- **Por qué:** no se sabe. Puede ser la junction o la app de escritorio; no se ha podido comprobar.
- **Tipo:** general. Afecta a cualquier prueba que necesite un agente nuevo.
- **Cambio aplicado (commit):** el de esta fecha que cierra el piloto. `evals/creador-de-agentes/README.md` pide copiar los agentes al empezar la sesión y no lanzar nada hasta que aparezcan.
- **Caso de prueba añadido:** no aplica, porque el fallo es del procedimiento.

### 2026-11-01 · procedimiento de pruebas · Al reanudar un subagente, su transcripción no queda donde se esperaba
- **Qué pasó:** después de reanudar con SendMessage una ejecución del piloto, había dos ficheros `agent-<id>.jsonl`: el completo, en la carpeta de esta sesión, y una copia del primer turno en la carpeta de otra sesión. `extraer_dialogo.py` leía los dos y duplicaba el primer turno. Además, el contenido de una skill cargada llega como si fuera un mensaje del usuario, y lo que se envía con SendMessage llega con el prefijo "The coordinator sent a message while you were working:".
- **Por qué:** es cómo guarda Claude Code las transcripciones de los subagentes reanudados. No está documentado; se vio al revisar los ficheros.
- **Tipo:** general. Afecta a cualquier prueba de varios turnos.
- **Cambio aplicado (commit):** el de esta fecha que cierra el piloto. `extraer_dialogo.py` usa el fichero más grande, descarta los mensajes que vienen de una herramienta (`sourceToolUseID`) y quita el prefijo.
- **Caso de prueba añadido:** no aplica, porque el fallo es del procedimiento.
