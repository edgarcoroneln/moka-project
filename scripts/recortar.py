"""Recorte manual de la cara del perro, sin detectores preentrenados.

Muestra cada cuadro de data/interim/cuadros.csv. Arrastra un rectángulo sobre la
cara y presiona ENTER o ESPACIO para guardar. Presiona C para descartar el cuadro
(cara no visible, de espaldas o tapada). El avance se guarda tras cada imagen,
así que puedes cerrar con Ctrl+C y continuar después. Cada fila guarda los
segundos que tomó decidir el cuadro, para declarar en el PDF cuánto tomó el etiquetado.

El recorte se hace cuadrado alrededor del rectángulo (lado = 1.1 veces el mayor),
se redimensiona a 112x112 y se guarda en data/processed/recortes/<clase>/.

Uso:
    uv run python scripts/recortar.py
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import cv2
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
TAM = 112
VENTANA = "Moka: arrastra sobre la cara, ENTER guarda, C descarta"


def recorte_cuadrado(img, x: int, y: int, w: int, h: int):
    lado = int(max(w, h) * 1.1)
    cx, cy = x + w // 2, y + h // 2
    alto, ancho = img.shape[:2]
    x0 = max(0, min(cx - lado // 2, ancho - lado))
    y0 = max(0, min(cy - lado // 2, alto - lado))
    lado = min(lado, ancho, alto)
    return img[y0:y0 + lado, x0:x0 + lado], (x0, y0, lado)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cuadros", type=Path, default=REPO / "data" / "interim" / "cuadros.csv")
    ap.add_argument("--salida", type=Path, default=REPO / "data" / "processed")
    ap.add_argument("--max-lado", type=int, default=1000, help="tamaño máximo de la ventana en pixeles")
    args = ap.parse_args()

    if not args.cuadros.exists():
        sys.exit("Primero corre scripts/extraer_cuadros.py")
    cuadros = pd.read_csv(args.cuadros)
    registro = args.salida / "recortes.csv"
    hechos = set(pd.read_csv(registro)["origen"]) if registro.exists() else set()
    pendientes = cuadros[~cuadros["archivo"].isin(hechos)]
    print(f"{len(hechos)} hechos, {len(pendientes)} pendientes")

    cv2.namedWindow(VENTANA, cv2.WINDOW_NORMAL)
    for i, fila in enumerate(pendientes.itertuples(index=False), start=1):
        img = cv2.imread(str(REPO / fila.archivo))
        escala = min(1.0, args.max_lado / max(img.shape[:2]))
        vista = cv2.resize(img, None, fx=escala, fy=escala) if escala < 1 else img
        cv2.setWindowTitle(VENTANA, f"{i}/{len(pendientes)}  {fila.sesion}  {fila.bloque}")
        t0 = time.perf_counter()
        x, y, w, h = (int(v / escala) for v in cv2.selectROI(VENTANA, vista, showCrosshair=False))
        segundos = round(time.perf_counter() - t0, 2)

        registro_fila = {
            "archivo": "", "origen": fila.archivo, "sesion": fila.sesion, "fecha": fila.fecha,
            "perro": fila.perro, "clase": fila.bloque, "x": x, "y": y, "lado": 0, "descartado": 1,
            "segundos": segundos,
        }
        if w > 10 and h > 10:
            cara, (x0, y0, lado) = recorte_cuadrado(img, x, y, w, h)
            cara = cv2.resize(cara, (TAM, TAM), interpolation=cv2.INTER_AREA)
            destino = args.salida / "recortes" / fila.bloque
            destino.mkdir(parents=True, exist_ok=True)
            nombre = Path(fila.archivo).with_suffix(".png").name
            cv2.imwrite(str(destino / nombre), cara)
            registro_fila.update(archivo=str((destino / nombre).relative_to(REPO)), x=x0, y=y0, lado=lado, descartado=0)

        pd.DataFrame([registro_fila]).to_csv(registro, mode="a", header=not registro.exists(), index=False)

    cv2.destroyAllWindows()
    total = pd.read_csv(registro)
    print(total.groupby(["clase", "descartado"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()
