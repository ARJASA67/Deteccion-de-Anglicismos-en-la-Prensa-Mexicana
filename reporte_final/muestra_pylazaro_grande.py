"""
muestra_pylazaro_grande.py
==========================
Saca una muestra grande de oraciones, estratificada por periodico y grupo de
expectativa (12 x 2 = 24 celdas con la misma cuota), para correr pylazaro
sobre ella con correr_pylazaro_grande.py. Para cada oracion guarda tambien
los aciertos de nuestro detector y el numero de palabras.

    .venv\\Scripts\\python reporte_final\\muestra_pylazaro_grande.py [por_celda]

Salida: reporte_final/muestra_pylazaro_grande.csv
"""

import pickle
import re
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import lexico_anglicismos as lex  # noqa: E402

PKL = RAIZ / "corpus_prensa_mx_v2" / "procesado" / "corpus_procesado.pkl"
SALIDA = RAIZ / "reporte_final" / "muestra_pylazaro_grande.csv"
SEMILLA = 2026
POR_CELDA = int(sys.argv[1]) if len(sys.argv) > 1 else 2_500
RE_TOKEN = re.compile(r"[a-záéíóúüñA-ZÁÉÍÓÚÜÑ']+")


def main():
    with open(PKL, "rb") as fh:
        paquete = pickle.load(fh)
    df = paquete["df"]
    lex.NOMBRES_PROPIOS.clear()
    lex.NOMBRES_PROPIOS.update(paquete["nombres_propios"])

    filas = []
    for doc in df.itertuples():
        for i, o in enumerate(doc.oraciones or []):
            o = str(o).strip()
            if len(RE_TOKEN.findall(o)) >= 5:
                filas.append((doc.id, doc.medio, doc.seccion, doc.grupo, i, o))
    todas = pd.DataFrame(filas, columns=["doc_id", "medio", "seccion", "grupo",
                                         "n_oracion", "oracion"])
    partes = [g.sample(n=min(POR_CELDA, len(g)), random_state=SEMILLA)
              for _, g in todas.groupby(["medio", "grupo"])]
    m = pd.concat(partes).reset_index(drop=True)
    m["palabras"] = m.oracion.map(lambda o: len(RE_TOKEN.findall(o)))
    m["detector"] = m.oracion.map(
        lambda o: "|".join(w.lower() for w in RE_TOKEN.findall(o) if lex.clasificar(w)[0]))
    m.insert(0, "id_oracion", [f"G{i:06d}" for i in range(len(m))])
    m.to_csv(SALIDA, index=False, encoding="utf-8-sig")
    print(f"Oraciones elegibles: {len(todas):,} · muestra: {len(m):,} "
          f"({POR_CELDA:,} por celda) · palabras: {m.palabras.sum():,}")


if __name__ == "__main__":
    main()
