#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verificar_v2.py — revisa el corpus v2 antes de usarlo en las prácticas.

    python verificar_v2.py                       # usa corpus_prensa_mx_v2/
    python verificar_v2.py --salida otra/carpeta

Comprueba:
  1. Equidad: mismo número de notas por periódico y 50/50 alta/baja en cada uno.
  2. Fechas: todas dentro de la ventana.
  3. Duplicados: ni URLs ni textos repetidos.
  4. Tamaño: palabras y tokens de spaCy (tokenizador de es, sin modelo), que es
     la unidad en la que se plantea la meta de 1 millón de tokens.
Escribe además resumen_v2.csv (medio x grupo x subtema).
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

p = argparse.ArgumentParser()
p.add_argument("--salida", default=str(Path(__file__).resolve().parent / "corpus_prensa_mx_v2"))
args = p.parse_args()
raiz = Path(args.salida)

arts = [json.loads(l) for l in (raiz / "articulos.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
df = pd.DataFrame(arts)
print(f"Notas: {len(df):,}   Periódicos: {df['medio'].nunique()}")

# 1. Equidad
tab = df.pivot_table(index="medio", columns="grupo", values="id", aggfunc="count", fill_value=0)
tab["total"] = tab.sum(axis=1)
tab["palabras"] = df.groupby("medio")["n_palabras"].sum()
tab["media"] = (tab["palabras"] / tab["total"]).round(0).astype(int)
print("\n1. EQUIDAD POR PERIÓDICO")
print(tab.to_string())
iguales = tab["total"].nunique() == 1 and (tab.get("alta", 0) == tab.get("baja", 0)).all()
print("   ->", "OK: todos iguales y 50/50" if iguales else "AVISO: hay desigualdad (ver tabla)")

sub = df.pivot_table(index="medio", columns="seccion", values="id", aggfunc="count", fill_value=0)
print("\n   Reparto por subtema:")
print(sub.to_string())

# 2. Fechas
f = pd.to_datetime(df["fecha_publicacion"].str[:10], errors="coerce")
print(f"\n2. FECHAS: {f.min():%Y-%m-%d} .. {f.max():%Y-%m-%d}; sin fecha: {f.isna().sum()}")
print("   Notas por mes:", f.dt.to_period("M").value_counts().sort_index().to_dict())

# 3. Duplicados
print(f"\n3. DUPLICADOS: URLs repetidas = {df['url'].duplicated().sum()}, "
      f"textos idénticos = {df['texto'].duplicated().sum()}")

# 4. Tamaño
import spacy
nlp = spacy.blank("es")
n_tok = 0
for doc in nlp.pipe(df["texto"].tolist(), batch_size=200):
    n_tok += len(doc)
n_pal = int(df["n_palabras"].sum())
print(f"\n4. TAMAÑO: {n_pal:,} palabras; {n_tok:,} tokens de spaCy "
      f"({n_tok / n_pal:.2f} tokens por palabra)")
print("   Meta de 1,000,000 de tokens:", "CUMPLIDA" if n_tok >= 1_000_000 else "aún no")

autores = Counter(df["autor"].fillna(""))
print("\n   Autores más frecuentes (revisar agencias):", autores.most_common(8))

out = raiz / "resumen_v2.csv"
df.groupby(["medio", "grupo", "seccion"]).agg(notas=("id", "count"), palabras=("n_palabras", "sum")).to_csv(out, encoding="utf-8")
print(f"\nResumen escrito en {out}")
