"""Sincroniza las dos cámaras de cada sesión por el audio y copia los tiempos de una a la otra.

Cuando una sesión se graba con dos cámaras (iPhone e iPad), la hoja del día tiene una fila
por ensayo y por cámara. Basta llenar `t0` y `t_mano` en las filas de UNA cámara, la que
deje ver mejor el plato (puede ser distinta en cada ensayo). Este script mide el desfase
entre los dos videos y llena la otra.

Cómo mide el desfase: extrae el audio con ffmpeg, calcula la envolvente cada 10 ms y busca
el corrimiento con la correlación más alta (palmada, golpes del plato, ruidos del cuarto).
Lo confirma en ventanas de 20 s a lo largo del video: si las ventanas no coinciden, avisa
y no copia nada de esa sesión.

    desfase = tiempo en la otra cámara - tiempo en la cámara de referencia

La referencia es el primer video de la sesión en la hoja (el iPhone, si la hoja salió de
hoja_sesion.py). Si un ensayo tiene tiempos en las dos cámaras, no los toca y avisa si
difieren más de 0.3 s una vez sincronizados.

Uso:
    uv run python scripts/sincronizar.py data/hojas/2026-11-24.csv
    uv run python scripts/sincronizar.py data/hojas/2026-11-24.csv --solo-desfases
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import fftconvolve

sys.path.insert(0, str(Path(__file__).resolve().parent))
from registro_a_eventos import segundos  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
SR = 8000            # Hz del audio extraído
PASO = 80            # muestras por punto de la envolvente (10 ms)
VENTANA = 2000       # puntos por ventana de confirmación (20 s)
TOLERANCIA_S = 0.05  # diferencia máxima entre ventanas para aceptar el desfase


def envolvente(video: Path) -> np.ndarray:
    crudo = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
        capture_output=True, check=True,
    ).stdout
    x = np.abs(np.frombuffer(crudo, dtype=np.int16).astype(np.float32))
    n = len(x) // PASO
    e = np.log1p(x[: n * PASO].reshape(n, PASO).mean(1))
    return (e - e.mean()) / (e.std() + 1e-9)


def desfase(ref: np.ndarray, otra: np.ndarray) -> tuple[float, float, int]:
    """Desfase en segundos (otra = ref + desfase), dispersión entre ventanas y número de ventanas."""
    c = fftconvolve(otra, ref[::-1], mode="full")
    global_ = int(np.argmax(c)) - (len(ref) - 1)
    locales = []
    for ini in range(500, len(ref) - VENTANA - 500, VENTANA):
        w = ref[ini:ini + VENTANA]
        w = (w - w.mean()) / (w.std() + 1e-9)
        mejor = (-np.inf, None)
        for d in range(global_ - 100, global_ + 101):  # ±1 s alrededor del global
            j = ini + d
            if j < 0 or j + VENTANA > len(otra):
                continue
            v = otra[j:j + VENTANA]
            r = float(np.dot(w, (v - v.mean()) / (v.std() + 1e-9))) / VENTANA
            if r > mejor[0]:
                mejor = (r, d)
        if mejor[1] is not None and mejor[0] > 0.3:
            locales.append(mejor[1])
    if not locales:
        return global_ / 100, np.inf, 0
    locales = np.array(locales) / 100
    return float(np.median(locales)), float(np.percentile(locales, 90) - np.percentile(locales, 10)), len(locales)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("hoja", type=Path)
    ap.add_argument("--videos", type=Path, default=REPO / "data" / "raw" / "videos")
    ap.add_argument("--solo-desfases", action="store_true", help="mide y muestra los desfases sin tocar la hoja")
    args = ap.parse_args()

    hoja = pd.read_csv(args.hoja, dtype=str, keep_default_na=False)
    avisos, copiados = [], 0
    for sesion, df in hoja.groupby("sesion", sort=False):
        videos = list(dict.fromkeys(df["video"]))
        if len(videos) < 2:
            continue
        faltan = [v for v in videos if not (args.videos / v).exists()]
        if faltan:
            avisos.append(f"{sesion}: faltan videos {faltan}; no se sincroniza")
            continue
        ref = videos[0]
        env_ref = envolvente(args.videos / ref)
        corr = {ref: 0.0}
        for v in videos[1:]:
            d, disp, n = desfase(env_ref, envolvente(args.videos / v))
            estado = "ok" if disp <= TOLERANCIA_S else "NO CONFIABLE"
            print(f"{sesion}: {v} = {ref} {d:+.2f} s  (dispersión {disp:.2f} s en {n} ventanas de 20 s, {estado})")
            if disp > TOLERANCIA_S:
                avisos.append(f"{sesion}: el desfase de {v} no es confiable; llena sus tiempos a mano")
                continue
            corr[v] = d
        if args.solo_desfases or len(corr) < 2:
            continue

        for orden, filas in df.groupby("orden", sort=False):
            if filas["bloque"].iloc[0] in ("preentrenamiento", "calentamiento"):
                continue
            llenas = filas[(filas["t0"] != "") | (filas["t_mano"] != "")]
            llenas = llenas[llenas["video"].isin(corr)]
            if llenas.empty:
                continue
            fuente = llenas.iloc[0]
            for col in ("t0", "t_mano"):
                base = segundos(fuente[col])
                if base is None:
                    continue
                base -= corr[fuente["video"]]  # a tiempo de la referencia
                for i, f in filas.iterrows():
                    if f["video"] == fuente["video"] or f["video"] not in corr:
                        continue
                    valor = base + corr[f["video"]]
                    if f[col] == "":
                        hoja.at[i, col] = f"{valor:.2f}"
                        copiados += 1
                    elif abs(segundos(f[col]) - valor) > 0.3:
                        avisos.append(f"{sesion} orden {orden}: {col} difiere {segundos(f[col]) - valor:+.2f} s entre cámaras")
            for i, f in filas.iterrows():
                if f["video"] != fuente["video"] and f["video"] in corr:
                    if f["valido"] == "" and fuente["valido"] != "":
                        hoja.at[i, "valido"] = fuente["valido"]
                    marca = f"tiempos copiados de {fuente['video']} ({f['video']} = {ref} {corr[f['video']] - corr[ref]:+.2f} s, por audio)"
                    if marca not in f["notas"]:
                        hoja.at[i, "notas"] = f"{f['notas']}; {marca}" if f["notas"] else marca

    if not args.solo_desfases:
        hoja.to_csv(args.hoja, index=False)
        print(f"{copiados} tiempos copiados en {args.hoja}")
    for a in avisos:
        print(f"AVISO: {a}")


if __name__ == "__main__":
    main()
