"""Diagnóstico 2: recorte centrado de la cara (65 %) y versión binaria (frustración contra el resto).

Solo entrenamiento y validación (S01 a S03); no lee la prueba. Escribe `cara_centrada_binaria.csv`.

    uv run python scripts/diagnostico/cara_centrada_binaria.py
"""
import torch
from base import DESV, MEDIA, TAM, cargar_dev, entrenar, guardar, pliegues_fecha
from torchvision.transforms import v2 as T

dev = cargar_dev()
pliegues = pliegues_fecha(dev)


def t_cara(ent: bool) -> T.Compose:
    """Se queda con el 65 % central del recorte (ojos, hocico y boca) para quitar fondo y collar."""
    pasos = [T.ToImage(), T.CenterCrop(int(TAM * 0.65))]
    if ent:
        pasos += [T.RandomResizedCrop(TAM, scale=(0.7, 1.0), antialias=True), T.RandomHorizontalFlip(),
                  T.RandomRotation(15), T.ColorJitter(0.5, 0.5, 0.4, 0.05)]
    else:
        pasos += [T.Resize((TAM, TAM), antialias=True)]
    return T.Compose(pasos + [T.ToDtype(torch.float32, scale=True), T.Normalize(MEDIA, DESV)])


kw = dict(lr=3e-4, wd=1e-2, drop=0.5, t_ent=t_cara(True), t_ev=t_cara(False))
res = []
for nom, me, mv in pliegues:
    r = entrenar(dev[me], dev[mv], **kw)
    res.append(dict(config="cara centrada 65 % + aumentos fuertes", pliegue=nom, **r))
    print(res[-1], flush=True)

# Binaria: frustración contra el resto (anticipación y neutral juntas, guardadas con la etiqueta «neutral»).
for nom, me, mv in pliegues:
    de, dv = dev[me].copy(), dev[mv].copy()
    for d in (de, dv):
        d["clase"] = d["clase"].where(d["clase"] == "frustracion", "neutral")
    r = entrenar(de, dv, **kw)
    res.append(dict(config="binaria F contra resto, cara centrada", pliegue=nom, **r,
                    prop_F=round(float((dv.clase == "frustracion").mean()), 3)))
    print(res[-1], flush=True)

guardar(res, "cara_centrada_binaria.csv")
