---
name: actualizar-principios
description: Revisa los principios de diseño de agentes del toolkit (principles/principios.md) contra las fuentes oficiales de Anthropic y propone cambios (confirmar, matizar, retirar o añadir principios) para que el usuario los apruebe. Se lanza a mano cada pocos meses, o cuando sale un modelo o una función nueva de Claude Code.
disable-model-invocation: true
argument-hint: "[verificar | novedades | ambos]"
---

# Actualizar principios

Mantiene al día `principles/principios.md`. La lectura de las fuentes la hace el subagente **verificador-de-principios**, por dos motivos:
- empieza con contexto limpio, así que no juzga principios que se escribieron en esta misma conversación (P18, P24);
- las páginas de documentación son enormes y no llenan esta conversación.

Esta skill prepara el encargo, revisa el informe, propone el diff y lo aplica solo con la aprobación del usuario.

## 1. Prepara el encargo

1. **Localiza el repo.** Obtén la ruta real del directorio base de esta skill con `realpath` y sube dos niveles. No uses `..` sobre la ruta de `~/.claude`: es una junction y acabarías en `~/.claude`.
2. **Modo.** Es el argumento: `verificar`, `novedades` o `ambos`. Si no hay argumento, usa `ambos`.
3. **Fecha de referencia.** Es la fecha más reciente que aparezca en `principles/principios.md`.

## 2. Delega en el verificador

Lanza el subagente `verificador-de-principios`. No ve esta conversación, así que el mensaje de delegación debe incluir:
- la ruta absoluta y real de `principles/principios.md`;
- el modo;
- la fecha de referencia;
- si el usuario ha aportado una pista (algo que ha leído y quiere comprobar), la pista tal cual, con su procedencia.

Si el tipo de agente no está disponible, pide al usuario que abra una sesión nueva y para. No hagas la verificación tú en esta conversación: perderías la independencia que justifica el subagente.

## 3. Revisa el informe

- Si un veredicto no da URL y sección, trátalo como "sin poder comprobar".
- Si un veredicto te parece dudoso, señálalo al usuario con el motivo, pero no lo cambies tú.

## 4. Propón los cambios

Presenta al usuario un resumen (cuántos principios confirmados, cuántos a matizar, cuántos sin respaldo, cuántos contradichos y cuántas novedades) y el diff propuesto para `principles/principios.md`:

- **confirmado:** actualiza la fecha y añade la sección a la línea "Fuente", por ejemplo `[SK] § Frontmatter reference`. Así la próxima verificación es más rápida.
- **matizar:** el texto nuevo que propone el verificador.
- **sin respaldo o contradicho:** propón reescribirlo con la fuente correcta, si el verificador la encontró, o retirarlo.
- **novedad:** un principio nuevo con el siguiente número libre.

Los números de los principios no se reutilizan nunca, porque `LEARNINGS.md` y los diffs antiguos los citan. Un principio retirado se queda en el fichero así: `**P07 · Retirado (AAAA-MM-DD).** Motivo y fuente.`

Busca con grep el ID de cada principio que cambie o se retire en `skills/` y `agents/`, y dile al usuario qué agentes lo citan: puede que haya que revisarlos.

## 5. Aplica lo aprobado

El usuario puede aprobarlo todo, una parte o nada. Aplica solo lo aprobado y después pregúntale si hace commit, con un mensaje como `Principios: revisión AAAA-MM-DD`.
