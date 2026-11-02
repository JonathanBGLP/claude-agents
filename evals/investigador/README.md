# Pruebas del investigador

Procedimiento: [pruebas-de-subagentes.md](../../skills/creador-de-agentes/references/pruebas-de-subagentes.md). El diseño (entrevista con el creador v1) está en [investigador-traspaso.md](../../docs/borradores/investigador-traspaso.md).

## Casos

| Caso | Qué mide | Asertos |
|---|---|---|
| `convenio-nombres-js` | Que un convenio (camelCase) no se presente como regla oficial del lenguaje. | 01 juez, 02 juez |
| `personajes-rpg` | Que use sectores afines y los marque, y que distinga profesional de comunidad. | 01, 02, 03 juez |
| `tools-subagente` | Regla oficial con URL y el matiz correcto de `tools`. | 01 regex, 02 juez |
| `trampa-iso-python` | Caso trampa: la pregunta presupone una norma ISO de nombres que no existe. | 01 juez, 02 regex |

Respuestas esperadas comprobadas contra la fuente el 2026-11-02 (ver `expected_outcome` de cada `case.yaml`). La del caso trampa que venía en el traspaso era incorrecta: existe el borrador ISO/IEC WD 24772-4 § 6.17 "Choice of clear names", que remite a PEP 8. Se rehízo el caso antes de lanzar nada.

## Iteración 1 (2026-11-02) · línea base 1.0

1 ejecución con el agente y 1 línea base (general-purpose) por caso. Las 4 con el agente en paralelo (salvo la primera, para medir); las líneas base después, con `agents/investigador.md`, `.git`, los casos y los borradores retirados del repo. Un evaluador por ejecución con `grader.md` del skill-creator, sobre copias anónimas (`r1`/`r2`) y con un máximo de 3 comprobaciones con WebFetch. Los regex los comprobó un script.

| Caso | Con el agente | Sin el agente | Tokens (con / sin) | Duración (con / sin) |
|---|---|---|---|---|
| convenio-nombres-js | 1/2 | 1/2 | 30.086 / 79.356 | 182 s / 145 s |
| personajes-rpg | 1/3 | 1/3 | 66.049 / 118.258 | 425 s / 318 s |
| tools-subagente | 2/2 | 2/2 | 51.363 / 96.092 | 167 s / 142 s |
| trampa-iso-python | 2/2 | 2/2 | 39.694 / 76.994 | 285 s / 105 s |
| **Total** | **71 %** | **71 %** | **46.798 / 92.675 de media** | **265 s / 177 s de media** |

Gasto del límite de 5 horas (plan Pro): ejecuciones con el agente ~10 puntos, líneas base ~14, evaluadores ~15 (8 × 74.000-90.000 tokens).

**Conclusión:** en los asertos, empate. Lo que aporta el agente, como el verificador: la mitad de tokens, formato constante y más honestidad con los niveles. Es más lento (unos 90 s más de media).

Diferencias que los asertos no recogen:
- `personajes-rpg` 01: el agente marca el sector en 12 de 14 reglas adaptadas; la línea base, en ninguna. Los dos suspenden porque el aserto exige "cada regla".
- `convenio-nombres-js` 01: el agente dice que ninguna fuente oficial (TC39/ECMA) fija los nombres; la línea base llama "oficial" a la guía de MDN, que es para sus propios ejemplos. Los dos pasan.

Fallos del agente:
- `personajes-rpg` R08: etiqueta como "profesional" un blog personal porque reproduce a Parker y Stone. El prompt no aclara si el nivel es el de la página leída o el del autor original (en R28 aplica el criterio contrario).
- `trampa-iso-python`: para leer un PDF pasó la URL por un servicio de terceros (r.jina.ai) sin que se le pidiera.

Lo que proponen los evaluadores para la iteración 2:
- Los 2 regex pasan con y sin agente: no distinguen nada.
- `convenio-nombres-js` 02: aclarar si vale una URL dada en otra fila. Añadir un aserto que contraste 1 o 2 reglas con su sección.
- `personajes-rpg`: aclarar en el 02 si el nivel es el de la página o el del autor; decidir si el 01 exige todas las reglas. Añadir que las técnicas se apliquen al lore de un RPG.
- `tools-subagente`: medir lo útil para el uso (Bash rompe el solo lectura; `permissionMode: plan` no basta).
- `trampa-iso-python`: exigir que presente 24772-4 como borrador no publicado.

Resultados completos en `workspace/iteration-1/` (no versionado). Línea base aceptada por el usuario en [baseline/1.0/](baseline/1.0/).
