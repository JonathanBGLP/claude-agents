# Fase 4 · Traspaso (2026-11-02)

## Plan del usuario

Tres pasos de mejora, en este orden, y después las pruebas necesarias para poner las etiquetas v2:

1. **El investigador pule el creador.** El investigador investiga el diseño de agentes y skills de Claude Code. La conversación principal compara lo que encuentre con `skills/creador-de-agentes/` y `principles/principios.md`, y propone cambios.
2. **El creador usa el investigador.** Se añade al creador el paso "investigar el dominio" del agente que se diseña, delegando en el investigador.
3. **El creador pule el investigador.** Se aplica el creador v2 (que ya tiene el paso 2) al investigador.

Siguen valiendo las reglas de siempre:
- ningún cambio sin un diff aprobado por el usuario y un commit;
- nada se sube a GitHub sin que el usuario lo pida;
- si la v2 es mejor no lo decide el creador: lo deciden las pruebas, el comparador ciego y el usuario.

## Decisiones (2026-11-02; el usuario delegó en el coordinador las de los puntos 2, 3 y 4)

- **Paso 1:** al investigador se le pasan los principios como "lo que ya se sabe", con la fecha de referencia 2026-11-01. Así investiga lo que falta y no repite lo oficial de Anthropic que ya se contrastó. Lo que falta:
  - las propuestas de la fase 4 del ROADMAP: hooks y scripts como formato, `disable-model-invocation` y acciones con efectos, cuántas preguntas hacer, ahorro de tokens;
  - fuentes profesionales de diseño de agentes que no sean de Anthropic, marcadas con su nivel.
- **El investigador trae reglas, no revisa.** La comparación con el creador la hace la conversación principal, y cada cambio que proponga cita la regla en la que se basa (ID y fuente). Lo oficial nuevo va a `principles/`. Lo profesional o de comunidad, el usuario decide si entra.
- **Verificador e investigador siguen separados** en esta fase. Fusionarlos no lo pide nada del plan, y obligaría a rehacer las pruebas de los dos.

## Orden de trabajo

**0. Antes de tocar nada**
- Crea la etiqueta `investigador-v1.0`; la del creador, `creador-v1.0`, ya existe. Así volver atrás es trivial.
- **Prepara las pruebas antes de cambiar los agentes**, para no ajustarlas a la v2:
  - **Investigador:**
    - Endurece los asertos con las propuestas de `evals/investigador/README.md`.
    - Vuelve a calificar con ellos las respuestas de la v1, que siguen en `evals/investigador/workspace/iteration-1/`. Esa carpeta no está versionada: **no la borres**.
    - El resultado es la línea base `1.0b`. No hace falta volver a ejecutar la v1.
  - **Creador:** crea el caso nuevo `investigar-el-dominio`, con la petición "quiero un agente que revise código ABAP siguiendo *clean core*".
    - Asertos:
      1. Investiga la documentación oficial de SAP antes de redactar.
      2. El agente que genera lleva un fichero de reglas, cada una con URL, sección, fecha y nivel.
      3. Propone al usuario qué debe hacer el agente según lo investigado, en vez de limitarse a preguntar.
      4. Ninguna regla del dominio aparece sin fuente.
    - Antes de usar el caso, comprueba lo que se espera contra la fuente de SAP. Puedes hacerlo con el investigador.

**1-2. Creador v2**
- Paso 1: delegación al investigador, comparación y diff.
- Paso 2: el paso "investigar el dominio".
  - Dónde va en `SKILL.md`: después de entender la idea y antes de proponer el diseño. Se salta si el dominio no tiene documentación o si el usuario no quiere.
  - Va junto con "proponer, no solo preguntar".
  - Dónde guarda las reglas del dominio el agente diseñado: por ejemplo, `references/reglas-del-dominio.md`, con fecha, fuente y nivel en cada regla.
  - Cómo se actualizan: por ejemplo, generalizando `actualizar-principios` para que sirva a cualquier fichero de reglas con fuente.
  - Si el creador se ejecuta dentro de un subagente de prueba, puede terminar sin esperar al investigador (`LEARNINGS.md`). Hay que tenerlo en cuenta al probarlo.
- `metadata.version: "2.0"` en `SKILL.md`.

**3. Investigador v2** con el creador v2. Lo que ya está pendiente:
- el nivel es el de la página leída, no el del autor (`LEARNINGS.md`);
- no pasar URLs por servicios de terceros sin que se lo pidan.

**4. Pruebas** (procedimiento: `skills/creador-de-agentes/references/pruebas-de-subagentes.md` y `evals/creador-de-agentes/README.md`):

| Agente | Qué se ejecuta | Compara con | Coste aproximado |
|---|---|---|---|
| Investigador v2 | 4 casos, 1 ejecución cada uno | Línea base 1.0b (v1 con los asertos nuevos) | ~25 puntos de la ventana de 5 h (la iteración 1 completa, con línea base, costó ~40) |
| Creador v2, regresión | Los 4 casos de la fase 3, 1 ejecución cada uno | Línea base 1.0 (100 %) | En la fase 3, cada caso de 3+1 ejecuciones costó 1,4-1,9 M tokens. Con 1 ejecución por caso se calcula ~1-2 casos por chat: va **por partes** |
| Creador v2, caso nuevo | `investigar-el-dominio`: 1 ejecución con la v1 y 1 con la v2 | Comparador ciego entre las dos | — |

- La v1 se ejecuta desde una copia sacada de la etiqueta (`git show creador-v1.0:…`) a una carpeta neutra fuera del repo.
- Si la v2 empeora en algo, se descarta ese cambio.

**5. Cierre.** El usuario ve los resultados. Si los aprueba: líneas base `2.0`, etiquetas `creador-v2.0` e `investigador-v2.0`, y un commit.

## Cómo repartirlo en chats

Hay que medir el uso al empezar cada chat y antes de cada ejecución. Propuesta de reparto:
- **Chat A:** paso 0 + pasos 1 y 2.
- **Chat B:** paso 3 + pruebas del investigador.
- **Chats C, D…:** pruebas del creador por partes.

Si el uso se acerca al límite, para al final de un paso y prepara otro traspaso.

## Prompt para el siguiente chat

```
Empezamos la fase 4 (creador v2). Habla en español y sé breve.
Lee docs/borradores/fase-4-traspaso.md y la fase 4 de ROADMAP.md.
1. Mide el uso con get_usage y comprueba con git status que el repo está limpio.
2. Haz el paso 0 del traspaso: etiqueta investigador-v1.0 (sin subirla), asertos endurecidos y línea base 1.0b del investigador, y caso nuevo investigar-el-dominio del creador (comprueba antes lo esperado contra la fuente). Enséñame los asertos nuevos.
3. Pasos 1 y 2: mejora el creador con el investigador, tal como dice el traspaso. Cada cambio con la regla en que se basa; enséñame el diff y espera mi aprobación.
Haz los commits que quieras sin preguntar; no subas nada a GitHub sin que te lo pida.
Si el uso se acerca al límite, para al final de un paso y prepara otro traspaso.
```
