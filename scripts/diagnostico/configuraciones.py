"""Diagnóstico 1: baseline de píxeles, control con fuga y cuatro configuraciones de la CNN, validando por fecha.

Solo entrenamiento y validación (S01 a S03); no lee la prueba. Escribe `configuraciones.csv`.

    uv run python scripts/diagnostico/configuraciones.py
"""
import time

import numpy as np
from base import SEED, cargar_dev, entrenar, guardar, img, pliegues_fecha, resumen, t_eval, t_fuerte
from sklearn.linear_model import LogisticRegression

dev = cargar_dev()
pliegues = pliegues_fecha(dev)
res = []


def pix(df):
    return np.stack([np.asarray(img(a).convert("L").resize((24, 24)), dtype=np.float32).ravel() / 255 for a in df.archivo])


# 1) Regresión logística sobre píxeles 24x24 en gris.
for nom, me, mv in pliegues:
    de, dv = dev[me], dev[mv]
    p = LogisticRegression(max_iter=2000, C=0.01, class_weight="balanced").fit(pix(de), de.clase).predict(pix(dv))
    res.append(dict(config="logística píxeles 24x24", pliegue=nom, **resumen(dv.clase.values, p)))
    print(res[-1], flush=True)

# 2) Control con fuga: partición al azar por cuadro dentro de S02 y S03. No es válida; solo muestra si la red
#    puede aprender cuando los cuadros de la misma sesión caen a los dos lados.
rng = np.random.RandomState(SEED)
sub = dev[dev.s.isin(["S02", "S03"])]
msk = rng.rand(len(sub)) < 0.8
r = entrenar(sub[msk], sub[~msk])
res.append(dict(config="CONTROL con fuga: al azar por cuadro", pliegue="S02+S03", **r))
print(res[-1], flush=True)

# 3) Configuraciones de la CNN. «aumentos fuertes, color» es la que quedó como final.
configs = {
    "actual": {},
    "regularizada (lr 3e-4, wd 1e-2, drop 0.5)": dict(lr=3e-4, wd=1e-2, drop=0.5),
    "aumentos fuertes, color": dict(lr=3e-4, wd=1e-2, drop=0.5, t_ent=t_fuerte(False), t_ev=t_eval(False)),
    "aumentos fuertes, gris": dict(lr=3e-4, wd=1e-2, drop=0.5, t_ent=t_fuerte(True), t_ev=t_eval(True)),
}
for cn, kw in configs.items():
    for nom, me, mv in pliegues:
        t0 = time.time()
        r = entrenar(dev[me], dev[mv], **kw)
        res.append(dict(config=cn, pliegue=nom, **r, min=round((time.time() - t0) / 60, 1)))
        print(res[-1], flush=True)

guardar(res, "configuraciones.csv")
