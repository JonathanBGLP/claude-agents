"""Comprueba que una respuesta del usuario simulado solo usa frases de su ficha.

Uso:
    python comprobar_usuario.py <ficha.md> <respuesta.txt>

Cada línea no vacía de la respuesta tiene que ser una respuesta de la ficha (lo que va después de
`:**` en cada línea de la lista) o una de las frases fijas. Si alguna no lo es, la muestra y sale con
código 1: entonces el usuario simulado ha dado información distinta a la de las demás ejecuciones y
hay que repetir su respuesta.
"""
import re
import sys

FRASES_FIJAS = {
    "No lo tengo claro, decide tú.",
    "No se me ocurre nada más.",
    "Adelante con lo que propones.",
    "FIN",
}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        permitidas = {m.group(1).strip() for m in re.finditer(r"^- \*\*.+?:\*\* (.+)$", f.read(), re.M)}
    permitidas |= FRASES_FIJAS
    with open(sys.argv[2], encoding="utf-8") as f:
        lineas = [l.strip() for l in f.read().splitlines() if l.strip()]

    malas = [l for l in lineas if l not in permitidas]
    repetidas = {l for l in lineas if lineas.count(l) > 1}
    for l in malas:
        print(f"No está en la ficha: {l}")
    for l in repetidas:
        print(f"Repetida: {l}")
    if malas or repetidas or not lineas:
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
