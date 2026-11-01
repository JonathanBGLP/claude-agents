---
name: creador-de-agentes
description: Diseña, prueba y mejora agentes de Claude Code (skills, subagentes o una combinación de ambos) aplicando principios con fuente y las lecciones de LEARNINGS.md. Úsala cuando el usuario quiera crear un agente, una skill o un subagente; decidir qué formato le conviene a una idea; mejorar, probar o comparar versiones de uno que ya existe; o apuntar un fallo de un agente. Úsala aunque no diga "skill" ni "subagente", por ejemplo si dice "quiero que Claude me ayude siempre con X".
metadata:
  version: "1.0"
---

# Creador de agentes

Diseña agentes para el repo del toolkit y los prueba antes de darlos por buenos. Para redactar y probar skills se apoya en la skill oficial **skill-creator** y no la duplica. Esta skill añade cuatro cosas:
- elegir el formato;
- aplicar los principios;
- probar subagentes;
- registrar las lecciones aprendidas.

## 0. Prepara el contexto

1. **Localiza el repo.** Obtén la ruta real del directorio base de esta skill con `realpath` (o `(Get-Item <ruta>).Target` en PowerShell) y sube dos niveles. Ahí están `skills/`, `agents/`, `principles/`, `evals/` y `LEARNINGS.md`. Tiene que ser la ruta real porque `~/.claude/skills` es una junction al repo: si aplicas `..` a la ruta de `~/.claude`, acabas en `~/.claude` y no en el repo.
2. **Lee** `principles/principios.md` y las lecciones de tipo **general** de `LEARNINGS.md`. Si una lección contradice un principio, la lección es más reciente: síguela y dilo.

## 1. Entiende qué quiere el usuario

Si la conversación ya muestra el flujo de trabajo que se quiere capturar, extrae de ahí las respuestas y pide al usuario solo lo que falte. Además de lo que pregunta el skill-creator (qué debe hacer el agente, cuándo debe activarse y qué formato de salida se espera), averigua lo que decide el formato:

- ¿Necesita conversar con el usuario mientras trabaja?
- ¿Debe juzgar algo con independencia de quien lo hizo, o empezar sin el contexto de la conversación?
- ¿Genera mucha salida intermedia que no interesa en la conversación principal?
- ¿Qué herramientas necesita de verdad? ¿Debe poder modificar ficheros?
- ¿Quién lo lanzará: el usuario, Claude por su cuenta u otra skill?
- ¿Qué parte es genérica (el agente) y qué parte depende de cada proyecto? Lo que depende del proyecto son datos y va en el repo de ese proyecto, no en el agente.

Haz pocas preguntas cada vez. Si las opciones están claras, ofrécelas para elegir.

## 2. Elige el formato

Primero comprueba si hace falta un agente (P17). Si basta una línea en `CLAUDE.md` o un prompt suelto, dilo.

| Si el trabajo… | Formato |
|---|---|
| necesita preguntar o conversar con el usuario | **skill** (P16) |
| es un procedimiento o un conocimiento que se reutiliza dentro de la conversación | **skill** |
| debe empezar con contexto limpio, evaluar el trabajo de otro, restringir herramientas o no llenar la conversación de salida intermedia | **subagente** |
| necesita ambas cosas, por ejemplo proponer con el usuario y luego revisar con independencia | **combinación**: la skill conversa y delega en el subagente |

Hay una opción intermedia: una skill con `context: fork` (y `agent:`) se ejecuta en un subagente, pero se lanza como una skill.

Presenta tu recomendación con sus puntos fuertes y débiles. La decisión es del usuario.

## 3. Redacta

- **Skill:** carga la skill skill-creator. Puede aparecer como `anthropic-skills:skill-creator` o `skill-creator:skill-creator`. Si no está, pide al usuario que la instale con `/plugin install skill-creator@claude-plugins-official`. Sigue sus apartados "Write the SKILL.md" y "Skill Writing Guide". La skill va en `skills/<nombre>/`.
- **Subagente:** `agents/<nombre>.md`.
  - Frontmatter: `name`, `description` (P14) y `tools` con lo mínimo imprescindible (P13). Añade `model` u otros campos solo si hay un motivo.
  - Cuerpo: la perspectiva en una frase (P04); qué recibe; qué hace; qué devuelve, con el formato de la respuesta final, que debe ser completa por sí sola (P15); y qué hacer cuando falta información (P06).
- **Combinación:** las dos piezas. La skill indica cuándo delegar y qué pasarle al subagente, porque el subagente no ve la conversación.

Antes de enseñar el borrador, repásalo contra los principios y corrige lo que no cumpla. Al presentarlo, di qué principios no has aplicado a propósito y por qué.

## 4. Prueba

Antes de dar por bueno un agente, hay que probarlo (P19).

- **Casos:** en `evals/<nombre>/<caso>/`, con el formato de casos del skill-creator (sección "Test cases" de su `references/schemas.md`).
- **Espacio de trabajo:** `evals/<nombre>/workspace/`, que git ignora. No va junto a la skill, como propone el skill-creator, porque Claude Code carga lo que hay en `skills/`.
- **Skill:** sigue el ciclo "Running and evaluating test cases" del skill-creator, con esas dos ubicaciones.
- **Subagente:** lee [references/pruebas-de-subagentes.md](references/pruebas-de-subagentes.md).
- **Optimizar la descripción o medir la delegación:** necesita `claude -p` con sesión iniciada. Compruébalo antes. Si no funciona, díselo al usuario y omite este paso, sin sustituirlo por otra cosa.
- **Línea base:** cuando el usuario acepte una versión, copia `benchmark.json`, `benchmark.md` y `feedback.json` de esa iteración a `evals/<nombre>/baseline/<versión>/`. Las versiones futuras se comparan con ella.

No hace falta empaquetar como `.skill`: el repo ya está enlazado con `~/.claude`.

## 5. Mejora y decide

- **Quién decide.** Si una versión es mejor que otra lo deciden las pruebas, el comparador ciego y el usuario (P24). Tú presentas los datos y das tu opinión, pero no das por mejor tu propia versión.
- **Cómo se aplica un cambio.** Antes de modificar un agente que ya existe, enseña el diff y espera a que el usuario lo apruebe. Después, haz commit.
- **Línea base al mejorar.** Es la versión anterior. Haz una copia antes de editar.
- **Lecciones.** Cuando una prueba o el usuario detecte un fallo:
  1. Apúntalo en `LEARNINGS.md` con su plantilla.
  2. Clasifícalo:
     - **específico** si es de un agente concreto: se corrige ese agente;
     - **general** si afecta a cómo se diseñan los agentes: propón un cambio en `principles/principios.md` o en esta skill.
  3. Conviértelo en un caso de prueba nuevo.
