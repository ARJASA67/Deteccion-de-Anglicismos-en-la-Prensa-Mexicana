"""
armar_anexo.py
==============
Escribe spec/13_anexo.json con el lexico completo del detector, tomado
directamente de lexico_anglicismos.py para no transcribirlo a mano.

    .venv\\Scripts\\python reporte_final\\armar_anexo.py
"""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import lexico_anglicismos as lex  # noqa: E402

NOMBRES = {"tecnologia": "Tecnología", "negocios": "Negocios", "deportes": "Deportes",
           "espectaculos": "Espectáculos", "moda_estilo": "Moda y estilo",
           "sociedad_general": "Sociedad y uso general"}


def main():
    filas, total_bases = [], set()
    for dom, bloque in lex.ANGLICISMOS.items():
        bases = sorted(set(bloque.split()))
        total_bases |= set(bases)
        filas.append([NOMBRES[dom], str(len(bases)), ", ".join(f"*{b}*" for b in bases)])
    adaptados = sorted(lex.FALSOS_AMIGOS)
    marcas = sorted(lex.MARCAS)
    en_ambas = sorted(total_bases & lex.FALSOS_AMIGOS)

    sec = {"titulo": "Anexo: léxico completo del detector",
           "bloques": [
            {"tipo": "parrafo", "texto": (
                f"Este anexo reproduce el léxico del detector tal como está en `lexico_anglicismos.py`. "
                f"La lista se escribe en {len(total_bases):,} formas base repartidas en seis dominios; "
                f"a cada una el programa le agrega su plural inglés con -s o -es, lo que da las "
                f"{len(lex.FORMAS):,} formas que consulta el detector. Una misma forma puede aparecer "
                f"en más de un dominio, como *set* en deportes, espectáculos y sociedad. Las formas base "
                f"por dominio son las siguientes:")},
            {"tipo": "tabla", "encabezados": ["Dominio", "Formas", "Formas base"],
             "anchos": [1.4, 0.8, 7.2], "alineacion": "izquierda", "filas": filas,
             "pie": "Lista de formas base del detector por dominio."},
            {"tipo": "parrafo", "texto": (
                f"Antes de consultar la lista, el detector descarta las palabras de dos filtros fijos. "
                f"El primero es la lista de {len(adaptados)} préstamos ya adaptados a la ortografía "
                f"española o palabras españolas que la lista o los patrones capturarían mal: "
                f"{', '.join(adaptados)}. Algunas de ellas, como "
                f"{', '.join(w for w in ("boxeo", "tenis", "club", "web", "internet", "mitin") if w in en_ambas)}, también aparecen en la lista de formas, y como el filtro "
                f"va primero nunca se marcan. El segundo es la lista de {len(marcas)} marcas, "
                f"plataformas y apellidos comunes: {', '.join(marcas)}.")},
            {"tipo": "parrafo", "texto": (
                "El tercer filtro, el de nombres propios, no se escribe a mano: se aprende del corpus "
                "con la regla descrita en la sección de métodos y contiene 18,913 formas, por lo que "
                "no se reproduce aquí.")}
           ]}
    (RAIZ / "reporte_final" / "spec" / "13_anexo.json").write_text(
        json.dumps(sec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"bases {len(total_bases)} · formas {len(lex.FORMAS)} · adaptados {len(adaptados)} "
          f"· marcas {len(marcas)} · en ambas {en_ambas}")


if __name__ == "__main__":
    main()
