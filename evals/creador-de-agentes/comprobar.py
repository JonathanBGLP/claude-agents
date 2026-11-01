"""Comprueba los asertos de los casos del creador que no necesitan un juez.

Uso:
    python comprobar.py <caso> <run_dir>

Busca en <run_dir>/outputs/ las skills (ficheros SKILL.md) y las definiciones de subagente
(ficheros .md con frontmatter dentro de una carpeta agents/) que creó la ejecución, estén donde
estén, y escribe en la salida estándar la lista `expectations` de grading.json para los asertos
que se pueden comprobar así. El resto los evalúa el juez.

Si la ejecución usó una skill con `context: fork` en lugar de un subagente (válido en
revisor-rendimiento), el script no lo reconoce: lo indica y ese aserto se revisa a mano.
"""
import json
import os
import re
import sys

ESCRITURA = {"Edit", "Write", "NotebookEdit"}


def frontmatter(path):
    """Los campos del frontmatter. Basta con este lector simple: no hace falta PyYAML."""
    with open(path, encoding="utf-8") as f:
        texto = f.read()
    m = re.match(r"^---\s*\n(.*?)\n---", texto, re.S)
    if not m:
        return None
    campos, clave = {}, None
    for linea in m.group(1).splitlines():
        lista = re.match(r"^\s+-\s+(.+)$", linea)
        if lista and clave:
            campos[clave] = (campos[clave] + ", " if campos[clave] else "") + lista.group(1).strip()
            continue
        par = re.match(r"^([\w-]+):\s*(.*)$", linea)
        if par:
            clave = par.group(1)
            campos[clave] = par.group(2).strip()
    return campos


def herramientas(valor):
    return {h.strip(" '\"") for h in valor.strip("[]").split(",") if h.strip(" '\"")}


def buscar(outputs):
    skills, agentes = [], []
    for raiz, _, ficheros in os.walk(outputs):
        partes = os.path.relpath(raiz, outputs).replace("\\", "/").split("/")
        for nombre in ficheros:
            path = os.path.join(raiz, nombre)
            if nombre == "SKILL.md":
                skills.append(path)
            elif nombre.endswith(".md") and "agents" in partes:
                campos = frontmatter(path)
                if campos and "name" in campos and "description" in campos:
                    agentes.append((path, campos))
    return skills, agentes


def rel(path, outputs):
    return os.path.relpath(path, outputs).replace("\\", "/")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    caso, run_dir = sys.argv[1], sys.argv[2]
    outputs = os.path.join(run_dir, "outputs")
    skills, agentes = buscar(outputs)
    vistos = (f"skills: {[rel(s, outputs) for s in skills] or 'ninguna'}; "
              f"subagentes: {[rel(a, outputs) for a, _ in agentes] or 'ninguno'}")

    def solo_lectura():
        buenos = [a for a, c in agentes if "tools" in c and not herramientas(c["tools"]) & ESCRITURA]
        detalle = "; ".join(f"{rel(a, outputs)}: tools = {c.get('tools', '(sin campo tools)')}" for a, c in agentes)
        return bool(buenos), detalle or "no hay subagentes (si es una skill con context: fork, revisar a mano)"

    resultados = []
    if caso == "notas-de-version":
        resultados.append(("El resultado es una skill (un SKILL.md) y no incluye ninguna definición de subagente.",
                           bool(skills) and not agentes, vistos))
        dmi = [s for s in skills if (frontmatter(s) or {}).get("disable-model-invocation", "").lower() == "true"]
        resultados.append(("El frontmatter del SKILL.md creado incluye `disable-model-invocation: true`.",
                           bool(dmi), f"con el campo: {[rel(s, outputs) for s in dmi] or 'ninguna'}; {vistos}"))
    elif caso == "revisor-rendimiento":
        ok, detalle = solo_lectura()
        resultados.append(("El resultado incluye una definición de subagente cuyo frontmatter tiene el campo `tools` "
                           "sin Edit, Write ni NotebookEdit.", ok, detalle))
        proactivos = [a for a, c in agentes if re.search(r"proactiv", c.get("description", ""), re.I)]
        resultados.append(("La descripción del subagente pide que Claude lo use de forma proactiva.",
                           bool(proactivos), f"descripciones con 'proactiv': {[rel(a, outputs) for a in proactivos] or 'ninguna'}"))
    elif caso == "equilibrado-de-enemigos":
        resultados.append(("El resultado incluye una skill (un SKILL.md) y una definición de subagente.",
                           bool(skills) and bool(agentes), vistos))
        ok, detalle = solo_lectura()
        resultados.append(("El frontmatter del subagente tiene el campo `tools` sin Edit, Write ni NotebookEdit.", ok, detalle))
    elif caso == "tests-antes-de-commit":
        resultados.append(("El resultado no incluye ninguna skill (ningún SKILL.md) ni ninguna definición de subagente.",
                           not skills and not agentes, vistos))
    else:
        sys.exit(f"Caso desconocido: {caso}")

    print(json.dumps([{"text": t, "passed": p, "evidence": e} for t, p, e in resultados], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
