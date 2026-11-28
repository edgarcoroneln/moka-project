"""Diagnóstico 3: normalizar cada sesión y cámara por separado, para quitar la luz y el color propios de cada una.

Dos modos: por canal (media y desviación de cada color en el grupo) y por imagen media (resta la imagen
promedio del grupo). Solo entrenamiento y validación (S01 a S03); no lee la prueba. Escribe
`normalizacion_sesion.csv`.

    uv run python scripts/diagnostico/normalizacion_sesion.py
"""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from base import CLASES, DEV, EPOCAS, REPO, SEED, TAM, MokaCNN, cargar_dev, guardar, pliegues_fecha, resumen
from PIL import Image
from sklearn.linear_model import LogisticRegression
from torch.utils.data import DataLoader, TensorDataset
from torchvision.transforms import v2 as T

dev = cargar_dev()
X = torch.stack([torch.from_numpy(np.asarray(Image.open(REPO / a).convert("RGB").resize((TAM, TAM)), dtype=np.float32) / 255)
                 .permute(2, 0, 1) for a in dev.archivo])
y = torch.tensor([CLASES.index(c) for c in dev.clase])


def normalizar(modo: str) -> torch.Tensor:
    Z = X.clone()
    for _, idx in dev.groupby("grupo").indices.items():
        xs = X[idx]
        if modo == "canal":
            Z[idx] = (xs - xs.mean((0, 2, 3), keepdim=True)) / (xs.std((0, 2, 3), keepdim=True) + 1e-6)
        else:
            Z[idx] = (xs - xs.mean(0, keepdim=True)) / (xs.std() + 1e-6)
    return Z


aug = T.Compose([T.RandomResizedCrop(TAM, scale=(0.6, 1.0), antialias=True), T.RandomHorizontalFlip(), T.RandomRotation(15)])


def entrenar(Z, me, mv, ep=None, pac=6):
    ep = ep or EPOCAS
    torch.manual_seed(SEED)
    m = MokaCNN(p_drop=0.5).to(DEV)
    cnt = np.bincount(y[me].numpy(), minlength=len(CLASES))
    w = torch.tensor(cnt.sum() / np.maximum(cnt, 1) / len(CLASES), dtype=torch.float32, device=DEV)
    crit = nn.CrossEntropyLoss(weight=w)
    opt = torch.optim.AdamW(m.parameters(), lr=3e-4, weight_decay=1e-2)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=ep)
    dl = DataLoader(TensorDataset(Z[me], y[me]), batch_size=64, shuffle=True, generator=torch.Generator().manual_seed(SEED))
    Zv, yv = Z[mv], y[mv]
    mejor, sin = np.inf, 0
    for e in range(ep):
        m.train()
        for xb, yb in dl:
            xb = torch.stack([aug(i) for i in xb])
            opt.zero_grad()
            crit(m(xb.to(DEV)), yb.to(DEV)).backward()
            opt.step()
        sch.step()
        m.eval()
        with torch.no_grad():
            lo = torch.cat([m(Zv[i:i + 256].to(DEV)).cpu() for i in range(0, len(Zv), 256)])
        pv = F.cross_entropy(lo, yv).item()
        if pv < mejor - 1e-4:
            mejor, sin, best, be = pv, 0, lo, e + 1
        else:
            sin += 1
            if sin >= pac:
                break
    return resumen(yv.numpy(), best.argmax(1).numpy(), mejor, be)


res = []
for modo in ["canal", "imagen media"]:
    Z = normalizar(modo)
    chico = F.interpolate(Z.mean(1, keepdim=True), size=24, mode="area").flatten(1).numpy()
    for nom, me, mv in pliegues_fecha(dev):
        p = LogisticRegression(max_iter=3000, C=0.01, class_weight="balanced").fit(chico[me], y[me].numpy()).predict(chico[mv])
        res.append(dict(config=f"logística, norm. {modo}", pliegue=nom, **resumen(y[mv].numpy(), p)))
        print(res[-1], flush=True)
        res.append(dict(config=f"CNN regularizada, norm. {modo}", pliegue=nom, **entrenar(Z, me, mv)))
        print(res[-1], flush=True)

guardar(res, "normalizacion_sesion.csv")
