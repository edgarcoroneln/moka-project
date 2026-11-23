"""Segundo etiquetador: clasifica recortes al azar sin conocer el contexto.

Muestra 150 recortes (semilla 42) de data/processed/recortes.csv, sin la clase ni
el nombre del archivo. La persona presiona una tecla por recorte:

    1 = anticipación positiva    2 = frustración    3 = neutral
    Z = deshacer el anterior     Q o ESC = salir (el avance se guarda)

Al terminar calcula el acuerdo y el índice kappa de Cohen contra la clase del
contexto. Lo debe hacer alguien que no estuvo en las sesiones.

Uso:
    uv run python scripts/segundo_etiquetador.py
    uv run python scripts/segundo_etiquetador.py --solo-calcular
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score

REPO = Path(__file__).resolve().parents[1]
SEED = 42
TECLAS = {ord("1"): "anticipacion", ord("2"): "frustracion", ord("3"): "neutral"}
VENTANA = "1 anticipacion   2 frustracion   3 neutral   Z deshacer   Q salir"


def calcular(salida: Path) -> None:
    seg = pd.read_csv(salida)
    if seg.empty:
        sys.exit("Todavía no hay recortes etiquetados.")
    kappa = cohen_kappa_score(seg["clase"], seg["clase_segundo"])
    print(f"{len(seg)} recortes en {seg['segundos'].sum() / 60:.1f} min")
    print(f"Acuerdo {np.mean(seg['clase'] == seg['clase_segundo']):.2f}   kappa de Cohen {kappa:.2f}")
    print(pd.crosstab(seg["clase"], seg["clase_segundo"], rownames=["contexto"], colnames=["segundo"]))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--datos", type=Path, default=REPO / "data" / "processed")
    ap.add_argument("-n", type=int, default=150)
    ap.add_argument("--solo-calcular", action="store_true")
    args = ap.parse_args()
    datos = args.datos if args.datos.is_absolute() else REPO / args.datos
    salida = datos / "segundo_etiquetador.csv"

    if args.solo_calcular:
        calcular(salida)
        return

    rec = pd.read_csv(datos / "recortes.csv")
    rec = rec[rec["descartado"] == 0]
    muestra = rec.sample(min(args.n, len(rec)), random_state=SEED)[["archivo", "clase"]]
    hechas = pd.read_csv(salida) if salida.exists() else pd.DataFrame(columns=["archivo", "clase", "clase_segundo", "segundos"])
    pendientes = muestra[~muestra["archivo"].isin(hechas["archivo"])].to_dict("records")
    print(f"{len(hechas)} hechos, {len(pendientes)} pendientes")

    cv2.namedWindow(VENTANA, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(VENTANA, 448, 448)
    filas = hechas.to_dict("records")
    i = 0
    while i < len(pendientes):
        img = cv2.imread(str(REPO / pendientes[i]["archivo"]))
        cv2.setWindowTitle(VENTANA, f"{len(filas) + 1}/{len(muestra)}   1 anticipacion  2 frustracion  3 neutral  Z deshacer  Q salir")
        cv2.imshow(VENTANA, cv2.resize(img, (448, 448), interpolation=cv2.INTER_NEAREST))
        t0 = time.perf_counter()
        tecla = cv2.waitKey(0) & 0xFF
        if tecla in (ord("q"), 27):
            break
        if tecla == ord("z") and i > 0 and filas:
            filas.pop()
            i -= 1
        elif tecla in TECLAS:
            filas.append({**pendientes[i], "clase_segundo": TECLAS[tecla], "segundos": round(time.perf_counter() - t0, 2)})
            i += 1
        else:
            continue
        pd.DataFrame(filas, columns=["archivo", "clase", "clase_segundo", "segundos"]).to_csv(salida, index=False)
    cv2.destroyAllWindows()
    if salida.exists():
        calcular(salida)


if __name__ == "__main__":
    main()
