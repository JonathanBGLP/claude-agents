"""Guarda el resultado de una ejecución de prueba de varios turnos (con usuario simulado).

Uso:
    python extraer_dialogo.py <agent_id> <run_dir> <total_tokens> <duration_ms> [--acumular]

Es la versión para varios turnos de skills/creador-de-agentes/scripts/extraer_ejecucion.py. Está
aparte para no cambiar el creador mientras se mide su versión 1.0.

- Ejecútalo con cada notificación de fin: la del primer turno sin --acumular y la de cada
  reanudación con --acumular, que suma tokens y duración a timing.json y cuenta los turnos.
- total_tokens y duration_ms: los datos de la notificación (solo llegan ahí).

Escribe en run_dir:
- outputs/respuesta.md: el último mensaje del asistente;
- transcript.md: el diálogo (lo que vio y contestó el usuario) y la lista de llamadas a herramientas;
- timing.json: con el formato que espera el skill-creator, más el número de turnos y la versión de
  Claude Code con la que se hizo la ejecución.

La transcripción la busca en ~/.claude/projects/*/*/subagents/agent-<agent_id>.jsonl. Al reanudar un
subagente, puede quedar una copia antigua en la carpeta de otra sesión; se usa la más grande, que es
la que tiene el historial completo (comprobado en el piloto del 2026-11-01).
"""
import glob
import json
import os
import sys


def leer_entradas(agent_id):
    pattern = os.path.expanduser(f"~/.claude/projects/*/*/subagents/agent-{agent_id}.jsonl")
    found = glob.glob(pattern)
    if not found:
        sys.exit(f"No encuentro la transcripción: {pattern}")
    with open(max(found, key=os.path.getsize), encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


# Así llega al subagente un mensaje enviado con SendMessage.
PREFIJO_REANUDACION = "The coordinator sent a message while you were working:"


def texto_de_usuario(entry, content):
    """El texto que escribió el usuario, o None si es el resultado de una herramienta o el
    contenido de una skill cargada (que también llega como mensaje del usuario)."""
    if entry.get("sourceToolUseID"):
        return None
    texto = None
    if isinstance(content, str):
        texto = content
    elif isinstance(content, list):
        textos = [b.get("text", "") for b in content if b.get("type") == "text"]
        if textos and not any(b.get("type") == "tool_result" for b in content):
            texto = "\n".join(textos)
    if texto and texto.startswith(PREFIJO_REANUDACION):
        texto = texto[len(PREFIJO_REANUDACION):].strip()
    return texto


def main():
    args = [a for a in sys.argv[1:] if a != "--acumular"]
    acumular = "--acumular" in sys.argv[1:]
    if len(args) != 4:
        sys.exit(__doc__)
    agent_id, run_dir, tokens, ms = args[0], args[1], int(args[2]), int(args[3])

    calls, dialogo, ultimo_texto, version = [], [], "", None
    for entry in leer_entradas(agent_id):
        version = entry.get("version") or version
        message = entry.get("message")
        if not isinstance(message, dict):
            continue
        content = message.get("content")
        if entry.get("type") == "user":
            texto = texto_de_usuario(entry, content)
            if texto is None:
                continue
            # Lo que vio el usuario es el último texto del asistente antes de su mensaje.
            if ultimo_texto:
                dialogo.append(("Asistente", ultimo_texto))
                ultimo_texto = ""
            dialogo.append(("Usuario", texto))
        elif entry.get("type") == "assistant" and isinstance(content, list):
            for block in content:
                if block.get("type") == "tool_use":
                    data = json.dumps(block.get("input", {}), ensure_ascii=False)[:300]
                    calls.append(f"- {block['name']}: {data}")
                    # El mensaje final del subagente puede llegar como esta llamada, no como texto.
                    if block["name"] == "SubagentHandback":
                        ultimo_texto = block.get("input", {}).get("message") or ultimo_texto
                elif block.get("type") == "text" and block.get("text", "").strip():
                    ultimo_texto = block["text"]
    if ultimo_texto:
        dialogo.append(("Asistente", ultimo_texto))
    final = dialogo[-1][1] if dialogo and dialogo[-1][0] == "Asistente" else ""

    os.makedirs(os.path.join(run_dir, "outputs"), exist_ok=True)
    with open(os.path.join(run_dir, "outputs", "respuesta.md"), "w", encoding="utf-8") as f:
        f.write(final)
    with open(os.path.join(run_dir, "transcript.md"), "w", encoding="utf-8") as f:
        f.write("# Diálogo\n\n")
        f.write("\n\n".join(f"## {quien}\n\n{texto}" for quien, texto in dialogo))
        f.write("\n\n# Llamadas a herramientas\n\n" + "\n".join(calls) + "\n")

    timing_path = os.path.join(run_dir, "timing.json")
    timing = {"total_tokens": 0, "duration_ms": 0, "turnos": 0}
    if acumular and os.path.exists(timing_path):
        with open(timing_path, encoding="utf-8") as f:
            timing.update(json.load(f))
    timing["total_tokens"] += tokens
    timing["duration_ms"] += ms
    timing["turnos"] += 1
    timing["total_duration_seconds"] = round(timing["duration_ms"] / 1000, 1)
    # Para saber si todas las ejecuciones se hicieron en las mismas condiciones.
    timing["version_claude_code"] = version
    with open(timing_path, "w", encoding="utf-8") as f:
        json.dump(timing, f)
    print(f"{run_dir}: turno {timing['turnos']}, {len(calls)} llamadas, {len(dialogo)} mensajes en el diálogo")


if __name__ == "__main__":
    main()
