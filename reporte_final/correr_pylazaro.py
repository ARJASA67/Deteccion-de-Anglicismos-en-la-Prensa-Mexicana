"""
correr_pylazaro.py
==================
Corre el modelo del Observatorio Lazaro (pylazaro, BiLSTM-CRF entrenado en
COALAS) sobre:

  1. muestra_precision.csv: para cada acierto de nuestro detector, dice si
     pylazaro tambien lo marca (ENG / OTHER / O) y con que span.
  2. muestra_recall_oraciones.csv: oraciones al azar; compara los spans de
     pylazaro con los aciertos de nuestro detector (recall y acuerdo
     relativos a pylazaro, no a una anotacion humana).

Va en su propio entorno, porque pylazaro exige torch<2.6 y
transformers<4.46, y el .venv del proyecto (P5, BETO) usa versiones nuevas:

    .venv_lazaro\\Scripts\\python reporte_final\\correr_pylazaro.py [bilstm|transformers]

Salidas en reporte_final/:
    muestra_precision_pylazaro.csv
    recall_pylazaro_oraciones.csv
    recall_pylazaro_spans.csv
"""

import re
import sys
import time
from pathlib import Path

import pandas as pd

DIR = Path(__file__).resolve().parent
MODELO = sys.argv[1] if len(sys.argv) > 1 else "bilstm"
SUF = "" if MODELO == "bilstm" else f"_{MODELO}"

RE_TOKEN = re.compile(r"[a-záéíóúüñA-ZÁÉÍÓÚÜÑ']+")


def normal(w):
    return w.lower().strip("'’‘\"“”«»")


def piezas(texto):
    """Palabras de un span de pylazaro, partidas igual que nuestro detector."""
    return {normal(w) for w in RE_TOKEN.findall(texto) if normal(w)}


def analizar(tagger, oracion):
    out = tagger.analyze(oracion)
    return [(b.text, b.language) for b in out.borrowings]


def precision_contra_lazaro(tagger):
    m = pd.read_csv(DIR / "muestra_precision.csv", encoding="utf-8-sig",
                    dtype=str, keep_default_na=False)
    etiquetas, spans, todos = [], [], []
    t0 = time.time()
    for i, fila in enumerate(m.itertuples(), 1):
        bs = analizar(tagger, fila.oracion)
        objetivo = normal(fila.token)
        etq, span = "O", ""
        for texto, lengua in bs:
            if objetivo in piezas(texto):
                etq, span = lengua, texto
                break
        etiquetas.append(etq)
        spans.append(span)
        todos.append(" | ".join(f"{t}/{l}" for t, l in bs))
        if i % 50 == 0:
            print(f"  precision: {i}/{len(m)} ({time.time() - t0:.0f} s)", flush=True)
    m[f"lazaro{SUF}"] = etiquetas
    m[f"lazaro_span{SUF}"] = spans
    m[f"lazaro_todos{SUF}"] = todos
    m.to_csv(DIR / f"muestra_precision_pylazaro{SUF}.csv", index=False,
             encoding="utf-8-sig")

    final = [a or c for a, c in zip(m.etiqueta_arturo, m.etiqueta_claude)]
    m["final"] = final
    m["lz_eng"] = m[f"lazaro{SUF}"].eq("ENG")
    print("\nLazaro sobre nuestros aciertos:")
    print(m[f"lazaro{SUF}"].value_counts().to_string())
    print("\nProporcion marcada ENG por pylazaro, segun nuestra etiqueta:")
    print(m.groupby("final").lz_eng.agg(["mean", "size"]).round(3).to_string())
    lz = m.lz_eng
    for nombre, aciertos in (("TP+asimilado (principal)", {"TP", "asimilado"}),
                             ("solo TP (estilo COALAS)", {"TP"})):
        tp = m.final.isin(aciertos)
        print(f"\nAcuerdo {nombre} contra ENG-vs-resto (pylazaro): {(tp == lz).mean():.3f}")
        print(f"  ambos si {int((tp & lz).sum())} · solo nosotros {int((tp & ~lz).sum())} "
              f"· solo pylazaro {int((~tp & lz).sum())} · ninguno {int((~tp & ~lz).sum())}")


def recall_contra_lazaro(tagger):
    r = pd.read_csv(DIR / "muestra_recall_oraciones.csv", encoding="utf-8-sig",
                    dtype=str, keep_default_na=False)
    filas_span = []
    lz_col = []
    t0 = time.time()
    for i, fila in enumerate(r.itertuples(), 1):
        bs = analizar(tagger, fila.oracion)
        nuestros = [w for w in fila.detector.split("|") if w]
        lz_col.append(" | ".join(f"{t}/{l}" for t, l in bs))
        usados = set()
        for texto, lengua in bs:
            p = piezas(texto)
            hit = sorted(p & set(nuestros))
            usados.update(hit)
            filas_span.append({"id_oracion": fila.id_oracion, "grupo": fila.grupo,
                               "seccion": fila.seccion, "medio": fila.medio,
                               "fuente": "pylazaro", "span": texto,
                               "lengua": lengua, "detector_lo_tiene": bool(hit)})
        for w in nuestros:
            if w not in usados:
                filas_span.append({"id_oracion": fila.id_oracion, "grupo": fila.grupo,
                                   "seccion": fila.seccion, "medio": fila.medio,
                                   "fuente": "solo_detector", "span": w,
                                   "lengua": "", "detector_lo_tiene": True})
        if i % 200 == 0:
            print(f"  recall: {i}/{len(r)} ({time.time() - t0:.0f} s)", flush=True)
    r[f"lazaro{SUF}"] = lz_col
    r.to_csv(DIR / f"recall_pylazaro_oraciones{SUF}.csv", index=False,
             encoding="utf-8-sig")
    s = pd.DataFrame(filas_span)
    s.to_csv(DIR / f"recall_pylazaro_spans{SUF}.csv", index=False,
             encoding="utf-8-sig")

    eng = s[(s.fuente == "pylazaro") & (s.lengua == "ENG")]
    solo = s[s.fuente == "solo_detector"]
    n_det = sum(len([w for w in d.split("|") if w]) for d in r.detector)
    print(f"\nOraciones: {len(r)} · spans ENG de pylazaro: {len(eng)} · "
          f"spans OTHER: {int(((s.fuente == 'pylazaro') & (s.lengua != 'ENG')).sum())} · "
          f"aciertos del detector: {n_det}")
    if len(eng):
        print(f"Recall del detector relativo a pylazaro (spans ENG cubiertos): "
              f"{eng.detector_lo_tiene.mean():.3f}")
        print(eng.groupby("grupo").detector_lo_tiene.agg(["mean", "size"]).round(3).to_string())
    if n_det:
        print(f"Aciertos del detector que pylazaro no marca: {len(solo)} de {n_det}")


def main():
    from pylazaro import Lazaro
    print(f"Cargando pylazaro, modelo {MODELO} ...", flush=True)
    tagger = Lazaro(model_type=MODELO)
    print(analizar(tagger, "Fue un look sencillo. Se celebra un festival de 'anime'."))
    precision_contra_lazaro(tagger)
    recall_contra_lazaro(tagger)


if __name__ == "__main__":
    main()
