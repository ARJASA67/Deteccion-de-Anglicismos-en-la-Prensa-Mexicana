"""
muestra_precision.py
====================
Auditoria de precision del detector por reglas (lexico_anglicismos.py),
siguiendo el diseno de la auditoria del Observatorio Lazaro: muestra
estratificada por frecuencia del tipo, un acierto por forma distinta.

1. Vuelve a correr el detector sobre texto_norm exactamente como el
   cuaderno 01 (mismo RE_TOKEN, mismos nombres propios aprendidos) y
   guarda, por acierto, la oracion donde aparece.
2. Comprueba que el total coincide con el de P1/P2 (12,526).
3. Saca ~300 aciertos estratificados por frecuencia de la forma
   (unico / bajo / medio / alto) y por origen (lista / patron).
4. Preetiqueta con pistas automaticas; la etiqueta definitiva la pone
   una persona (columnas etiqueta_claude y etiqueta_arturo).
5. Saca ademas una muestra aleatoria de oraciones para estimar el
   recall contra pylazaro (correr_pylazaro.py).

Salidas en reporte_final/:
    aciertos_detector.pkl          todos los aciertos con su oracion (uso local)
    muestra_precision.csv          ~300 aciertos para etiquetar
    muestra_recall_oraciones.csv   oraciones al azar para el recall

Uso:
    .venv\\Scripts\\python reporte_final\\muestra_precision.py
"""

import pickle
import re
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

import lexico_anglicismos as lex  # noqa: E402

PKL = RAIZ / "corpus_prensa_mx_v2" / "procesado" / "corpus_procesado.pkl"
SALIDA = RAIZ / "reporte_final"

SEMILLA = 42
TOTAL_ESPERADO = 12_526
TAM_MUESTRA = 300
ACIERTOS_POR_FORMA_ALTO = 2      # el estrato alto tiene solo 14 formas
ORACIONES_RECALL_POR_GRUPO = 1_000

# Mismo tokenizador que el cuaderno 01 (celda "Conteo por documento")
RE_TOKEN = re.compile(r"[a-záéíóúüñA-ZÁÉÍÓÚÜÑ']+")

# Palabras funcionales del ingles: si rodean al acierto, es probable que sea
# una cita o un cambio de codigo y no un prestamo insertado en espanol.
FUNCIONALES_EN = set("""
the of and to in is are was were be been it its this that these those with
for on at by from as or not you your we our they their he she his her i my me
what how when where why who will would can could should do does did have has
had just about all so if but no yes get got let don't i'm it's we're you're
""".split())

ESTRATOS = [("unico", 1, 1), ("bajo", 2, 10), ("medio", 11, 100),
            ("alto", 101, 10**9)]


def estrato_de(n):
    for nombre, lo, hi in ESTRATOS:
        if lo <= n <= hi:
            return nombre
    raise ValueError(n)


# --------------------------------------------------------------------------
# 1. Deteccion con la oracion
# --------------------------------------------------------------------------

def spans_oraciones(texto, oraciones):
    """Ubica cada oracion dentro de texto_norm (busqueda secuencial)."""
    inicios, finales, cursor, perdidas = [], [], 0, 0
    for o in oraciones:
        o = str(o).strip()
        if not o:
            continue
        k = texto.find(o, cursor)
        if k < 0:
            k = texto.find(o)
        if k < 0:
            perdidas += 1
            continue
        inicios.append(k)
        finales.append(k + len(o))
        cursor = k + len(o)
    orden = np.argsort(inicios)
    return ([inicios[i] for i in orden], [finales[i] for i in orden],
            [i for i in orden], perdidas)


def oracion_de(texto, pos, ini, fin, oraciones_validas):
    j = bisect_right(ini, pos) - 1
    if j >= 0 and pos < fin[j]:
        return texto[ini[j]:fin[j]], ini[j], True
    # respaldo: ventana alrededor del acierto
    a = max(0, pos - 200)
    b = min(len(texto), pos + 200)
    return texto[a:b], a, False


def detectar_todo(df):
    filas = []
    sin_oracion = 0
    for doc in df.itertuples():
        texto = str(doc.texto_norm or "")
        oraciones = [str(o).strip() for o in (doc.oraciones or []) if str(o).strip()]
        ini, fin, _, _ = spans_oraciones(texto, oraciones)
        n_doc = 0
        for m in RE_TOKEN.finditer(texto):
            w = m.group(0)
            es, razon = lex.clasificar(w)
            if not es:
                continue
            n_doc += 1
            oracion, base, ok = oracion_de(texto, m.start(), ini, fin, oraciones)
            sin_oracion += not ok
            filas.append({
                "doc_id": doc.id,
                "medio": doc.medio,
                "seccion": doc.seccion,
                "grupo": doc.grupo,
                "token": w,
                "forma": w.lower(),
                "razon": razon,
                "origen": razon.split(":")[0],
                "inicio_en_oracion": m.start() - base,
                "oracion": oracion,
                "oracion_encontrada": ok,
            })
        if n_doc != doc.n_anglicismos:
            raise SystemExit(f"Documento {doc.id}: {n_doc} aciertos aqui "
                             f"contra {doc.n_anglicismos} en el pickle")
    return pd.DataFrame(filas), sin_oracion


# --------------------------------------------------------------------------
# 2. Pistas para preetiquetar
# --------------------------------------------------------------------------

def pistas(fila):
    o, k, tok = fila.oracion, fila.inicio_en_oracion, fila.token
    antes = o[max(0, k - 12):k]
    despues = o[k + len(tok):k + len(tok) + 12]
    p = []

    if re.search(r"(https?://|www\.|[@#/\\.]|\w-)$", antes) or re.match(r"^(-\w|\.\w|/|@)", despues):
        p.append("fragmento")
    if tok[0].isupper() and k > 0 and not re.search(r"[.!?¿¡:\"“«]\s*$", antes):
        p.append("mayuscula_interior")
    if tok.isupper() and len(tok) > 1:
        p.append("todo_mayusculas")
    if re.search(r"[\"“«']\s*$", antes) or re.match(r"^\s*[\"”»']", despues):
        p.append("entre_comillas")

    vecinos = [w.lower() for w in RE_TOKEN.findall(o[max(0, k - 60):k])][-4:]
    vecinos += [w.lower() for w in RE_TOKEN.findall(o[k + len(tok):k + len(tok) + 60])][:4]
    n_en = sum(w in FUNCIONALES_EN for w in vecinos)
    if tok.lower() in FUNCIONALES_EN or n_en >= 2:
        p.append("contexto_ingles")
    return ";".join(p)


def etiqueta_sugerida(p):
    if "fragmento" in p:
        return "fragmento"
    if "contexto_ingles" in p:
        return "cambio_codigo"
    if "mayuscula_interior" in p or "todo_mayusculas" in p:
        return "nombre_propio"
    return "TP"


def marcar(oracion, k, tok):
    return oracion[:k] + "[[" + tok + "]]" + oracion[k + len(tok):]


# --------------------------------------------------------------------------
# 3. Muestreo estratificado
# --------------------------------------------------------------------------

def cuotas(disponibles, total):
    """Reparte 'total' entre celdas sin pasarse de lo disponible en cada una."""
    q = {c: 0 for c in disponibles}
    resto = total
    abiertas = [c for c in disponibles if disponibles[c] > 0]
    while resto > 0 and abiertas:
        parte = max(1, resto // len(abiertas))
        for c in list(abiertas):
            dar = min(parte, disponibles[c] - q[c], resto)
            q[c] += dar
            resto -= dar
            if q[c] >= disponibles[c]:
                abiertas.remove(c)
            if resto == 0:
                break
    return q


def muestrear(aciertos, rng):
    frec = aciertos["forma"].value_counts()
    aciertos = aciertos.assign(frec_forma=aciertos["forma"].map(frec))
    aciertos["estrato"] = aciertos["frec_forma"].map(estrato_de)

    formas = (aciertos.groupby("forma")
              .agg(estrato=("estrato", "first"), origen=("origen", "first"))
              .reset_index())

    # celdas = estrato x origen; capacidad en aciertos (no en formas)
    porcion = {}
    for (e, o), g in formas.groupby(["estrato", "origen"]):
        por_forma = ACIERTOS_POR_FORMA_ALTO if e == "alto" else 1
        porcion[(e, o)] = (len(g), por_forma)

    # el estrato alto entra completo; el resto se reparte parejo
    fijos = {c: n * k for c, (n, k) in porcion.items() if c[0] == "alto"}
    libres = {c: n for c, (n, k) in porcion.items() if c[0] != "alto"}
    q = cuotas(libres, TAM_MUESTRA - sum(fijos.values()))
    q.update(fijos)

    elegidos = []
    for (e, o), n_aciertos in sorted(q.items()):
        n_formas, por_forma = porcion[(e, o)]
        g = formas[(formas.estrato == e) & (formas.origen == o)]
        n_sel = min(n_formas, n_aciertos // por_forma)
        sel = g.sample(n=n_sel, random_state=rng.integers(1 << 31))["forma"]
        for f in sel:
            ocurr = aciertos[aciertos.forma == f]
            k = min(por_forma, len(ocurr))
            elegidos.append(ocurr.sample(n=k, random_state=rng.integers(1 << 31)))
    m = pd.concat(elegidos).reset_index(drop=True)

    # peso de cada acierto para reponderar la precision al corpus
    tokens_celda = aciertos.groupby(["estrato", "origen"]).size()
    tipos_celda = formas.groupby(["estrato", "origen"]).size()
    n_celda = m.groupby(["estrato", "origen"]).size()
    clave = list(zip(m.estrato, m.origen))
    m["peso_tokens"] = [tokens_celda[c] / n_celda[c] for c in clave]
    m["peso_tipos"] = [tipos_celda[c] / n_celda[c] for c in clave]
    return m, q, porcion


# --------------------------------------------------------------------------
# 4. Oraciones al azar para el recall
# --------------------------------------------------------------------------

def muestra_recall(df, rng):
    filas = []
    for doc in df.itertuples():
        for i, o in enumerate(doc.oraciones or []):
            o = str(o).strip()
            if len(RE_TOKEN.findall(o)) >= 5:
                filas.append((doc.id, doc.medio, doc.seccion, doc.grupo, i, o))
    todas = pd.DataFrame(filas, columns=["doc_id", "medio", "seccion", "grupo",
                                         "n_oracion", "oracion"])
    partes = [g.sample(n=ORACIONES_RECALL_POR_GRUPO,
                       random_state=rng.integers(1 << 31))
              for _, g in todas.groupby("grupo")]
    r = pd.concat(partes).reset_index(drop=True)

    def nuestro(o):
        hs = [w.lower() for w in RE_TOKEN.findall(o) if lex.clasificar(w)[0]]
        return "|".join(hs)

    r["detector"] = r["oracion"].map(nuestro)
    r.insert(0, "id_oracion", [f"R{i:04d}" for i in range(len(r))])
    return r, len(todas)


# --------------------------------------------------------------------------

def main():
    rng = np.random.default_rng(SEMILLA)

    with open(PKL, "rb") as fh:
        paquete = pickle.load(fh)
    df = paquete["df"]
    lex.NOMBRES_PROPIOS.clear()
    lex.NOMBRES_PROPIOS.update(paquete["nombres_propios"])
    print(f"Notas: {len(df):,} · nombres propios heredados: {len(lex.NOMBRES_PROPIOS):,}")

    aciertos, sin_oracion = detectar_todo(df)
    print(f"Aciertos: {len(aciertos):,} (esperado {TOTAL_ESPERADO:,}) · "
          f"formas: {aciertos.forma.nunique():,} · "
          f"sin oracion ubicada (ventana de respaldo): {sin_oracion}")
    if len(aciertos) != TOTAL_ESPERADO:
        raise SystemExit("El total no coincide con P1/P2; no se sigue.")
    aciertos.to_pickle(SALIDA / "aciertos_detector.pkl")

    m, q, porcion = muestrear(aciertos, rng)
    m["pistas"] = m.apply(pistas, axis=1)
    m["etiqueta_sugerida"] = m["pistas"].map(etiqueta_sugerida)
    m["oracion_marcada"] = [marcar(o, k, t) for o, k, t in
                            zip(m.oracion, m.inicio_en_oracion, m.token)]
    m = m.sample(frac=1, random_state=SEMILLA).reset_index(drop=True)  # orden ciego
    m.insert(0, "id_muestra", [f"P{i:03d}" for i in range(len(m))])
    m["etiqueta_claude"] = ""
    m["nota"] = ""
    m["etiqueta_arturo"] = ""

    columnas = ["id_muestra", "estrato", "origen", "razon", "forma", "token",
                "frec_forma", "medio", "seccion", "grupo", "doc_id",
                "oracion_marcada", "pistas", "etiqueta_sugerida",
                "etiqueta_claude", "nota", "etiqueta_arturo",
                "peso_tokens", "peso_tipos", "inicio_en_oracion", "oracion"]
    m[columnas].to_csv(SALIDA / "muestra_precision.csv", index=False,
                       encoding="utf-8-sig")

    print("\nMuestra por celda (formas disponibles -> aciertos en muestra):")
    for c in sorted(porcion):
        n, k = porcion[c]
        print(f"  {c[0]:<6} {c[1]:<7} {n:>5} formas  -> {int((m.estrato.eq(c[0]) & m.origen.eq(c[1])).sum()):>3}")
    print(f"  total: {len(m)} aciertos de {m.forma.nunique()} formas")
    print("\nEtiqueta sugerida:", Counter(m.etiqueta_sugerida).most_common())
    print("Por grupo:", m.grupo.value_counts().to_dict())

    r, n_ora = muestra_recall(df, rng)
    r.to_csv(SALIDA / "muestra_recall_oraciones.csv", index=False,
             encoding="utf-8-sig")
    print(f"\nRecall: {len(r):,} oraciones al azar de {n_ora:,} "
          f"(con >= 5 palabras); con algun acierto del detector: "
          f"{(r.detector != '').sum()}")


if __name__ == "__main__":
    main()
