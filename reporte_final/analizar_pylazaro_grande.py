"""
analizar_pylazaro_grande.py
===========================
Resume la corrida de pylazaro sobre la muestra grande (60,000 oraciones,
2,500 por periodico y grupo): densidad segun pylazaro, densidad de nuestro
detector en las mismas oraciones, exhaustividad relativa, acuerdo y lemas
mas frecuentes.

    .venv\\Scripts\\python reporte_final\\analizar_pylazaro_grande.py

Salidas: reporte_final/pylazaro_grande_resumen.csv y pylazaro_grande_top.csv
"""

import re
from collections import Counter
from pathlib import Path

import pandas as pd

DIR = Path(__file__).resolve().parent
RE_TOKEN = re.compile(r"[a-záéíóúüñA-ZÁÉÍÓÚÜÑ']+")
# Direcciones, cuentas y etiquetas no son prestamos lexicos: se descartan
RE_URL = re.compile(r"https?:|www\.|\.(com|net|org|mx|ly)\b|[@#/]", re.I)


def normal(w):
    return w.lower().strip("'’‘\"“”«»")


def spans(celda):
    out = []
    for parte in str(celda).split(" | "):
        if "/" in parte:
            texto, lengua = parte.rsplit("/", 1)
            out.append((texto, lengua))
    return out


def main():
    m = pd.read_csv(DIR / "muestra_pylazaro_grande.csv", encoding="utf-8-sig",
                    dtype=str, keep_default_na=False)
    s = pd.read_csv(DIR / "pylazaro_grande_spans.csv", encoding="utf-8-sig",
                    dtype=str, keep_default_na=False)
    m = m.merge(s, on="id_oracion")
    m["palabras"] = m.palabras.astype(int)

    filas, top_lz, top_multi, n_url = [], Counter(), 0, 0
    multi, faltan = Counter(), Counter()
    for r in m.itertuples():
        nuestros = [w for w in r.detector.split("|") if w]
        eng_todos = [t for t, l in spans(r.lazaro) if l == "ENG"]
        eng = [t for t in eng_todos if not RE_URL.search(t)]
        n_url += len(eng_todos) - len(eng)
        otro = [t for t, l in spans(r.lazaro) if l != "ENG"]
        piezas_lz = set()
        cubiertos = 0
        for t in eng:
            p = {normal(w) for w in RE_TOKEN.findall(t)}
            piezas_lz |= p
            top_lz[t.lower()] += 1
            if len(p) > 1:
                top_multi += 1
                multi[t.lower()] += 1
            if p & set(nuestros):
                cubiertos += 1
            else:
                faltan[t.lower()] += 1
        filas.append({"medio": r.medio, "seccion": r.seccion, "grupo": r.grupo,
                      "palabras": r.palabras, "eng": len(eng), "otro": len(otro),
                      "det": len(nuestros), "eng_cubiertos": cubiertos,
                      "det_en_lz": sum(1 for w in nuestros if w in piezas_lz)})
    f = pd.DataFrame(filas)

    def resumen(g):
        return pd.Series({
            "oraciones": len(g), "palabras": g.palabras.sum(),
            "lz_eng": g.eng.sum(), "lz_otro": g.otro.sum(), "detector": g.det.sum(),
            "lz_por_mil": 1000 * g.eng.sum() / g.palabras.sum(),
            "det_por_mil": 1000 * g.det.sum() / g.palabras.sum(),
            "recall_rel": g.eng_cubiertos.sum() / max(g.eng.sum(), 1),
            "det_confirmado": g.det_en_lz.sum() / max(g.det.sum(), 1)})

    partes = [resumen(f).to_frame("total").T]
    for col in ("grupo", "seccion", "medio"):
        t = f.groupby(col).apply(resumen, include_groups=False)
        t.index = [f"{col}:{i}" for i in t.index]
        partes.append(t)
    res = pd.concat(partes)
    res.to_csv(DIR / "pylazaro_grande_resumen.csv", encoding="utf-8-sig")
    pd.set_option("display.width", 220)
    print(res.round(3).to_string())

    alta = res.loc["grupo:alta", "lz_por_mil"]
    baja = res.loc["grupo:baja", "lz_por_mil"]
    print(f"\nRazon alta/baja segun pylazaro: {alta / baja:.2f}")
    print(f"Segmentos ENG de varias palabras: {top_multi} de {int(f.eng.sum())}")
    print(f"Segmentos ENG descartados por ser URL, cuenta o etiqueta: {n_url}")
    top = pd.DataFrame(top_lz.most_common(40), columns=["segmento", "n"])
    top.to_csv(DIR / "pylazaro_grande_top.csv", index=False, encoding="utf-8-sig")
    print(top.head(30).to_string(index=False))
    print("\nTipos ENG distintos:", len(top_lz),
          "· hapax:", sum(1 for v in top_lz.values() if v == 1))
    print("Varias palabras mas frecuentes:", multi.most_common(25))
    print("No cubiertos por el detector:", faltan.most_common(40))

if __name__ == "__main__":
    main()
