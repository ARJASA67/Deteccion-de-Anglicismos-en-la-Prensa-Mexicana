"""Cuenta cuantos candidatos (en lista o con patron) descarta cada filtro del detector."""
import json
import sys
from collections import Counter

sys.path.insert(0, r"C:\Ciencias\NLP\corpus")
import lexico_anglicismos as L

ruta = r"C:\Ciencias\NLP\corpus\corpus_prensa_mx_v2\procesado\corpus_limpio.jsonl"
textos = [json.loads(l)["texto_norm"] for l in open(ruta, encoding="utf-8")]
L.aprender_nombres_propios(textos)
print("nombres propios aprendidos:", len(L.NOMBRES_PROPIOS))

import re
RT = re.compile(r"[a-záéíóúüñA-ZÁÉÍÓÚÜÑ']+")
URL = ("http", "https", "www", "com", "mx", "html", "php")


def bruto(w):
    if w in L.FORMAS:
        return "lista"
    for rx, n in L.REGEX_PATRONES:
        if rx.search(w):
            return "patron"
    return None


etapa = Counter()
tipos = {}
for t in textos:
    for m in RT.finditer(t):
        w = m.group(0).lower().strip("'-")
        o = bruto(w)
        if o is None:
            continue
        if len(w) < 3:
            e = "1 menos de 3 letras"
        elif any(c in w for c in "áéíóúüñ"):
            e = "2 tilde o eñe"
        elif w in L.FALSOS_AMIGOS:
            e = "3 préstamo adaptado"
        elif w in L.NOMBRES_PROPIOS:
            e = "4 nombre propio aprendido"
        elif w in URL:
            e = "5 fragmento de URL"
        elif w in L.MARCAS:
            e = "6 marca"
        elif any(w.startswith(p) and len(w) > len(p) + 3 for p in L.PREFIJOS_ES) and w not in L.FORMAS:
            e = "7 prefijo culto"
        else:
            e = "8 ACIERTO " + o
        etapa[(e, o)] += 1
        tipos.setdefault((e, o), set()).add(w)

tot = sum(etapa.values())
print("candidatos en bruto:", tot)
for (e, o), n in sorted(etapa.items()):
    print(f"{e:30s} {o:7s} {n:8,d} {n/tot:6.1%}  tipos={len(tipos[(e,o)]):,}  ej={sorted(tipos[(e,o)], key=lambda x: -1)[:0]}")
for e in sorted({e for e, _ in etapa}):
    n = sum(v for (ee, _), v in etapa.items() if ee == e)
    print(f"TOTAL {e:30s} {n:8,d} {n/tot:6.1%}")
c = Counter()
for t in textos:
    for m in RT.finditer(t):
        w = m.group(0).lower().strip("'-")
        if w in L.NOMBRES_PROPIOS and bruto(w):
            c[w] += 1
print("nombres propios mas descartados:", c.most_common(12))
