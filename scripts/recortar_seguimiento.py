"""Recorte de la cara con cajas puestas a mano y seguimiento clásico entre ellas (sin aprendizaje).

Alternativa a recortar.py para cuando hay muchos cuadros. Las cajas de la cabeza se ponen a mano
en data/recorte_claves.json: una al inicio de cada ventana y otra cada vez que el seguimiento se
pierde. Entre una caja y la siguiente, el script sigue el centro de la cara (ojos, nariz y barba)
cuadro a cuadro a 30 fps con correlación normalizada de plantillas (cv2.matchTemplate), que no usa
ningún modelo entrenado. Los cuadros con la cara no visible, tapada o movida se descartan a mano
en el mismo archivo.

Si un video trae `"perdida": 0.35` en el JSON, además se aplica una regla automática para detectar
cuándo el seguimiento se fue al fondo: se compara el histograma de color (H y S) de cada recorte con
el de la última caja puesta a mano (distancia de Bhattacharyya). Si pasa del umbral, la cara se da
por perdida y se descarta hasta la siguiente caja. Sin esa clave (los videos de S01) no cambia nada.

Escribe lo mismo que recortar.py: data/processed/recortes/<clase>/*.png (112x112, cuadrado de 1.1
veces la caja) y data/processed/recortes.csv, con la columna extra `metodo`.

Uso:
    uv run python scripts/recortar_seguimiento.py                          # todos los videos
    uv run python scripts/recortar_seguimiento.py --hoja "Moka_Iphone_23 Nov.MOV" /tmp/hoja.jpg   # revisar un video
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recortar import TAM, recorte_cuadrado  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
ESCALA = 0.25   # el seguimiento corre a 1/4 de resolución
RADIO = 12      # búsqueda por cuadro, en pixeles de la escala reducida (48 px del video)
BLOQUE = {"a": "anticipacion", "f": "frustracion", "n": "neutral"}


def mejor(img, tmpl, cx, cy):
    """Posición y escala con la correlación más alta cerca de (cx, cy)."""
    alto, ancho = img.shape[:2]
    best = (-2.0, cx, cy, 1.0)
    for s in (0.97, 1.0, 1.03):
        t = cv2.resize(tmpl, None, fx=s, fy=s)
        h, w = t.shape[:2]
        x0, y0 = int(max(0, cx - w / 2 - RADIO)), int(max(0, cy - h / 2 - RADIO))
        x1, y1 = int(min(ancho, cx + w / 2 + RADIO)), int(min(alto, cy + h / 2 + RADIO))
        roi = img[y0:y1, x0:x1]
        if roi.shape[0] < h or roi.shape[1] < w:
            continue
        _, v, _, p = cv2.minMaxLoc(cv2.matchTemplate(roi, t, cv2.TM_CCOEFF_NORMED))
        if v > best[0]:
            best = (v, x0 + p[0] + w / 2, y0 + p[1] + h / 2, s)
    return best


def histograma(fr, caja):
    """Histograma H-S normalizado del recorte cuadrado de la caja, para comparar con la referencia."""
    x0, y0, x1, y1 = caja[:4]
    cara = cv2.resize(recorte_cuadrado(fr, x0, y0, x1 - x0, y1 - y0)[0], (48, 48))
    h = cv2.calcHist([cv2.cvtColor(cara, cv2.COLOR_BGR2HSV)], [0, 1], None, [12, 8], [0, 180, 0, 256]).flatten()
    return h / (h.sum() + 1e-6)


def seguir_ventana(cap, tiempos, claves, descartes, vid, perdida=None):
    """Una caja (x0, y0, x1, y1, correlación) o None por cada cuadro muestreado de la ventana."""
    claves = {int(k): b for k, b in claves.items()}
    cap.set(cv2.CAP_PROP_POS_MSEC, tiempos[0] * 1000)
    salida, k, activo, primero = [], 0, False, True
    while k < len(tiempos):
        ok, fr = cap.read()
        if not ok:
            break
        t = tiempos[0] if primero else cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
        primero = False
        img = cv2.resize(fr, None, fx=ESCALA, fy=ESCALA).astype(np.float32)
        muestra = t >= tiempos[k] - 0.017
        if muestra and k in claves:
            caja = claves[k]
            activo = caja is not None
            if activo:
                ref_hist = histograma(fr, caja) if perdida else None
                X0, Y0, X1, Y1 = (a * ESCALA for a in caja)
                W, H = X1 - X0, Y1 - Y0
                # plantilla: centro de la cara, más distintivo que el pelo
                x0, x1 = int(X0 + 0.22 * W), int(X1 - 0.22 * W)
                y0, y1 = int(Y0 + 0.28 * H), int(Y1 - 0.05 * H)
                inicial = img[y0:y1, x0:x1].copy()
                tmpl, w0, h0 = inicial.copy(), x1 - x0, y1 - y0
                cx, cy, esc, corr = (x0 + x1) / 2, (y0 + y1) / 2, 1.0, 1.0
                dx, dy, fw, fh = (X0 + X1) / 2 - cx, (Y0 + Y1) / 2 - cy, W / w0, H / h0
        elif activo:
            mezcla = cv2.resize(0.7 * inicial + 0.3 * tmpl, (max(8, int(w0 * esc)), max(8, int(h0 * esc))))
            corr, cx, cy, s = mejor(img, mezcla, cx, cy)
            esc = float(np.clip(esc * s, 0.6, 1.8))
            a, b = int(max(0, cx - w0 * esc / 2)), int(max(0, cy - h0 * esc / 2))
            parche = img[b:b + int(h0 * esc), a:a + int(w0 * esc)]
            if parche.size and corr > 0.5:
                tmpl = 0.85 * tmpl + 0.15 * cv2.resize(parche, (w0, h0))
        if muestra:
            if activo:
                w, h = w0 * esc * fw, h0 * esc * fh
                ccx, ccy = cx + dx * esc, cy + dy * esc
                caja_k = (int((ccx - w / 2) / ESCALA), int((ccy - h / 2) / ESCALA),
                          int((ccx + w / 2) / ESCALA), int((ccy + h / 2) / ESCALA), round(corr, 3))
                if perdida and cv2.compareHist(histograma(fr, caja_k), ref_hist, cv2.HISTCMP_BHATTACHARYYA) > perdida:
                    activo = False   # perdida: se descarta hasta la siguiente caja puesta a mano
            if activo and f"{vid}.{k}" not in descartes:
                salida.append(caja_k)
            else:
                salida.append(None)
            k += 1
    return salida + [None] * (len(tiempos) - len(salida))


def cajas(cuadros: pd.DataFrame, claves: dict, videos: Path, solo: str | None = None) -> pd.DataFrame:
    filas = []
    for video, conf in claves["videos"].items():
        if solo and video != solo:
            continue
        cap = cv2.VideoCapture(str(videos / video))
        desc = set(conf["descartes"])
        for vid, cl in conf["claves"].items():
            v = cuadros[(cuadros.video == video) & (cuadros.bloque == BLOQUE[vid[0]]) & (cuadros.ensayo == int(vid[1:]))]
            v = v.sort_values("t_s")
            for i, (f, caja) in enumerate(zip(v.itertuples(index=False), seguir_ventana(cap, list(v.t_s), cl, desc, vid, conf.get("perdida")))):
                filas.append({"origen": f.archivo, "id": f"{vid}.{i}", "caja": caja})
        print(f"{video}: listo")
    return pd.DataFrame(filas)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cuadros", type=Path, default=REPO / "data" / "interim" / "cuadros.csv")
    ap.add_argument("--claves", type=Path, default=REPO / "data" / "recorte_claves.json")
    ap.add_argument("--videos", type=Path, default=REPO / "data" / "raw" / "videos")
    ap.add_argument("--salida", type=Path, default=REPO / "data" / "processed")
    ap.add_argument("--hoja", nargs=2, metavar=("VIDEO", "JPG"), help="solo arma una hoja de revisión de ese video")
    args = ap.parse_args()

    cuadros = pd.read_csv(args.cuadros)
    claves = json.loads(args.claves.read_text())
    sin_claves = sorted(set(cuadros.video) - set(claves["videos"]))
    if sin_claves:
        print(f"AVISO: videos sin cajas en {args.claves.name} (sus cuadros no se recortan): {sin_claves}")

    if args.hoja:
        res = cajas(cuadros, claves, args.videos, solo=args.hoja[0])
        tiles = []
        for f in res.itertuples():
            if f.caja is None:
                cara = np.full((128, 128, 3), 40, np.uint8)
            else:
                x0, y0, x1, y1, _ = f.caja
                cara = cv2.resize(recorte_cuadrado(cv2.imread(str(REPO / f.origen)), x0, y0, x1 - x0, y1 - y0)[0], (128, 128))
            for color, grosor in (((0, 0, 0), 3), ((255, 255, 255), 1)):
                cv2.putText(cara, f.id, (2, 15), 0, 0.5, color, grosor)
            tiles.append(cara)
        tiles += [np.zeros((128, 128, 3), np.uint8)] * (-len(tiles) % 12)
        cv2.imwrite(args.hoja[1], np.vstack([np.hstack(tiles[i:i + 12]) for i in range(0, len(tiles), 12)]))
        print(f"Hoja en {args.hoja[1]}")
        return

    res = cajas(cuadros, claves, args.videos).merge(cuadros, left_on="origen", right_on="archivo")
    destino_base = args.salida / "recortes"
    filas = []
    for f in res.itertuples(index=False):
        fila = {"archivo": "", "origen": f.origen, "sesion": f.sesion, "fecha": f.fecha, "perro": f.perro,
                "clase": f.bloque, "x": 0, "y": 0, "lado": 0, "descartado": 1, "segundos": "",
                "metodo": "cajas_a_mano_y_seguimiento"}
        if f.caja is not None:
            x0, y0, x1, y1, _ = f.caja
            cara, (x, y, lado) = recorte_cuadrado(cv2.imread(str(REPO / f.origen)), x0, y0, x1 - x0, y1 - y0)
            destino = destino_base / f.bloque
            destino.mkdir(parents=True, exist_ok=True)
            nombre = Path(f.origen).with_suffix(".png").name
            cv2.imwrite(str(destino / nombre), cv2.resize(cara, (TAM, TAM), interpolation=cv2.INTER_AREA))
            fila.update(archivo=str((destino / nombre).relative_to(REPO)), x=x, y=y, lado=lado, descartado=0)
        filas.append(fila)
    registro = pd.DataFrame(filas)
    registro.to_csv(args.salida / "recortes.csv", index=False)
    print(f"{args.salida / 'recortes.csv'}: {len(registro)} cuadros, {int((registro.descartado == 0).sum())} recortes")
    print(registro.groupby(["perro", "clase", "descartado"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()
