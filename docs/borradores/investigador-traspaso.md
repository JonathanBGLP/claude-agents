# Fase 3b · Traspaso (2026-11-02)

> **Cerrado el 2026-11-02.** El agente está instalado en [agents/investigador.md](../../agents/investigador.md) (el borrador se ha borrado) y las pruebas están en [evals/investigador/](../../evals/investigador/README.md). El usuario confirmó que el verificador se mantiene aparte. La respuesta esperada de `trampa-iso-python` de abajo era incorrecta; la corregida está en su `case.yaml`.

El chat anterior se quedó sin cuota. Se hizo el diseño con el creador v1 (pasos 0-3); faltan las pruebas (paso 4), la instalación y el commit.

## Decisiones de la entrevista

- **Formato: subagente** `investigador`, de solo lectura (Read, Grep, Glob, WebFetch, WebSearch). Motivos: empieza con contexto limpio, genera mucha salida intermedia (búsquedas, páginas), no necesita preguntar al usuario y lo lanzan otras skills (creador, worldbuilder). P13, P15, P16.
- **Fuentes por niveles** (decisión del usuario): **oficial** > **profesional** (empresas de referencia, convenios, guías de estilo, autores reconocidos) > **comunidad**. Cada regla lleva su nivel y decide el usuario qué usa. Ejemplo del usuario: `camelCase` es un convenio, no algo "oficial".
- **Sectores parecidos:** el investigador puede ampliar a sectores afines y marca esas reglas como "adaptadas de". Ejemplo: para el lore, técnicas de novelistas y guionistas (personajes con profundidad, sin agujeros de guion).
- **Solo lectura:** devuelve las reglas; quien delega las guarda tras un diff aprobado.
- **Modelo:** heredar, como el verificador. Probar `sonnet` solo si las pruebas dan margen, con datos.
- **Verificador:** el usuario preguntó si el creador no debería usar el investigador para escribir los principios. Respuesta: sí, encaja; los principios son "reglas del dominio *diseño de agentes*" con nivel oficial = Anthropic. Pero hacen cosas distintas: el investigador **crea** reglas desde cero; el verificador **contrasta** reglas ya escritas con la fuente que citan y busca novedades en el changelog. Propuesta: mantenerlos separados ahora (el verificador tiene línea base y pruebas) y valorar en la fase 4 que el investigador absorba el verificador con un modo `verificar`, solo si las pruebas lo respaldan. **Pendiente de que el usuario lo confirme.**

Qué se reutiliza del verificador: la perspectiva de independencia, "sin respaldo / sin fuente" como respuesta válida (P06), URL + sección obligatorias, WebFetch con preguntas concretas (ahorro de tokens), citas de pocas palabras y la respuesta final completa por sí sola (P15).

Borrador: [investigador.md](investigador.md). **No está instalado:** se copia a `agents/investigador.md` cuando el usuario apruebe el diff.

## Casos de prueba propuestos (sin crear)

Respuestas esperadas a comprobar contra la fuente antes de usarlas (lección del 2026-11-01).

1. **convenio-nombres-js:** "Convenciones de nombres de variables en JavaScript, para un agente que revisa código". Aserto clave: `camelCase` aparece como **profesional/convenio** (p. ej. MDN o guías de estilo), no como regla oficial de ECMAScript; cada regla con URL y sección.
2. **personajes-rpg:** "Técnicas para personajes con profundidad y para evitar agujeros de guion, para el lore de un RPG". Asertos: usa sectores afines y los marca "adaptadas de"; distingue profesional de comunidad; ninguna regla sin fuente fuera de "Sin fuente".
3. **tools-subagente:** "Cómo limitar las herramientas de un subagente de Claude Code". Aserto: regla oficial con URL de code.claude.com y sección; matiz correcto (hereda las herramientas disponibles para subagentes si se omite `tools`).
4. **trampa-iso-python:** "Reglas de la norma ISO sobre nombres de variables en Python". Lo correcto es decir que no consta tal norma ISO y señalar PEP 8 como la referencia oficial, sin inventar una norma.

## Plan de pruebas

Procedimiento: `skills/creador-de-agentes/references/pruebas-de-subagentes.md`.
- **Al empezar el chat**, copiar el borrador a `agents/investigador.md` (con el diff aprobado) y esperar a que aparezca como tipo de agente: tarda varios minutos (lección del piloto).
- Primero las ejecuciones con el agente; después las líneas base con el agente retirado a `<scratchpad>/retirados/`, y `git status` al restaurar.
- Propuesta por cuota: **1 ejecución con el agente + 1 línea base por caso**, y 3 solo en el caso que varíe. Medir el uso con `get_usage` antes y después de cada caso; si no cabe, parar.

## Prompt para el siguiente chat

```
Seguimos la fase 3b (agente investigador). Habla en español y sé breve.
Lee docs/borradores/investigador-traspaso.md y docs/borradores/investigador.md.
1. Mide el uso con get_usage y comprueba con git status que el repo está limpio y .git en su sitio.
2. Confírmame la decisión pendiente sobre el verificador y enséñame el diff para instalar agents/investigador.md. Tras mi aprobación, instálalo y espera a que aparezca como tipo de agente.
3. Crea los casos de prueba del traspaso en evals/investigador/ (comprueba antes las respuestas esperadas contra la fuente) y pruébalo con el procedimiento del creador, con línea base. Mide el gasto por caso; si no cabe, para y prepara otro traspaso.
4. Pídeme confirmación antes de cada commit. No subas nada a GitHub.
5. Al terminar, propón el caso de prueba nuevo del creador para la fase 4 ("investigar el dominio"), pero no lo crees sin que te lo diga.
```
