"""Extrae cuadros de los videos dentro de las ventanas registradas en data/eventos.csv.

Para cada ensayo válido toma `--fps` cuadros por segundo entre `inicio_s` y `fin_s`,
descarta los borrosos (varianza del laplaciano baja frente a la del propio video) y guarda los JPG en
data/interim/cuadros/<sesion>/<bloque>/ junto con un manifiesto CSV.

El filtro de casi repetidos (distancia de Hamming entre hashes de diferencia) viene
apagado: el hash compara la escena completa y, con la cámara fija, marcaba como
repetidos entre 85 y 95 % de los cuadros aunque el perro moviera la cara (S01, 23 de
noviembre). Los cuadros parecidos del mismo ensayo no contaminan la prueba porque la
partición es por sesión.

Uso:
    uv run python scripts/extraer_cuadros.py
    uv run python scripts/extraer_cuadros.py --fps 3 --hamming-min 6   # con el filtro de repetidos
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
BLOQUES = {"neutral", "anticipacion", "frustracion"}
COLUMNAS = ["sesion", "fecha", "perro", "video", "bloque", "ensayo", "inicio_s", "fin_s", "valido"]


def camara(video: str) -> str:
    """Etiqueta corta de la cámara para el nombre del cuadro (el mismo ensayo puede grabarse con dos)."""
    tallo = Path(video).stem.lower()
    for marca in ("iphone", "ipad"):
        if marca in tallo:
            return marca
    return tallo.replace(" ", "-")


def dhash(gris: np.ndarray) -> int:
    """Hash de diferencia de 64 bits: compara pixeles vecinos de una miniatura 9x8."""
    mini = cv2.resize(gris, (9, 8), interpolation=cv2.INTER_AREA)
    bits = (mini[:, 1:] > mini[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


def es_hdr(video: Path) -> bool:
    """Los videos HDR del iPhone (HLG, 10 bits) se ven lavados en OpenCV porque no se convierten a SDR."""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=color_transfer", "-of", "csv=p=0", str(video)], capture_output=True, text=True)
    except FileNotFoundError:
        return False
    return r.stdout.strip() in {"arib-std-b67", "smpte2084"}


def corta(ruta: Path) -> str:
    return str(ruta.relative_to(REPO)) if ruta.is_relative_to(REPO) else str(ruta)


def nitidez_tipica(video: Path, muestras: int = 40) -> float:
    """Mediana de la varianza del laplaciano en cuadros repartidos por todo el video."""
    cap = cv2.VideoCapture(str(video))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    valores = []
    for i in np.linspace(0, max(n - 1, 0), muestras).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, cuadro = cap.read()
        if ok:
            valores.append(cv2.Laplacian(cv2.cvtColor(cuadro, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())
    cap.release()
    return float(np.median(valores)) if valores else 0.0


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def validar(eventos: pd.DataFrame, videos: Path) -> pd.DataFrame:
    faltan = [c for c in COLUMNAS if c not in eventos.columns]
    if faltan:
        sys.exit(f"Faltan columnas en eventos.csv: {faltan}")
    malos = sorted(set(eventos["bloque"]) - BLOQUES)
    if malos:
        sys.exit(f"Bloques no reconocidos: {malos}. Usa neutral, anticipacion o frustracion.")
    if (eventos["fin_s"] <= eventos["inicio_s"]).any():
        sys.exit("Hay filas con fin_s menor o igual a inicio_s.")
    perdidos = sorted({v for v in eventos["video"] if not (videos / v).exists()})
    if perdidos:
        sys.exit(f"No encuentro estos videos en {videos}: {perdidos}")
    return eventos[eventos["valido"] == 1]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--eventos", type=Path, default=REPO / "data" / "eventos.csv")
    ap.add_argument("--videos", type=Path, default=REPO / "data" / "raw" / "videos")
    ap.add_argument("--salida", type=Path, default=REPO / "data" / "interim" / "cuadros")
    ap.add_argument("--fps", type=float, default=2.0, help="cuadros por segundo dentro de cada ventana")
    ap.add_argument("--nitidez-min", type=float, default=60.0, help="varianza mínima del laplaciano")
    ap.add_argument("--nitidez-rel", type=float, default=0.6,
                    help="el umbral baja a esta fracción de la nitidez típica del video, si queda abajo de --nitidez-min")
    ap.add_argument("--hamming-min", type=int, default=0, help="distancia mínima entre cuadros guardados (0 = sin filtro de repetidos)")
    args = ap.parse_args()

    eventos = validar(pd.read_csv(args.eventos), args.videos)
    if eventos.empty:
        sys.exit("No hay ensayos válidos en eventos.csv todavía.")

    hdr = sorted({v for v in eventos["video"].unique() if es_hdr(args.videos / v)})
    if hdr:
        print(f"AVISO: estos videos son HDR y sus cuadros se verán lavados: {hdr}. Apaga Video HDR en el iPhone.\n")

    # Un umbral fijo castiga a la cámara con menos textura en la escena (el iPad de S02 ve sobre todo
    # piso liso y su laplaciano típico es de 50 a 57 aunque esté enfocado). El umbral de cada video es
    # el menor entre --nitidez-min y --nitidez-rel veces su nitidez típica: solo se tira lo movido.
    umbral = {}
    for v in eventos["video"].unique():
        umbral[v] = min(args.nitidez_min, args.nitidez_rel * nitidez_tipica(args.videos / v))

    filas = []
    for ev in eventos.itertuples(index=False):
        cap = cv2.VideoCapture(str(args.videos / ev.video))
        destino = args.salida / ev.sesion / ev.bloque
        destino.mkdir(parents=True, exist_ok=True)
        ultimo_hash = None
        guardados = descartados = 0
        t = float(ev.inicio_s)
        while t < float(ev.fin_s):
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, cuadro = cap.read()
            if not ok:
                break
            gris = cv2.cvtColor(cuadro, cv2.COLOR_BGR2GRAY)
            nitidez = cv2.Laplacian(gris, cv2.CV_64F).var()
            h = dhash(gris)
            if nitidez < umbral[ev.video] or (ultimo_hash is not None and hamming(h, ultimo_hash) < args.hamming_min):
                descartados += 1
            else:
                nombre = f"{ev.sesion}_{camara(ev.video)}_{ev.bloque}_{ev.ensayo:02d}_{t:07.2f}.jpg"
                cv2.imwrite(str(destino / nombre), cuadro, [cv2.IMWRITE_JPEG_QUALITY, 92])
                filas.append({
                    "archivo": corta(destino / nombre),
                    "sesion": ev.sesion, "fecha": ev.fecha, "perro": ev.perro, "video": ev.video,
                    "bloque": ev.bloque, "ensayo": ev.ensayo, "t_s": round(t, 2),
                    "nitidez": round(nitidez, 1),
                })
                ultimo_hash = h
                guardados += 1
            t += 1.0 / args.fps
        cap.release()
        print(f"{ev.sesion} {camara(ev.video)} {ev.bloque} ensayo {ev.ensayo}: {guardados} guardados, {descartados} descartados")

    manifiesto = args.salida.parent / "cuadros.csv"
    pd.DataFrame(filas).to_csv(manifiesto, index=False)
    print(f"\n{len(filas)} cuadros en {corta(manifiesto)}")


if __name__ == "__main__":
    main()
