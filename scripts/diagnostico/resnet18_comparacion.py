"""Diagnóstico 4 (solo comparación): ResNet-18 preentrenada en ImageNet, congelada, con regresión logística encima.

No es parte del modelo entregado (la rúbrica pide una CNN propia sin preentrenar). Sirve para ver si una red
que ya vio millones de fotos encuentra señal que pase de una fecha a otra. Solo entrenamiento y validación
(S01 a S03); no lee la prueba. Escribe `resnet18_comparacion.csv` y guarda los rasgos en
`data/processed/rasgos_resnet18_dev.npy` (fuera de git).

Necesita los pesos `resnet18-f37072fd.pth` (44.7 MB) en la caché de torch; si no están, torchvision los descarga.

    uv run python scripts/diagnostico/resnet18_comparacion.py
"""
import numpy as np
import torch
from base import REPO, SEED, cargar_dev, guardar, pliegues_fecha, resumen
from PIL import Image
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from torchvision.models import ResNet18_Weights, resnet18

dev = cargar_dev()
pesos = ResNet18_Weights.IMAGENET1K_V1
red = resnet18(weights=pesos)
red.fc = torch.nn.Identity()
red.eval()
tf = pesos.transforms()
with torch.no_grad():
    Fe = torch.cat([red(torch.stack([tf(Image.open(REPO / a).convert("RGB")) for a in dev.archivo[i:i + 64]]))
                    for i in range(0, len(dev), 64)]).numpy()
np.save(REPO / "data/processed/rasgos_resnet18_dev.npy", Fe)
y = dev.clase.values

# Rasgos centrados por sesión y cámara: resta el promedio de cada grupo.
Fn = Fe.copy()
for _, idx in dev.groupby("grupo").indices.items():
    Fn[idx] = Fe[idx] - Fe[idx].mean(0)

pliegues = pliegues_fecha(dev)
rng = np.random.RandomState(SEED)
sub = dev.s.isin(["S02", "S03"]).values
r = rng.rand(len(dev)) < 0.8
pliegues.append(("CONTROL con fuga S02+S03", sub & r, sub & ~r))


def ajustar(Xf, me, mv):
    sc = StandardScaler().fit(Xf[me])
    clf = LogisticRegression(max_iter=5000, C=0.01, class_weight="balanced").fit(sc.transform(Xf[me]), y[me])
    return clf.predict(sc.transform(Xf[mv]))


res = []
for nom_f, Xf in [("ResNet-18 congelada", Fe), ("ResNet-18, rasgos centrados por sesión", Fn)]:
    for nom, me, mv in pliegues:
        res.append(dict(config=nom_f, pliegue=nom, **resumen(y[mv], ajustar(Xf, me, mv))))
        print(res[-1], flush=True)

# Un perro fuera dentro de S01 a S03, con los rasgos tal cual.
for perro in sorted(dev.perro.unique()):
    me, mv = (dev.perro != perro).values, (dev.perro == perro).values
    res.append(dict(config="ResNet-18 congelada, un perro fuera", pliegue=perro, **resumen(y[mv], ajustar(Fe, me, mv))))
    print(res[-1], flush=True)

guardar(res, "resnet18_comparacion.csv")
