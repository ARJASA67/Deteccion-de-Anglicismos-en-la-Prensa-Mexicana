"""
correr_pylazaro_grande.py
=========================
Corre pylazaro (BiLSTM-CRF) por lotes sobre muestra_pylazaro_grande.csv.
Guarda avance cada bloque, asi que si se interrumpe se puede reanudar.

    .venv_lazaro\\Scripts\\python reporte_final\\correr_pylazaro_grande.py [limite]

Salida: reporte_final/pylazaro_grande_spans.csv (una fila por oracion, con
los segmentos que marca pylazaro como texto/lengua separados por " | ").
"""

import csv
import sys
import time
from pathlib import Path

import pandas as pd

DIR = Path(__file__).resolve().parent
ENTRADA = DIR / "muestra_pylazaro_grande.csv"
SALIDA = DIR / "pylazaro_grande_spans.csv"
LOTE = 64
BLOQUE = 1_000
LIMITE = int(sys.argv[1]) if len(sys.argv) > 1 else None


def main():
    from flair.data import Sentence
    from pylazaro import Lazaro
    from pylazaro.output import LazaroOutput

    m = pd.read_csv(ENTRADA, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    if LIMITE:
        m = m.head(LIMITE)
    hechos = set()
    if SALIDA.exists():
        hechos = set(pd.read_csv(SALIDA, encoding="utf-8-sig", dtype=str).id_oracion)
    pend = m[~m.id_oracion.isin(hechos)]
    print(f"Total {len(m):,} · hechas {len(hechos):,} · pendientes {len(pend):,}", flush=True)

    modelo = Lazaro(model_type="bilstm")._classifier.model
    nuevo = not SALIDA.exists()
    t0 = time.time()
    with open(SALIDA, "a", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        if nuevo:
            w.writerow(["id_oracion", "lazaro"])
        for k in range(0, len(pend), BLOQUE):
            bloque = pend.iloc[k:k + BLOQUE]
            frases = [Sentence(o) for o in bloque.oracion]
            modelo.predict(frases, mini_batch_size=LOTE, force_token_predictions=True)
            for i, s in zip(bloque.id_oracion, frases):
                out = LazaroOutput.from_Flair(s)
                w.writerow([i, " | ".join(f"{b.text}/{b.language}" for b in out.borrowings)])
            fh.flush()
            hechas = k + len(bloque)
            vel = hechas / (time.time() - t0)
            print(f"  {hechas:,}/{len(pend):,} · {vel:.1f} oraciones/s · "
                  f"faltan {(len(pend) - hechas) / vel / 60:.0f} min", flush=True)


if __name__ == "__main__":
    main()
