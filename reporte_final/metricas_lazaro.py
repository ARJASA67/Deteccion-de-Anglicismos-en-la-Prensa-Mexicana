"""
metricas_lazaro.py
==================
Metricas de distribucion de los anglicismos calculadas igual que en el
Observatorio Lazaro (Alvarez-Mellado 2026, secciones 4.2, 5.3 y 6), para
compararlas punto por punto:

  - proporcion de apariciones en los 10 y 100 lemas mas frecuentes
  - proporcion de hapax entre los tipos (y su aporte a los tokens)
  - pendiente de Zipf (rangos 10 a 5,000)
  - P de Baayen = V(1)/N, C de Herdan = log V / log N
  - beta de Heaps-Herdan (tipos acumulados contra tokens acumulados, en
    orden cronologico)
  - densidad por mil palabras y por mil tokens con puntuacion, global, por
    seccion y por medio
  - top 20 contra el top 20 de Lazaro

Cada metrica se da en bruto y corregida por precision: cada acierto pesa la
precision medida en su celda (estrato de frecuencia x origen) de
muestra_precision.csv, que es el mismo descuento que aplica Lazaro. Si
Arturo llena etiqueta_arturo, esa etiqueta manda.

Lemas: Lazaro lematiza con Pattern; aqui se pliega el plural ingles
(fans -> fan, coaches -> coach) cuando el singular tambien aparece.

Requiere haber corrido muestra_precision.py (aciertos_detector.pkl).

    .venv\\Scripts\\python reporte_final\\metricas_lazaro.py
"""

import json
import math
import pickle
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent
RAIZ = DIR.parent
PKL = RAIZ / "corpus_prensa_mx_v2" / "procesado" / "corpus_procesado.pkl"

TOKENS_SPACY = 6_838_620  # P3, resultados_practica3.txt ("Tokens etiquetados")

LAZARO = {
    "densidad_bruta_por_mil": 2.02, "densidad_corregida_por_mil": 1.76,
    "top10": 0.21, "top100": 0.51, "hapax_tipos": 0.587,
    "hapax_tipos_corregido": 0.536, "hapax_aporte_tokens": 0.02,
    "zipf": -1.365, "P": 0.020, "C": 0.767, "beta": 0.655,
    "P_corr": 0.012, "C_corr": 0.738, "beta_corr": 0.611,
    "nuevos_por_mil_tokens": 0.069,
}
TOP20_LAZARO = ["look", "online", "influencer", "app", "reality", "streaming",
                "ranking", "top", "podcast", "show", "software", "marketing",
                "newsletter", "thriller", "shock", "startup", "smartphone",
                "casting", "post", "prime time"]
# Tabla 11 de Lazaro (por millon de tokens), secciones equiparables
SECCION_LAZARO = {
    "tecnologia": ("Technology", 5041),
    "espectaculos": ("Television / Cinema / Music / Celebrity", "2,485-4,306"),
    "deportes": ("Sport", 1610),
    "negocios": ("Economy", 1978),
    "internacional": ("International", 700),
    "nacional": ("National / Politics", "592 / 661"),
    "estados": ("-", None),
    "sociedad": ("Health / Science", "878-1,298"),
}


def estrato_de(n):
    return "unico" if n == 1 else "bajo" if n <= 10 else "medio" if n <= 100 else "alto"


ACIERTO = {"TP", "asimilado"}   # precision principal (definicion del avance)
ACIERTO_COALAS = {"TP"}         # estilo COALAS/Lazaro: sin asimilados


def precision_por_celda(aciertos=ACIERTO):
    m = pd.read_csv(DIR / "muestra_precision.csv", encoding="utf-8-sig",
                    dtype=str, keep_default_na=False)
    final = [a or c for a, c in zip(m.etiqueta_arturo, m.etiqueta_claude)]
    if any(not f for f in final):
        raise SystemExit("Hay filas sin etiqueta; corre etiquetas_claude.py")
    m["tp"] = [f in aciertos for f in final]
    return m.groupby(["estrato", "origen"]).tp.mean().to_dict(), int((m.etiqueta_arturo != "").sum())


def lematizar(formas):
    """Pliega plurales ingleses cuando el singular existe en el inventario."""
    inv = set(formas)
    lema = {}
    for f in inv:
        if f.endswith("es") and f[:-2] in inv and f[-3] in "sxzh":
            lema[f] = f[:-2]
        elif f.endswith("s") and not f.endswith("ss") and f[:-1] in inv:
            lema[f] = f[:-1]
        else:
            lema[f] = f
    return lema


def zipf(frecs, desde=10, hasta=5000):
    f = np.sort(np.asarray(frecs, dtype=float))[::-1]
    r = np.arange(1, len(f) + 1)
    sel = (r >= desde) & (r <= hasta) & (f > 0)
    b, a = np.polyfit(np.log(r[sel]), np.log(f[sel]), 1)
    return b, int(sel.sum())


def heaps(n_acum, v_acum):
    n_acum, v_acum = np.asarray(n_acum, float), np.asarray(v_acum, float)
    # puntos espaciados en escala log para que el inicio no pese de mas
    idx = np.unique(np.geomspace(10, len(n_acum), 400).astype(int) - 1)
    x, y = np.log(n_acum[idx]), np.log(v_acum[idx])
    b, a = np.polyfit(x, y, 1)
    pred = a + b * x
    r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return b, math.exp(a), r2


def distribucion(ac, peso):
    """Metricas de Lazaro sobre los aciertos 'ac' con un peso por acierto."""
    w = ac[peso].to_numpy(float)
    N = w.sum()
    por_lema = ac.assign(w=w).groupby("lema").agg(n=("w", "size"), nw=("w", "sum"),
                                                  p=("w", "mean"))
    hapax = por_lema.n == 1
    V = por_lema.p.sum()            # tipos esperados (cada lema pesa su precision)
    V1 = por_lema.p[hapax].sum()
    orden = por_lema.nw.sort_values(ascending=False)

    # Heaps en orden cronologico; un tipo suma su precision al aparecer por primera vez
    ac = ac.assign(w=w)
    primero = ~ac.lema.duplicated()
    p_lema = ac.lema.map(por_lema.p)
    n_acum = np.cumsum(w)
    v_acum = np.cumsum(np.where(primero, p_lema, 0.0))
    beta, k, r2 = heaps(n_acum, v_acum)
    pend, n_rangos = zipf(por_lema.nw.to_numpy())

    return {
        "N": N, "V": V, "V1": V1,
        "top10": orden.iloc[:10].sum() / N, "top100": orden.iloc[:100].sum() / N,
        "hapax_tipos": V1 / V, "hapax_aporte_tokens": por_lema.nw[hapax].sum() / N,
        "zipf": pend, "zipf_rangos": n_rangos,
        "P": V1 / N, "C": math.log(V) / math.log(N),
        "beta": beta, "heaps_k": k, "heaps_r2": r2,
        "lemas_crudos": len(por_lema),
    }


def densidades(ac, df, peso, clave):
    num = ac.groupby(clave)[peso].sum()
    den = df.groupby(clave)[["n_tokens_lex", "n_tokens_con"]].sum()
    t = den.join(num.rename("aciertos")).fillna(0)
    t["por_mil_palabras"] = t.aciertos / t.n_tokens_lex * 1000
    t["por_mil_tokens_punt"] = t.aciertos / t.n_tokens_con * 1000
    return t


def main():
    prec, n_arturo = precision_por_celda()
    prec_c, _ = precision_por_celda(ACIERTO_COALAS)
    with open(PKL, "rb") as fh:
        df = pickle.load(fh)["df"]
    ac = pd.read_pickle(DIR / "aciertos_detector.pkl")

    # orden cronologico (fecha, nota, posicion), necesario para Heaps
    fechas = df.set_index("id").fecha_publicacion
    ac["fecha"] = ac.doc_id.map(fechas)
    ac["orden_doc"] = ac.groupby("doc_id").cumcount()
    ac = ac.sort_values(["fecha", "doc_id", "orden_doc"], kind="stable").reset_index(drop=True)

    frec = ac.forma.value_counts()
    ac["estrato"] = ac.forma.map(frec).map(estrato_de)
    ac["p"] = [prec[(e, o)] for e, o in zip(ac.estrato, ac.origen)]
    ac["p_coalas"] = [prec_c[(e, o)] for e, o in zip(ac.estrato, ac.origen)]
    ac["uno"] = 1.0
    ac["lema"] = ac.forma.map(lematizar(ac.forma.unique()))

    pal = df.n_tokens_lex.sum()
    punt = df.n_tokens_con.sum()
    res = {"precision_por_celda": {f"{e}|{o}": round(v, 3) for (e, o), v in prec.items()},
           "precision_por_celda_coalas": {f"{e}|{o}": round(v, 3) for (e, o), v in prec_c.items()},
           "etiquetas_de_arturo": n_arturo,
           "tokens": {"palabras": int(pal), "con_puntuacion": int(punt),
                      "spacy_p3": TOKENS_SPACY}}

    for nombre, sub in (("todos", ac), ("solo_lista", ac[ac.origen == "lista"])):
        res[nombre] = {}
        for peso in ("uno", "p", "p_coalas"):
            d = distribucion(sub, peso)
            d["por_mil_palabras"] = d["N"] / pal * 1000
            d["por_mil_tokens_punt"] = d["N"] / punt * 1000
            d["por_mil_tokens_spacy"] = d["N"] / TOKENS_SPACY * 1000
            d["nuevos_por_mil_tokens_spacy"] = d["V"] / TOKENS_SPACY * 1000
            res[nombre][{"uno": "bruto", "p": "corregido", "p_coalas": "corregido_coalas"}[peso]] = d

    # ---------------- impresion
    print(f"Precision por celda (etiquetas de Arturo: {n_arturo}):")
    for k, v in res["precision_por_celda"].items():
        print(f"  {k:<14}{v:.3f}   coalas {res['precision_por_celda_coalas'][k]:.3f}")
    filas = [("Densidad por mil tokens (spaCy)", "por_mil_tokens_spacy", "densidad_bruta_por_mil", "densidad_corregida_por_mil"),
             ("Densidad por mil palabras", "por_mil_palabras", None, None),
             ("Top 10 lemas / tokens", "top10", "top10", None),
             ("Top 100 lemas / tokens", "top100", "top100", None),
             ("Hapax / tipos", "hapax_tipos", "hapax_tipos", "hapax_tipos_corregido"),
             ("Aporte de hapax a tokens", "hapax_aporte_tokens", "hapax_aporte_tokens", None),
             ("Pendiente de Zipf (r 10-5000)", "zipf", "zipf", None),
             ("P de Baayen", "P", "P", "P_corr"),
             ("C de Herdan", "C", "C", "C_corr"),
             ("beta de Heaps", "beta", "beta", "beta_corr"),
             ("Tipos nuevos por mil tokens", "nuevos_por_mil_tokens_spacy", "nuevos_por_mil_tokens", None)]
    for nombre in ("todos", "solo_lista"):
        b, c, cc = res[nombre]["bruto"], res[nombre]["corregido"], res[nombre]["corregido_coalas"]
        print(f"\n== {nombre}: N={b['N']:,.0f} (corr {c['N']:,.0f}) · "
              f"lemas={b['lemas_crudos']:,} (corr {c['V']:,.0f}) · "
              f"Zipf sobre {b['zipf_rangos']} rangos · Heaps R2 {b['heaps_r2']:.3f}/{c['heaps_r2']:.3f}")
        print(f"  {'':<34}{'bruto':>9}{'corr':>9}{'coalas':>9}{'Lazaro':>9}{'Lz corr':>9}")
        for et, k, lz, lzc in filas:
            v1, v2, v3 = b[k], c[k], cc[k]
            l1 = LAZARO.get(lz, "") if lz else ""
            l2 = LAZARO.get(lzc, "") if lzc else ""
            print(f"  {et:<34}{v1:>9.3f}{v2:>9.3f}{v3:>9.3f}{l1!s:>9}{l2!s:>9}")

    # densidad por seccion y por medio
    for clave in ("seccion", "medio", "grupo"):
        tb = densidades(ac, df, "uno", clave)
        tc = densidades(ac, df, "p", clave)
        tcc = densidades(ac, df, "p_coalas", clave)
        t = pd.DataFrame({
            "aciertos": tb.aciertos.astype(int),
            "por_mil_palabras": tb.por_mil_palabras,
            "por_mil_tokens_punt": tb.por_mil_tokens_punt,
            "corr_por_mil_tokens_punt": tc.por_mil_tokens_punt,
            "coalas_por_mil_tokens_punt": tcc.por_mil_tokens_punt,
        }).sort_values("por_mil_palabras", ascending=False)
        if clave == "seccion":
            t["lazaro_seccion"] = [SECCION_LAZARO[s][0] for s in t.index]
            t["lazaro_por_mil"] = [
                (f"{v / 1000:.2f}" if isinstance(v, int) else
                 "" if v is None else
                 "-".join(f"{float(x.replace(',', '')) / 1000:.2f}" for x in v.replace(" / ", "-").split("-")))
                for _, v in (SECCION_LAZARO[s] for s in t.index)]
        t.to_csv(DIR / f"densidad_por_{clave}.csv", encoding="utf-8-sig")
        res[f"densidad_por_{clave}"] = t.round(3).reset_index().to_dict(orient="records")
        print(f"\nDensidad por {clave}:")
        print(t.round(2).to_string())

    # top 20 de lemas
    por_lema = ac.groupby("lema").agg(n=("uno", "size"), corr=("p", "sum"),
                                      origen=("origen", "first"))
    top = por_lema.sort_values("n", ascending=False).head(20)
    top["rango_lazaro"] = [TOP20_LAZARO.index(l) + 1 if l in TOP20_LAZARO else "" for l in top.index]
    top["por_millon_spacy"] = top.n / TOKENS_SPACY * 1e6
    top.to_csv(DIR / "top20_lemas.csv", encoding="utf-8-sig")
    res["top20"] = top.round(1).reset_index().to_dict(orient="records")
    comunes = [l for l in top.index if l in TOP20_LAZARO]
    rango = {l: i + 1 for i, l in enumerate(por_lema.sort_values("n", ascending=False).index)}
    res["top20_lazaro_en_nuestro_rango"] = {l: rango.get(l) for l in TOP20_LAZARO}
    print("\nTop 20 de lemas:")
    print(top.round(1).to_string())
    print(f"\nEn ambos top 20: {len(comunes)} -> {', '.join(comunes)}")
    print("Rango nuestro del top 20 de Lazaro:",
          ", ".join(f"{l} {rango.get(l, '-')}" for l in TOP20_LAZARO))

    with open(DIR / "metricas_lazaro.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=float)
    print("\nEscrito metricas_lazaro.json, densidad_por_*.csv y top20_lemas.csv")


if __name__ == "__main__":
    main()
