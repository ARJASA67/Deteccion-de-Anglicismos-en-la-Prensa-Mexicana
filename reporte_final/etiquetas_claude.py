"""
etiquetas_claude.py
===================
Preetiquetado manual (hecho por Claude leyendo cada oracion) de la muestra
de precision. Escribe las columnas etiqueta_claude y nota de
muestra_precision.csv y resume la precision. La etiqueta definitiva es
etiqueta_arturo: si esta vacia, se usa la de Claude.

Criterio (el del avance, seccion 2): un anglicismo no asimilado es una
palabra de origen ingles que entra al discurso en espanol conservando la
grafia original.

Etiquetas
    TP              anglicismo no asimilado usado dentro de discurso en espanol
    asimilado       (solo Arturo) conserva la grafia inglesa, pero ya esta
                    integrado al espanol (chat, rock, set, chip, software).
                    Cuenta como acierto en la precision principal (definicion
                    ortografica del avance) y como error en la precision
                    estilo COALAS/Lazaro.
    nombre_propio   persona, lugar, marca, empresa, titulo de obra, evento, sigla
    cambio_codigo   palabra de un pasaje en ingles (cita, tuit, frase completa)
    frontera        anglicismo real, pero el token es solo un pedazo
                    (pop-punk, kick-off, pick-up, tie-break)
    fragmento       pedazo de URL, usuario, hashtag o error de tokenizacion
    palabra_espanola  palabra patrimonial espanola (deshacer, rickettsiosis)
    adaptado        prestamo ya adaptado a la ortografia o morfologia espanola
                    (hackear, hackeo, overol, demo)
    otro_idioma     prestamo de otra lengua, sobre todo galicismos
                    (boutique, vedette, ballet, amateur)

Nota "DLE?" = el DLE posiblemente la registra en redonda; con el criterio
de COALAS (asimilada si el DLE la trae sin cursiva) no contaria. Verificar.
"""

from pathlib import Path

import numpy as np
import pandas as pd

RUTA = Path(__file__).resolve().parent / "muestra_precision.csv"

DLE = "DLE? posible asimilado en redonda (criterio COALAS: no contaria)"
GAL = "galicismo"
TIT = "titulo de obra"
MW = "parte de un prestamo multipalabra"

E = {
    # ---------------- alto · lista
    "P177": ("TP", ""), "P198": ("TP", ""),
    "P281": ("TP", DLE), "P294": ("TP", DLE),
    "P003": ("TP", DLE), "P212": ("TP", DLE),
    "P008": ("TP", ""), "P200": ("TP", ""),
    "P089": ("TP", DLE), "P195": ("TP", "genero en nombre de categoria; " + DLE),
    "P162": ("nombre_propio", "The Washington Post"),
    "P263": ("nombre_propio", TIT),
    "P181": ("TP", ""), "P253": ("TP", ""),
    "P033": ("TP", DLE), "P059": ("nombre_propio", "marca Ring"),
    "P066": ("TP", DLE), "P224": ("TP", DLE),
    "P082": ("TP", DLE), "P107": ("TP", DLE),
    "P030": ("nombre_propio", "nombre del evento"),
    "P095": ("TP", "show run como sustantivo comun; " + MW),
    "P088": ("TP", ""), "P235": ("TP", ""),
    "P036": ("TP", ""), "P062": ("cambio_codigo", "tuit en ingles"),
    "P139": ("TP", DLE), "P249": ("nombre_propio", "titulo de cancion"),
    # ---------------- bajo · lista
    "P208": ("TP", ""), "P053": ("TP", ""),
    "P216": ("otro_idioma", GAL + "; llega al golf via ingles"),
    "P271": ("otro_idioma", GAL + "; en DLE"),
    "P065": ("nombre_propio", "International Football Association Board"),
    "P251": ("nombre_propio", TIT),
    "P011": ("TP", ""),
    "P039": ("nombre_propio", "MasterChef Celebrity"),
    "P173": ("TP", ""),
    "P061": ("cambio_codigo", "texto promocional en ingles"),
    "P215": ("cambio_codigo", "tuit en ingles"),
    "P078": ("fragmento", "URL"),
    "P126": ("TP", "head-up display; " + MW),
    "P087": ("TP", ""), "P013": ("TP", ""), "P045": ("TP", ""), "P236": ("TP", ""),
    "P278": ("nombre_propio", "nombre de gesto del videojuego"),
    "P189": ("nombre_propio", "producto Shark Glam"),
    "P102": ("nombre_propio", "Ueno Holding"),
    "P094": ("nombre_propio", "Cimarron Jeans"),
    "P038": ("TP", ""), "P163": ("TP", ""),
    "P169": ("nombre_propio", "titulo de cancion"),
    "P259": ("nombre_propio", TIT),
    "P101": ("TP", ""), "P270": ("TP", ""), "P120": ("TP", ""),
    "P256": ("TP", ""), "P092": ("TP", ""), "P025": ("TP", ""),
    "P068": ("adaptado", "overol < overall"),
    "P164": ("TP", "ping pong; " + MW),
    "P230": ("cambio_codigo", "tuit en ingles"),
    "P032": ("TP", ""),
    "P243": ("nombre_propio", "Velas Resorts"),
    "P213": ("TP", ""), "P219": ("TP", ""), "P148": ("TP", ""),
    "P277": ("cambio_codigo", "cita en ingles"),
    "P261": ("TP", "tenis para skate, con mayuscula de titulo de producto"),
    "P147": ("TP", ""),
    "P099": ("TP", "lista de palabras clave"),
    "P043": ("cambio_codigo", "cita en ingles"),
    "P157": ("TP", ""), "P202": ("TP", ""), "P041": ("TP", DLE),
    "P296": ("TP", ""), "P190": ("TP", ""),
    # ---------------- bajo · patron
    "P151": ("TP", "tight end; " + MW),
    "P264": ("cambio_codigo", "cita en ingles"),
    "P048": ("TP", ""), "P174": ("TP", ""),
    "P085": ("fragmento", "URL"),
    "P290": ("nombre_propio", "titulo de cancion"),
    "P220": ("nombre_propio", "persona"),
    "P227": ("cambio_codigo", "cita en ingles"),
    "P292": ("nombre_propio", "Jenson Button"),
    "P076": ("nombre_propio", "Ching-Lung Cheung"),
    "P297": ("cambio_codigo", "cita en ingles"),
    "P084": ("fragmento", "tokenizacion parte Łęcka (la ę no entra en RE_TOKEN)"),
    "P020": ("TP", ""),
    "P250": ("nombre_propio", "Dock School"),
    "P170": ("cambio_codigo", "tuit en ingles"),
    "P037": ("cambio_codigo", "cita en ingles"),
    "P007": ("nombre_propio", "Nintendo eShop"),
    "P140": ("TP", "featuring en creditos musicales"),
    "P260": ("adaptado", "morfologia espanola -ear"),
    "P257": ("adaptado", "morfologia espanola"),
    "P115": ("nombre_propio", "Al-Ittihad"),
    "P040": ("TP", "kilowatt; forma espanola kilovatio"),
    "P255": ("nombre_propio", TIT),
    "P070": ("nombre_propio", "nombre de gira"),
    "P184": ("nombre_propio", "estandar Matter"),
    "P289": ("nombre_propio", TIT),
    "P086": ("nombre_propio", "apodo"),
    "P131": ("cambio_codigo", "tuit en ingles"),
    "P056": ("palabra_espanola", "termino medico espanol"),
    "P159": ("nombre_propio", "marca A-Sha"),
    "P226": ("nombre_propio", "nombre de funcion"),
    "P109": ("TP", ""),
    "P083": ("cambio_codigo", "cita en ingles"),
    "P024": ("TP", ""),
    "P143": ("nombre_propio", "banda"),
    "P127": ("nombre_propio", "artista"),
    "P237": ("fragmento", "URL"),
    "P133": ("TP", ""),
    "P299": ("cambio_codigo", "tuit en ingles"),
    "P077": ("cambio_codigo", "cita en ingles"),
    "P035": ("cambio_codigo", "cita en ingles"),
    "P149": ("fragmento", "tokenizacion parte palabra hawaiana"),
    "P057": ("nombre_propio", TIT),
    "P091": ("cambio_codigo", "mensaje de error citado en ingles"),
    "P044": ("nombre_propio", "organizacion"),
    "P201": ("nombre_propio", "videojuego"),
    "P112": ("nombre_propio", "persona"),
    "P188": ("TP", ""),
    "P021": ("nombre_propio", "Microsoft Word"),
    # ---------------- medio · lista
    "P209": ("nombre_propio", "videojuego Ace Combat"),
    "P028": ("cambio_codigo", "texto en ingles"),
    "P179": ("otro_idioma", GAL + "; llega al deporte via ingles"),
    "P121": ("TP", DLE),
    "P153": ("otro_idioma", GAL),
    "P074": ("TP", ""), "P282": ("TP", ""),
    "P132": ("palabra_espanola", "casual espanol; el sentido de relacion informal puede ser calco"),
    "P018": ("TP", DLE), "P176": ("TP", DLE), "P254": ("TP", ""), "P168": ("TP", ""),
    "P051": ("adaptado", "demo en DLE; ademas juego-demo"),
    "P245": ("TP", "draft como evento, con mayuscula"),
    "P288": ("nombre_propio", "Vanity Fair"),
    "P031": ("nombre_propio", "Full Play"),
    "P116": ("TP", ""), "P110": ("TP", ""), "P064": ("TP", ""), "P146": ("TP", ""),
    "P161": ("cambio_codigo", "cita en ingles"),
    "P080": ("nombre_propio", "titulo de evento"),
    "P165": ("TP", ""), "P218": ("TP", ""),
    "P267": ("nombre_propio", "Football Manager"),
    "P223": ("nombre_propio", "Facebook Marketplace"),
    "P124": ("nombre_propio", TIT),
    "P207": ("nombre_propio", "BC Partners"),
    "P204": ("TP", ""), "P123": ("TP", ""),
    "P097": ("frontera", "pop-punk"),
    "P210": ("TP", "sustantivo comun con mayuscula"),
    "P106": ("nombre_propio", "Rally Dakar"),
    "P242": ("TP", DLE), "P019": ("TP", DLE), "P002": ("TP", ""), "P287": ("TP", DLE),
    "P191": ("nombre_propio", "empresa Spot2"),
    "P130": ("TP", ""), "P276": ("TP", ""),
    "P272": ("TP", "stand up; " + MW),
    "P286": ("nombre_propio", "empresa"),
    "P081": ("TP", ""),
    "P136": ("nombre_propio", "producto CHESS Suite"),
    "P187": ("nombre_propio", "empresa e-Ticket"),
    "P141": ("TP", ""), "P252": ("TP", ""), "P071": ("TP", ""),
    "P265": ("TP", "texto de inserto 'Cargando tweet'"),
    # ---------------- medio · patron
    "P009": ("nombre_propio", TIT),
    "P006": ("nombre_propio", "banda"),
    "P138": ("TP", ""), "P122": ("TP", ""),
    "P063": ("nombre_propio", "Supernova Boxing"),
    "P058": ("TP", ""),
    "P137": ("palabra_espanola", "des-hacer: el patron sh cruza la frontera de prefijo"),
    "P050": ("TP", ""),
    "P096": ("nombre_propio", TIT),
    "P142": ("adaptado", "morfologia espanola"),
    "P273": ("cambio_codigo", "tuit en ingles"),
    "P069": ("TP", ""),
    "P275": ("fragmento", "cadena suelta"),
    "P295": ("nombre_propio", "Mette-Marit"),
    "P180": ("TP", ""),
    "P090": ("nombre_propio", "Paddock Club"),
    "P103": ("frontera", "pick-up"),
    "P128": ("nombre_propio", "personaje"),
    "P118": ("nombre_propio", "Human Rights Watch"),
    "P158": ("nombre_propio", "escala Saffir-Simpson"),
    "P284": ("TP", ""), "P073": ("TP", ""),
    "P234": ("otro_idioma", GAL),
    "P246": ("cambio_codigo", "cita en ingles"),
    "P108": ("TP", "dark wave; " + MW),
    "P241": ("nombre_propio", "titulo de gira; Win es nombre de persona"),
    "P014": ("cambio_codigo", "tuit en ingles"),
    # ---------------- unico · lista
    "P291": ("TP", ""), "P193": ("TP", ""), "P279": ("TP", ""), "P152": ("TP", ""),
    "P022": ("TP", ""), "P000": ("TP", "hat trick; " + MW),
    "P060": ("TP", "home office; " + MW), "P175": ("TP", ""),
    "P228": ("nombre_propio", "titulo de obra de ballet"),
    "P171": ("TP", ""), "P029": ("TP", ""), "P093": ("TP", ""),
    "P258": ("TP", ""), "P119": ("TP", ""), "P194": ("TP", ""), "P144": ("TP", ""),
    "P244": ("frontera", "tie-break"),
    "P231": ("nombre_propio", "Briefing.com"),
    "P105": ("nombre_propio", "Broker Mexico"),
    "P113": ("nombre_propio", "Los Bunkers"),
    "P247": ("cambio_codigo", "cita en ingles"),
    "P172": ("nombre_propio", "nombre de modo del vehiculo"),
    "P012": ("nombre_propio", "Simonides de Ceos"),
    "P017": ("TP", ""), "P229": ("TP", "cookie stuffing; " + MW),
    "P015": ("TP", "genero dentro de un apodo"),
    "P004": ("TP", DLE),
    "P155": ("nombre_propio", TIT),
    "P269": ("TP", ""),
    "P052": ("nombre_propio", TIT),
    "P239": ("cambio_codigo", "tuit en ingles"),
    "P047": ("frontera", "kick-off"),
    "P156": ("TP", ""), "P203": ("TP", ""),
    "P160": ("nombre_propio", "nombre de ley"),
    "P100": ("TP", DLE), "P262": ("TP", DLE), "P114": ("TP", ""),
    "P192": ("TP", "forma espanola champu"),
    "P205": ("TP", "skates = patinadores"),
    "P010": ("nombre_propio", "empresa"),
    "P199": ("TP", ""),
    "P046": ("TP", "sustantivo comun en mayusculas de formato"),
    "P222": ("nombre_propio", "artista"),
    "P072": ("nombre_propio", "nombre de programa"),
    "P023": ("nombre_propio", TIT),
    "P005": ("TP", "hat trick; " + MW),
    "P049": ("TP", ""), "P034": ("TP", ""),
    # ---------------- unico · patron
    "P211": ("nombre_propio", "persona"),
    "P055": ("fragmento", "usuario de X"),
    "P185": ("nombre_propio", "lugar"),
    "P104": ("nombre_propio", "persona"),
    "P111": ("nombre_propio", "persona"),
    "P183": ("nombre_propio", TIT),
    "P027": ("nombre_propio", "Dashiell Hammett"),
    "P233": ("nombre_propio", "persona"),
    "P232": ("palabra_espanola", "des-hidratadores: patron sh"),
    "P145": ("nombre_propio", "titulo de cancion"),
    "P266": ("nombre_propio", "artista"),
    "P274": ("fragmento", "usuario de X"),
    "P166": ("nombre_propio", "lugar"),
    "P293": ("nombre_propio", "marca"),
    "P098": ("nombre_propio", "lugar"),
    "P001": ("nombre_propio", "nombre de tecnica del videojuego"),
    "P054": ("nombre_propio", "lugar"),
    "P079": ("TP", "sal kosher"),
    "P134": ("nombre_propio", TIT),
    "P268": ("nombre_propio", "titulo de cancion"),
    "P125": ("nombre_propio", "persona"),
    "P206": ("nombre_propio", "persona"),
    "P135": ("nombre_propio", "persona"),
    "P225": ("nombre_propio", "lugar ficticio"),
    "P117": ("nombre_propio", "persona"),
    "P240": ("cambio_codigo", "tuit en ingles"),
    "P016": ("cambio_codigo", "desarrollo en ingles de la sigla FPSO"),
    "P178": ("fragmento", "URL"),
    "P217": ("nombre_propio", "persona"),
    "P186": ("nombre_propio", "persona"),
    "P042": ("nombre_propio", "persona"),
    "P150": ("cambio_codigo", "cita en ingles"),
    "P154": ("TP", ""),
    "P197": ("nombre_propio", "lugar ficticio"),
    "P067": ("TP", "data scraping; " + MW),
    "P283": ("nombre_propio", "persona"),
    "P196": ("nombre_propio", "lugar"),
    "P075": ("nombre_propio", "sigla"),
    "P026": ("nombre_propio", "persona"),
    "P285": ("nombre_propio", "titulo de taller, en japones"),
    "P238": ("nombre_propio", "persona"),
    "P129": ("TP", ""),
    "P167": ("cambio_codigo", "cita en ingles"),
    "P214": ("nombre_propio", "banda"),
    "P298": ("TP", "dentro de una cita en espanol"),
    "P248": ("nombre_propio", "titulo de cancion"),
    "P182": ("cambio_codigo", "cita en ingles"),
    "P221": ("nombre_propio", TIT),
    "P280": ("nombre_propio", "persona"),
}


ACIERTO = {"TP", "asimilado"}   # precision principal (definicion del avance)
ACIERTO_COALAS = {"TP"}         # estilo COALAS/Lazaro: sin asimilados


def precision(m, col, w=None, aciertos=ACIERTO):
    ok = m[col].isin(aciertos).astype(float)
    if w is None:
        return ok.mean()
    return (ok * m[w]).sum() / m[w].sum()


def main():
    m = pd.read_csv(RUTA, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    faltan = sorted(set(m.id_muestra) - set(E))
    sobran = sorted(set(E) - set(m.id_muestra))
    if faltan or sobran:
        raise SystemExit(f"Faltan: {faltan}\nSobran: {sobran}")

    m["etiqueta_claude"] = m.id_muestra.map(lambda i: E[i][0])
    m["nota"] = m.id_muestra.map(lambda i: E[i][1])
    m.to_csv(RUTA, index=False, encoding="utf-8-sig")

    m["final"] = [a or c for a, c in zip(m.etiqueta_arturo, m.etiqueta_claude)]
    for c in ("peso_tokens", "peso_tipos"):
        m[c] = m[c].astype(float)
    m["relajada"] = m.final.isin(ACIERTO | {"frontera"}).map({True: "TP", False: ""})

    print(f"Etiquetas ({len(m)}):")
    print(m.final.value_counts().to_string())
    print(f"\nEtiquetas de Arturo capturadas: {(m.etiqueta_arturo != '').sum()}")
    print(f"\nPrecision estricta en bruto:     {precision(m, 'final'):.3f}")
    print(f"Precision relajada (+frontera):  {precision(m, 'relajada'):.3f}")
    print(f"Ponderada por tokens:            {precision(m, 'final', 'peso_tokens'):.3f}")
    print(f"Ponderada por tipos:             {precision(m, 'final', 'peso_tipos'):.3f}")
    print("Estilo COALAS (sin asimilados):  "
          f"bruto {precision(m, 'final', aciertos=ACIERTO_COALAS):.3f} · "
          f"tokens {precision(m, 'final', 'peso_tokens', ACIERTO_COALAS):.3f} · "
          f"tipos {precision(m, 'final', 'peso_tipos', ACIERTO_COALAS):.3f}")
    print("\nPor estrato y origen:")
    t = (m.assign(tp=m.final.isin(ACIERTO))
           .groupby(["estrato", "origen"]).tp.agg(["mean", "size"]))
    print(t.round(3).to_string())
    print("\nPor estrato:")
    print(m.assign(tp=m.final.isin(ACIERTO)).groupby("estrato").tp.mean().round(3).to_string())
    print("\nAcuerdo sugerencia automatica vs etiqueta de Claude: "
          f"{(m.etiqueta_sugerida == m.etiqueta_claude).mean():.3f}")

    # IC 95 % por bootstrap estratificado (se remuestrea dentro de cada celda)
    rng = np.random.default_rng(42)
    celdas = [g for _, g in m.groupby(["estrato", "origen"])]
    b = {"bruto": [], "tokens": [], "tipos": [], "coalas_bruto": [], "coalas_tokens": []}
    for _ in range(5000):
        s = pd.concat([g.sample(len(g), replace=True, random_state=rng.integers(1 << 31))
                       for g in celdas])
        b["bruto"].append(precision(s, "final"))
        b["tokens"].append(precision(s, "final", "peso_tokens"))
        b["tipos"].append(precision(s, "final", "peso_tipos"))
        b["coalas_bruto"].append(precision(s, "final", aciertos=ACIERTO_COALAS))
        b["coalas_tokens"].append(precision(s, "final", "peso_tokens", ACIERTO_COALAS))
    print("\nIC 95 % (bootstrap estratificado, 5,000 remuestras):")
    for k, v in b.items():
        lo, hi = np.percentile(v, [2.5, 97.5])
        print(f"  {k:<14} [{lo:.3f}, {hi:.3f}]")

    p_tok = precision(m, "final", "peso_tokens")
    lo, hi = np.percentile(b["tokens"], [2.5, 97.5])
    print(f"\nDensidad corregida por precision: 2.16 x {p_tok:.3f} = "
          f"{2.16 * p_tok:.2f} por mil [{2.16 * lo:.2f}, {2.16 * hi:.2f}]")
    p_c = precision(m, "final", "peso_tokens", ACIERTO_COALAS)
    lo, hi = np.percentile(b["coalas_tokens"], [2.5, 97.5])
    print(f"Estilo COALAS: 2.16 x {p_c:.3f} = {2.16 * p_c:.2f} por mil "
          f"[{2.16 * lo:.2f}, {2.16 * hi:.2f}]")


if __name__ == "__main__":
    main()
