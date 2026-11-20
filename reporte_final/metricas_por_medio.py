"""
metricas_por_medio.py
=====================
Metricas por periodico: palabras por nota, anglicismos detectados y riqueza
lexica. Como los periodicos aportan distinta cantidad de texto y la razon
tipo/token baja conforme crece el texto, la riqueza se mide sobre una muestra
del mismo tamano para todos (los primeros N tokens con las notas en orden
aleatorio) y con la razon tipo/token estandarizada por bloques de 1,000.

    .venv\\Scripts\\python reporte_final\\metricas_por_medio.py

Salida: reporte_final/metricas_por_medio.csv
"""

import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import lexico_anglicismos as lex  # noqa: E402

CORPUS = RAIZ / "corpus_prensa_mx_v2" / "procesado" / "corpus_limpio.jsonl"
DENS = RAIZ / "reporte_final" / "densidad_por_medio.csv"
SALIDA = RAIZ / "reporte_final" / "metricas_por_medio.csv"
RE_TOKEN = re.compile(r"[a-záéíóúüñA-ZÁÉÍÓÚÜÑ']+")
N_IGUAL = 380_000
BLOQUE = 1_000


def main():
    notas = [json.loads(l) for l in open(CORPUS, encoding="utf-8")]
    lex.aprender_nombres_propios([n["texto_norm"] for n in notas])
    rng = np.random.default_rng(42)
    por_medio = {}
    for n in notas:
        por_medio.setdefault(n["medio"], []).append(n["texto_norm"])

    filas = []
    for medio, textos in por_medio.items():
        orden = rng.permutation(len(textos))
        toks, formas = [], Counter()
        for i in orden:
            ws = RE_TOKEN.findall(textos[i])
            toks.extend(w.lower() for w in ws)
            for w in ws:
                ok, _ = lex.clasificar(w)
                if ok:
                    formas[w.lower()] += 1
        V = len(set(toks))
        muestra = toks[:N_IGUAL]
        frec = Counter(muestra)
        bloques = [len(set(muestra[k:k + BLOQUE])) / BLOQUE
                   for k in range(0, len(muestra) - BLOQUE + 1, BLOQUE)]
        filas.append({
            "medio": medio, "notas": len(textos), "palabras": len(toks),
            "palabras_por_nota": len(toks) / len(textos), "vocabulario": V,
            "ttr_igual": len(frec) / len(muestra),
            "sttr_1000": float(np.mean(bloques)),
            "herdan_c": math.log(len(frec)) / math.log(len(muestra)),
            "hapax_pct": sum(1 for v in frec.values() if v == 1) / len(frec),
            "anglicismos": sum(formas.values()), "formas_anglicismo": len(formas),
            "top_anglicismos": ", ".join(f"{w} {c}" for w, c in formas.most_common(6)),
        })
    t = pd.DataFrame(filas)
    d = pd.read_csv(DENS, encoding="utf-8-sig")[["medio", "por_mil_palabras",
                                                  "corr_por_mil_tokens_punt"]]
    t = t.merge(d, on="medio").sort_values("sttr_1000", ascending=False)
    t.to_csv(SALIDA, index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 250)
    print(t.drop(columns="top_anglicismos").round(4).to_string(index=False))
    print()
    for r in t.itertuples():
        print(f"{r.medio:12s} {r.top_anglicismos}")
    print("total anglicismos:", t.anglicismos.sum())


if __name__ == "__main__":
    main()
