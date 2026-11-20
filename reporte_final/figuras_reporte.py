"""
figuras_reporte.py
==================
Figuras nuevas del reporte final (las de P2 a P5 se copian tal cual).
Escribe PNG a 200 ppp en reporte_final/figuras/.

Paleta: slots 1 a 3 de la paleta de referencia (azul, naranja, aqua), gris
neutro para lo que no es serie, tinta primaria y secundaria para el texto.
"""

import shutil
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

matplotlib.use("Agg")
DIR = Path(__file__).resolve().parent
OUT = DIR / "figuras"
OUT.mkdir(exist_ok=True)
PROC = DIR.parent / "corpus_prensa_mx_v2" / "procesado"

AZUL, NARANJA, AQUA, GRIS = "#2a78d6", "#eb6834", "#1baf7a", "#b9b8b2"
TINTA, TINTA2, REJILLA, FONDO = "#0b0b0b", "#52514e", "#e6e5e0", "#ffffff"

plt.rcParams.update({
    "font.family": "Arial", "font.size": 9, "axes.edgecolor": REJILLA,
    "axes.labelcolor": TINTA2, "xtick.color": TINTA2, "ytick.color": TINTA2,
    "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlecolor": TINTA,
    "axes.titlelocation": "left", "figure.facecolor": FONDO, "axes.facecolor": FONDO,
    "savefig.dpi": 200, "savefig.bbox": "tight",
})


def ejes_limpios(ax, eje="x"):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(REJILLA)
    ax.grid(axis=eje, color=REJILLA, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def etiquetas_finales():
    m = pd.read_csv(DIR / "muestra_precision.csv", encoding="utf-8-sig", dtype=str,
                    keep_default_na=False)
    m["final"] = [a or c for a, c in zip(m.etiqueta_arturo, m.etiqueta_claude)]
    return m


NOMBRE_ET = {"TP": "TP (anglicismo no asimilado)", "asimilado": "asimilado",
             "nombre_propio": "nombre propio", "cambio_codigo": "cambio de código",
             "adaptado": "adaptado", "fragmento": "fragmento",
             "otro_idioma": "otro idioma", "frontera": "frontera",
             "palabra_espanola": "palabra española"}


# ------------------------------------------------------------ 1. etiquetas
def fig_etiquetas(m):
    c = m.final.value_counts().sort_values()
    fig, ax = plt.subplots(figsize=(6.3, 3.0))
    col = [AZUL if k in ("TP", "asimilado") else GRIS for k in c.index]
    y = range(len(c))
    ax.barh(y, c.values, color=col, height=0.62)
    for i, v in enumerate(c.values):
        ax.text(v + 1.5, i, f"{v}", va="center", color=TINTA, fontsize=8.5)
    ax.set_yticks(list(y), [NOMBRE_ET[k] for k in c.index])
    ax.set_xlabel("aciertos de la muestra (n = 300)")
    ejes_limpios(ax)
    ax.set_xlim(0, c.max() * 1.12)
    ax.text(0, 1.04, "Azul: cuenta como acierto en la precisión principal",
            transform=ax.transAxes, color=TINTA2, fontsize=8)
    fig.savefig(OUT / "r01_etiquetas_muestra.png")
    plt.close(fig)


# ------------------------------------------------------------ 2. precision por celda
def fig_precision(m):
    m = m.copy()
    m["p"] = m.final.isin(["TP", "asimilado"])
    m["c"] = m.final.eq("TP")
    orden = [("alto", "lista"), ("medio", "lista"), ("bajo", "lista"), ("unico", "lista"),
             ("medio", "patron"), ("bajo", "patron"), ("unico", "patron")]
    g = m.groupby(["estrato", "origen"]).agg(p=("p", "mean"), c=("c", "mean"), n=("p", "size"))
    g = g.loc[orden]
    nombres = {"alto": "alto (>100)", "medio": "medio (11–100)", "bajo": "bajo (2–10)",
               "unico": "único (1)"}
    etq = [f"{nombres[e]} · {o.replace('patron', 'patrón')}  (n={int(n)})"
           for (e, o), n in zip(g.index, g.n)]
    fig, ax = plt.subplots(figsize=(6.3, 3.4))
    y = list(range(len(g)))[::-1]
    h = 0.36
    ax.barh([v + h / 2 for v in y], g.p, height=h, color=AZUL, label="principal (TP + asimilado)")
    ax.barh([v - h / 2 for v in y], g.c, height=h, color=NARANJA, label="sin asimilados (solo TP)")
    for yy, a, b in zip(y, g.p, g.c):
        caja = dict(facecolor=FONDO, edgecolor="none", pad=0.5)
        ax.text(a + 0.01, yy + h / 2, f"{a:.2f}", va="center", fontsize=7.5, color=TINTA, bbox=caja, zorder=5)
        ax.text(b + 0.01, yy - h / 2, f"{b:.2f}", va="center", fontsize=7.5, color=TINTA2, bbox=caja, zorder=5)
    ax.axvline(0.68, color=TINTA2, linewidth=1, linestyle=(0, (3, 2)))
    ax.set_ylim(-0.6, len(g) - 0.15)
    ax.text(0.675, len(g) - 0.42, "precisión en bruto de Lázaro: 0.68", fontsize=7.5,
            color=TINTA2, ha="right")
    ax.set_yticks(y, etq)
    ax.set_xlim(0, 1)
    ax.set_xlabel("precisión (proporción de aciertos verdaderos)")
    ejes_limpios(ax)
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    fig.savefig(OUT / "r02_precision_por_celda.png")
    plt.close(fig)


# ------------------------------------------------------------ 3. pylazaro por etiqueta
def fig_pylazaro():
    m = pd.read_csv(DIR / "muestra_precision_pylazaro.csv", encoding="utf-8-sig", dtype=str,
                    keep_default_na=False)
    m["final"] = [a or c for a, c in zip(m.etiqueta_arturo, m.etiqueta_claude)]
    g = m.groupby("final").lazaro.agg(lambda s: (s == "ENG").mean()).rename("p").to_frame()
    g["n"] = m.final.value_counts()
    g = g.sort_values("p")
    fig, ax = plt.subplots(figsize=(6.3, 3.0))
    y = range(len(g))
    col = [AZUL if k in ("TP", "asimilado") else GRIS for k in g.index]
    ax.barh(y, g.p, color=col, height=0.62)
    for i, (p, n) in enumerate(zip(g.p, g.n)):
        ax.text(p + 0.01, i, f"{p:.0%}  (n={n})", va="center", fontsize=8, color=TINTA)
    ax.set_yticks(list(y), [NOMBRE_ET[k] for k in g.index])
    ax.set_xlim(0, 1.15)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("aciertos que pylazaro también marca como inglés (ENG)")
    ejes_limpios(ax)
    fig.savefig(OUT / "r03_pylazaro_por_etiqueta.png")
    plt.close(fig)


# ------------------------------------------------------------ 4. seccion vs Lazaro
def fig_secciones():
    t = pd.read_csv(DIR / "densidad_por_seccion.csv", encoding="utf-8-sig")
    nombres = {"tecnologia": "tecnología", "espectaculos": "espectáculos", "deportes": "deportes",
               "negocios": "negocios", "internacional": "internacional", "sociedad": "sociedad",
               "nacional": "nacional", "estados": "estados"}
    t = t.iloc[::-1].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(6.3, 3.4))
    for i, r in t.iterrows():
        lz = str(r.lazaro_por_mil) if pd.notna(r.lazaro_por_mil) else ""
        if "-" in lz:
            a, b = (float(x) for x in lz.split("-"))
            ax.plot([a, b], [i - 0.18, i - 0.18], color=NARANJA, linewidth=2.5,
                    solid_capstyle="round")
        elif lz:
            ax.plot(float(lz), i - 0.18, "o", color=NARANJA, markersize=6,
                    markeredgecolor=FONDO, markeredgewidth=1)
        ax.plot([r.corr_por_mil_tokens_punt, r.por_mil_tokens_punt], [i + 0.18, i + 0.18],
                color=REJILLA, linewidth=1.5, zorder=1)
        ax.plot(r.por_mil_tokens_punt, i + 0.18, "o", color=AZUL, markersize=6,
                markeredgecolor=FONDO, markeredgewidth=1, zorder=2)
        ax.plot(r.corr_por_mil_tokens_punt, i + 0.18, "o", color=AQUA, markersize=6,
                markeredgecolor=FONDO, markeredgewidth=1, zorder=2)
    ax.set_yticks(range(len(t)), [nombres[s] for s in t.seccion])
    ax.set_xlabel("préstamos por mil tokens")
    ejes_limpios(ax)
    ax.set_xlim(0, 5.6)
    from matplotlib.lines import Line2D
    ley = [Line2D([], [], marker="o", color=AZUL, linestyle="", label="nuestro, en bruto"),
           Line2D([], [], marker="o", color=AQUA, linestyle="", label="nuestro, corregido por precisión"),
           Line2D([], [], marker="o", color=NARANJA, linestyle="", label="Lázaro (punto o rango de secciones)")]
    ax.legend(handles=ley, loc="lower right", frameon=False, fontsize=8)
    fig.savefig(OUT / "r04_secciones_vs_lazaro.png")
    plt.close(fig)


# ------------------------------------------------------------ 5. medios
def fig_medios():
    t = pd.read_csv(DIR / "densidad_por_medio.csv", encoding="utf-8-sig")
    nombres = {"tvazteca": "TV Azteca", "cronica": "La Crónica", "sdpnoticias": "SDP Noticias",
               "milenio": "Milenio", "elfinanciero": "El Financiero", "heraldo": "El Heraldo",
               "excelsior": "Excélsior", "publimetro": "Publimetro", "larazon": "La Razón",
               "24horas": "24 Horas", "proceso": "Proceso", "aristegui": "Aristegui Noticias"}
    t = t.sort_values("por_mil_tokens_punt").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(6.3, 3.6))
    for i, r in t.iterrows():
        ax.plot([r.coalas_por_mil_tokens_punt, r.por_mil_tokens_punt], [i, i], color=REJILLA,
                linewidth=1.5, zorder=1)
        for x, c in ((r.por_mil_tokens_punt, AZUL), (r.corr_por_mil_tokens_punt, AQUA),
                     (r.coalas_por_mil_tokens_punt, NARANJA)):
            ax.plot(x, i, "o", color=c, markersize=6, markeredgecolor=FONDO,
                    markeredgewidth=1, zorder=2)
    ax.set_yticks(range(len(t)), [nombres[m] for m in t.medio])
    ax.set_xlabel("préstamos por mil tokens")
    ax.set_xlim(0, 3.4)
    ejes_limpios(ax)
    from matplotlib.lines import Line2D
    ley = [Line2D([], [], marker="o", color=AZUL, linestyle="", label="en bruto"),
           Line2D([], [], marker="o", color=AQUA, linestyle="", label="corregido (TP + asimilado)"),
           Line2D([], [], marker="o", color=NARANJA, linestyle="", label="corregido, sin asimilados")]
    ax.legend(handles=ley, loc="lower right", frameon=False, fontsize=8)
    fig.savefig(OUT / "r05_densidad_por_medio.png")
    plt.close(fig)


# ------------------------------------------------------------ 6. top 20
def fig_top20():
    t = pd.read_csv(DIR / "top20_lemas.csv", encoding="utf-8-sig")
    t = t.iloc[::-1].reset_index(drop=True)
    en_lz = t.rango_lazaro.notna()
    fig, ax = plt.subplots(figsize=(6.3, 4.4))
    ax.barh(range(len(t)), t.n, color=[AZUL if e else GRIS for e in en_lz], height=0.66)
    for i, r in t.iterrows():
        extra = f"   (Lázaro: {int(r.rango_lazaro)}.º)" if pd.notna(r.rango_lazaro) else ""
        ax.text(r.n + 6, i, f"{int(r.n)}{extra}", va="center", fontsize=7.5, color=TINTA)
    ax.set_yticks(range(len(t)), [f"*{l}*".strip("*") for l in t.lema])
    ax.set_xlabel("apariciones en el corpus (12,526 en total)")
    ax.set_xlim(0, t.n.max() * 1.35)
    ejes_limpios(ax)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=AZUL, label="también en el top 20 de Lázaro"),
                       Patch(color=GRIS, label="solo en nuestro top 20")],
              loc="lower right", frameon=False, fontsize=8)
    fig.savefig(OUT / "r06_top20_lemas.png")
    plt.close(fig)


# ------------------------------------------------------------ copias de P2 a P5
COPIAS = {
    "p2_zipf.png": PROC / "resultados" / "figuras" / "04_zipf.png",
    "p2_heaps.png": PROC / "resultados" / "figuras" / "05_heaps.png",
    "p2_entropia.png": PROC / "resultados" / "figuras" / "07_entropia.png",
    "p2_h2.png": PROC / "resultados" / "figuras" / "10_anglicismos_h2.png",
    "p3_morfologia.png": PROC / "resultados_p3" / "figuras" / "08_candidatos_morfologia.png",
    "p3_tiempos.png": PROC / "resultados_p3" / "figuras" / "07_tiempos_verbales.png",
    "p4_complejidad.png": PROC / "resultados_p4" / "figuras" / "04_complejidad_por_grupo.png",
    "p4_prestamos.png": PROC / "resultados_p4" / "figuras" / "06_sintaxis_prestamos.png",
    "p5_proyeccion.png": PROC / "resultados_p5" / "figuras" / "01_proyeccion_documentos.png",
    "p5_equivalente.png": PROC / "resultados_p5" / "figuras" / "05_prestamo_vs_equivalente.png",
    "p5_bert.png": PROC / "resultados_p5" / "figuras" / "06_bert_contextual.png",
}

if __name__ == "__main__":
    m = etiquetas_finales()
    fig_etiquetas(m)
    fig_precision(m)
    fig_pylazaro()
    fig_secciones()
    fig_medios()
    fig_top20()
    for dst, src in COPIAS.items():
        shutil.copy(src, OUT / dst)
    print("\n".join(sorted(p.name for p in OUT.glob("*.png"))))
