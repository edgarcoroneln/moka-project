"""Genera una muestra sintética con la misma estructura que los datos reales.

La rúbrica pide que, sin datos personales, baste una muestra sintética para
reproducir el flujo. Cada "cara" es una elipse con ojos y boca; la forma de la
boca y la posición de las orejas cambian con la clase, más ruido. Sirve para
probar los scripts y el notebook de punta a punta; no dice nada de los perros reales.

Uso:
    uv run python scripts/muestra_sintetica.py
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
SALIDA = REPO / "data" / "sintetico"
PERROS = ["Moka", "Inés", "Patricio", "Teo", "Miguel"]
CLASES = ["anticipacion", "frustracion", "neutral"]
FECHAS = pd.date_range("2026-11-22", periods=6).strftime("%Y-%m-%d").tolist()
POR_SESION = 12
SEED = 42


def cara(rng: np.random.Generator, clase: str, tono: int) -> np.ndarray:
    img = np.full((112, 112, 3), rng.integers(90, 200), np.uint8)
    color = tuple(int(c) for c in np.clip(np.array([tono, tono * 0.8, tono * 0.6]) + rng.normal(0, 15, 3), 0, 255))
    cx, cy = 56 + rng.integers(-6, 7), 60 + rng.integers(-6, 7)
    cv2.ellipse(img, (cx, cy), (34, 40), 0, 0, 360, color, -1)
    oreja = {"anticipacion": -20, "frustracion": 10, "neutral": 0}[clase] + rng.integers(-8, 9)
    for lado in (-1, 1):
        cv2.ellipse(img, (cx + lado * 30, cy - 30 + oreja // 2), (10, 22), lado * 20, 0, 360, color, -1)
        cv2.circle(img, (cx + lado * 13, cy - 8), 4, (20, 20, 20), -1)
    boca = {"anticipacion": 12, "frustracion": 3, "neutral": 6}[clase] + rng.integers(-2, 3)
    cv2.ellipse(img, (cx, cy + 20), (10, max(1, boca)), 0, 0, 180, (40, 20, 20), -1)
    ruido = rng.normal(0, 18, img.shape)
    return np.clip(img + ruido, 0, 255).astype(np.uint8)


def main() -> None:
    rng = np.random.default_rng(SEED)
    filas = []
    for perro_i, perro in enumerate(PERROS):
        tono = 120 + perro_i * 20
        for fecha in FECHAS:
            sesion = f"{fecha.replace('-', '')}_{perro}"
            for clase in CLASES:
                destino = SALIDA / "recortes" / clase
                destino.mkdir(parents=True, exist_ok=True)
                for k in range(POR_SESION):
                    nombre = f"{sesion}_{clase}_{k:02d}.png"
                    cv2.imwrite(str(destino / nombre), cara(rng, clase, tono))
                    filas.append({
                        "archivo": str((destino / nombre).relative_to(REPO)), "origen": "sintetico",
                        "sesion": sesion, "fecha": fecha, "perro": perro, "clase": clase,
                        "x": 0, "y": 0, "lado": 112, "descartado": 0,
                        "segundos": round(float(rng.uniform(1, 4)), 2),
                    })
    pd.DataFrame(filas).to_csv(SALIDA / "recortes.csv", index=False)
    print(f"{len(filas)} recortes sintéticos en {SALIDA.relative_to(REPO)}")


if __name__ == "__main__":
    main()
