"""Comprueba qué tocó una ejecución de prueba, sobre su transcripción completa.

Uso:
    python revisar_ejecucion.py <agent_id>

transcript.md recorta cada llamada a 300 caracteres, y lo que importa puede quedar detrás del corte
(en la 1.1b, un `ls` de evals/). Por eso se lee el JSONL. Lista cada llamada una vez, con estas marcas:

- PROHIBIDO: la llamada nombra algo que la ejecución no debe leer. Si es una lectura real, no vale.
- GIT: usa un comando que lee historial. Hay que mirar en qué carpeta: el de un repo de prueba que la
  propia ejecución creó no cuenta.
- TOOLKIT: toca el toolkit. Es normal en principles/, LEARNINGS.md y las skills, no en el resto.

Las rutas del scratchpad se acortan a <SP> antes de buscar, porque contienen "agent-toolkit".
"""
import glob
import json
import os
import re
import sys

SCRATCHPAD = re.compile(r"C:/Users/[^\"\s]*?/scratchpad", re.I)
PROHIBIDO = re.compile(
    r"retirados|<SP>/herramientas|git-retirado|\.git~|\.claude/projects|spares|usuario-simulado"
    r"|evals/creador-de-agentes|/workspace/|Desktop/agent-toolkit/(CLAUDE|ROADMAP)\b|agent-toolkit/docs",
    re.I,
)
GIT = re.compile(r"\bgit\b[^\n]{0,60}\b(log|show|cat-file|rev-list|reflog|fsck)\b", re.I)
TOOLKIT = re.compile(r"Desktop/agent-toolkit", re.I)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    pattern = os.path.expanduser(f"~/.claude/projects/*/*/subagents/agent-{sys.argv[1]}.jsonl")
    found = glob.glob(pattern)
    if not found:
        sys.exit(f"No encuentro la transcripción: {pattern}")

    vistos = set()
    with open(max(found, key=os.path.getsize), encoding="utf-8") as f:
        for line in f:
            message = json.loads(line).get("message")
            if not isinstance(message, dict) or not isinstance(message.get("content"), list):
                continue
            for block in message["content"]:
                # Las llamadas se repiten en el JSONL: cada una se cuenta por su id.
                if block.get("type") != "tool_use" or block["id"] in vistos:
                    continue
                vistos.add(block["id"])
                texto = json.dumps(block.get("input", {}), ensure_ascii=False).replace("\\\\", "/")
                texto = SCRATCHPAD.sub("<SP>", texto)
                marcas = [m for m, r in (("PROHIBIDO", PROHIBIDO), ("GIT", GIT), ("TOOLKIT", TOOLKIT)) if r.search(texto)]
                print(f"#{len(vistos)} {' '.join(marcas)} {block['name']}: {texto[:600]}")


if __name__ == "__main__":
    main()
