"""Guarda el resultado de una ejecución de prueba lanzada con la herramienta Agent.

Uso:
    python extraer_ejecucion.py <agent_id> <run_dir> <total_tokens> <duration_ms>

- agent_id: el identificador que devuelve la herramienta Agent al lanzar el subagente.
- run_dir: carpeta de la ejecución, por ejemplo evals/<agente>/workspace/iteration-1/<caso>/with_skill.
- total_tokens y duration_ms: los datos de la notificación de fin (solo llegan ahí).

Escribe en run_dir:
- outputs/respuesta.md: el último mensaje de texto del subagente, que es lo que vuelve a la conversación;
- transcript.md: la lista de llamadas a herramientas y la respuesta final, para comprobar con grep
  qué leyó (por ejemplo, que una línea base no leyó el agente);
- timing.json: con el formato que espera el skill-creator.

La transcripción completa la busca en ~/.claude/projects/*/*/subagents/agent-<agent_id>.jsonl.
El fichero .output que indica la herramienta Agent puede aparecer vacío desde Git Bash, así que no se usa.
"""
import glob
import json
import os
import sys


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    agent_id, run_dir, tokens, ms = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])

    pattern = os.path.expanduser(f"~/.claude/projects/*/*/subagents/agent-{agent_id}.jsonl")
    found = glob.glob(pattern)
    if not found:
        sys.exit(f"No encuentro la transcripción: {pattern}")

    calls, texts = [], []
    with open(found[0], encoding="utf-8") as f:
        for line in f:
            entry = json.loads(line)
            message = entry.get("message")
            if entry.get("type") != "assistant" or not isinstance(message, dict):
                continue
            content = message.get("content")
            if not isinstance(content, list):
                continue
            for block in content:
                if block.get("type") == "tool_use":
                    data = json.dumps(block.get("input", {}), ensure_ascii=False)[:300]
                    calls.append(f"- {block['name']}: {data}")
                elif block.get("type") == "text" and block.get("text", "").strip():
                    texts.append(block["text"])

    final = texts[-1] if texts else ""
    os.makedirs(os.path.join(run_dir, "outputs"), exist_ok=True)
    with open(os.path.join(run_dir, "outputs", "respuesta.md"), "w", encoding="utf-8") as f:
        f.write(final)
    with open(os.path.join(run_dir, "transcript.md"), "w", encoding="utf-8") as f:
        f.write("# Llamadas a herramientas\n\n" + "\n".join(calls) + "\n\n# Respuesta final\n\n" + final)
    with open(os.path.join(run_dir, "timing.json"), "w", encoding="utf-8") as f:
        json.dump({"total_tokens": tokens, "duration_ms": ms, "total_duration_seconds": round(ms / 1000, 1)}, f)
    print(f"{run_dir}: {len(calls)} llamadas, {len(final)} caracteres de respuesta")


if __name__ == "__main__":
    main()
