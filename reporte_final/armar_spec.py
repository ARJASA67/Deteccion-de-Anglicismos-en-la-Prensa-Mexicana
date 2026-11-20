"""
armar_spec.py
=============
Une las partes de spec/ en spec.json para generar_practica.py.

  spec/00_base.json      config y portada
  spec/NN_*.json         una seccion cada uno, en orden de nombre
  spec/referencias.json  {clave: referencia}

En el texto las citas se escriben {@clave}. Aqui se numeran por orden de
primera aparicion (IEEE) y se reemplazan por [n]. Una cita a una clave que
no existe, o una referencia que nunca se cita, detiene el proceso.
"""

import json
import re
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent
PARTES = DIR / "spec"
RE_CITA = re.compile(r"\{@([a-z0-9_]+)\}")


def textos(nodo):
    """Recorre el spec en orden de lectura y devuelve cada cadena."""
    if isinstance(nodo, str):
        yield nodo
    elif isinstance(nodo, list):
        for x in nodo:
            yield from textos(x)
    elif isinstance(nodo, dict):
        for k in ("titulo", "texto", "items", "sub", "encabezados", "filas", "pie",
                  "bloques", "subsecciones"):
            if k in nodo:
                yield from textos(nodo[k])


def reemplazar(nodo, num):
    if isinstance(nodo, str):
        return RE_CITA.sub(lambda m: f"[{num[m.group(1)]}]", nodo)
    if isinstance(nodo, list):
        return [reemplazar(x, num) for x in nodo]
    if isinstance(nodo, dict):
        return {k: reemplazar(v, num) for k, v in nodo.items()}
    return nodo


def main():
    base = json.loads((PARTES / "00_base.json").read_text(encoding="utf-8"))
    refs = json.loads((PARTES / "referencias.json").read_text(encoding="utf-8"))
    secciones = []
    for p in sorted(PARTES.glob("[0-9][0-9]_*.json")):
        if p.name == "00_base.json":
            continue
        try:
            secciones.append(json.loads(p.read_text(encoding="utf-8")))
        except json.JSONDecodeError as e:
            sys.exit(f"{p.name}: {e}")

    orden = []
    for t in textos(secciones):
        for clave in RE_CITA.findall(t):
            if clave not in refs:
                sys.exit(f"Cita a una referencia inexistente: {clave}")
            if clave not in orden:
                orden.append(clave)
    sin_citar = sorted(set(refs) - set(orden))
    if sin_citar:
        sys.exit(f"Referencias que no se citan: {sin_citar}")

    num = {c: i + 1 for i, c in enumerate(orden)}
    spec = {**base, "secciones": reemplazar(secciones, num),
            "referencias": [refs[c] for c in orden]}
    (DIR / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1),
                                   encoding="utf-8")
    print(f"spec.json: {len(secciones)} secciones, {len(orden)} referencias")


if __name__ == "__main__":
    main()
