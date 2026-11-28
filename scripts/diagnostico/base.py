"""Piezas comunes del diagnóstico del 27 de noviembre.

Todo el diagnóstico usa solo entrenamiento y validación (S01 a S03): `cargar_dev()` descarta la prueba
antes de devolver nada. Las tablas originales, las que cita la bitácora, están en `reports/diagnostico/`.

Variables de entorno:
- MOKA_EPOCAS: épocas máximas por entrenamiento (30 por omisión; 1 para una prueba rápida).
- MOKA_DIAG_SALIDA: carpeta donde se escriben las tablas (por omisión, `reports/diagnostico/`).
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image
from sklearn.metrics import f1_score
from torch.utils.data import DataLoader, Dataset
from torchvision.transforms import v2 as T

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from comun.modelo import CLASES, DESV, MEDIA, TAM, MokaCNN, dispositivo, transform_evaluacion  # noqa: E402

DEV = dispositivo()
SEED = 42
EPOCAS = int(os.environ.get("MOKA_EPOCAS", 30))
SALIDA = Path(os.environ.get("MOKA_DIAG_SALIDA", REPO / "reports" / "diagnostico"))


def cargar_dev() -> pd.DataFrame:
    """Recortes de entrenamiento y validación, con la sesión corta (S01 a S03) y el grupo sesión-cámara."""
    part = pd.read_csv(REPO / "data/processed/particion.csv")
    dev = part[part.conjunto != "prueba"].reset_index(drop=True)
    dev["s"] = dev.sesion.str[:3]
    dev["grupo"] = dev.sesion + "_" + np.where(dev.archivo.str.contains("_ipad_"), "ipad", "iphone")
    return dev


def pliegues_fecha(dev: pd.DataFrame):
    """Validación por fecha: S03 con S01 y S02 de entrenamiento y, rotando, S02 con S01 y S03."""
    return [("val S03", dev.s.isin(["S01", "S02"]).values, (dev.s == "S03").values),
            ("val S02", dev.s.isin(["S01", "S03"]).values, (dev.s == "S02").values)]


_cache = {}


def img(archivo: str) -> Image.Image:
    if archivo not in _cache:
        _cache[archivo] = Image.open(REPO / archivo).convert("RGB").resize((TAM, TAM))
    return _cache[archivo]


class Recortes(Dataset):
    def __init__(self, df, t):
        self.a = list(df.archivo)
        self.y = [CLASES.index(c) for c in df.clase]
        self.t = t

    def __len__(self):
        return len(self.a)

    def __getitem__(self, i):
        return self.t(img(self.a[i])), self.y[i]


def t_suave() -> T.Compose:
    """Aumentos de la primera versión (antes del 27 de noviembre), para repetir la configuración «actual»."""
    return T.Compose([T.ToImage(), T.RandomResizedCrop(TAM, scale=(0.8, 1.0), antialias=True), T.RandomHorizontalFlip(),
                      T.RandomRotation(10), T.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.2),
                      T.ToDtype(torch.float32, scale=True), T.Normalize(MEDIA, DESV)])


def t_fuerte(gris: bool = False) -> T.Compose:
    """Aumentos fuertes de color y encuadre (los que quedaron en `comun/modelo.py`), opcionalmente en gris."""
    pasos = [T.ToImage(), T.RandomResizedCrop(TAM, scale=(0.6, 1.0), antialias=True), T.RandomHorizontalFlip(),
             T.RandomRotation(15), T.ColorJitter(0.5, 0.5, 0.4, 0.05)]
    if gris:
        pasos.append(T.Grayscale(3))
    return T.Compose(pasos + [T.ToDtype(torch.float32, scale=True), T.Normalize(MEDIA, DESV)])


def t_eval(gris: bool = False) -> T.Compose:
    pasos = [T.ToImage()] + ([T.Grayscale(3)] if gris else [])
    return T.Compose(pasos + [T.ToDtype(torch.float32, scale=True), T.Normalize(MEDIA, DESV)])


def resumen(y, pred, perdida=None, epoca=None) -> dict:
    r = dict(exactitud=round(float((pred == y).mean()), 3), f1_macro=round(f1_score(y, pred, average="macro"), 3))
    if perdida is not None:
        r.update(perdida=round(perdida, 3), epoca=epoca)
    return r


def entrenar(de, dv, lr=1e-3, wd=1e-4, drop=0.3, ep=None, pac=6, t_ent=None, t_ev=None) -> dict:
    """Entrena MokaCNN con pesos por clase y paro temprano; devuelve las métricas de la mejor época en validación.

    Los valores por omisión son los de la primera versión (tasa 1e-3, decaimiento 1e-4, dropout 0.3, aumentos suaves).
    """
    ep = ep or EPOCAS
    torch.manual_seed(SEED)
    m = MokaCNN(p_drop=drop).to(DEV)
    cnt = de.clase.value_counts().reindex(CLASES).fillna(0).values
    w = torch.tensor(cnt.sum() / np.maximum(cnt, 1) / len(CLASES), dtype=torch.float32, device=DEV)
    crit = nn.CrossEntropyLoss(weight=w)
    opt = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=wd)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=ep)
    dl = DataLoader(Recortes(de, t_ent or t_suave()), batch_size=64, shuffle=True,
                    generator=torch.Generator().manual_seed(SEED))
    dlv = DataLoader(Recortes(dv, t_ev or transform_evaluacion()), batch_size=128)
    yv = np.array([CLASES.index(c) for c in dv.clase])
    mejor, sin = np.inf, 0
    for e in range(ep):
        m.train()
        for x, y in dl:
            opt.zero_grad()
            crit(m(x.to(DEV)), y.to(DEV)).backward()
            opt.step()
        sch.step()
        m.eval()
        with torch.no_grad():
            lo = torch.cat([m(x.to(DEV)).cpu() for x, _ in dlv])
        pv = F.cross_entropy(lo, torch.tensor(yv)).item()
        if pv < mejor - 1e-4:
            mejor, sin, mejor_lo, mejor_e = pv, 0, lo, e + 1
        else:
            sin += 1
            if sin >= pac:
                break
    return resumen(yv, mejor_lo.argmax(1).numpy(), mejor, mejor_e)


def guardar(filas: list, nombre: str) -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(filas)
    df.to_csv(SALIDA / nombre, index=False)
    print(df.to_string())
