"""¿Se puede mejorar la calibración? Compara calibradores sobre P(frustración) **solo en validación** (S03).

Cada calibrador se ajusta con cuatro perros y se evalúa en el quinto (validación cruzada agrupada por perro), para
no medir sobre los mismos casos con los que se ajustó. Parte de las probabilidades ya calibradas con temperatura
(las que guarda `figures/graficas_app.json`).

Mide, para la pregunta binaria «¿frustración?»:
- ECE con 10 bloques de igual ancho (como el notebook) y de igual tamaño. Como casi todas las probabilidades caen
  entre 0.2 y 0.4, con igual ancho quedan en uno o dos bloques y el ECE solo compara promedios; con igual tamaño
  se ve si el orden dentro de esa franja corresponde a la frecuencia real.
- Brier, con la descomposición de Murphy: Brier = fiabilidad - resolución +
  incertidumbre. La calibración solo baja la fiabilidad; la resolución depende de cuánto separa el modelo.
- AUC: si el calibrador es monótono, el orden de los casos no cambia y el AUC tampoco.
- Costo por cada 1000 casos (FN = 3, FP = 1) con el umbral de Bayes 1 / (1 + 3) = 0.25, que es el correcto
  cuando la probabilidad está bien calibrada, y con el umbral elegido en los cuatro perros de ajuste.

Al final mide el AUC dentro de cada perro y con P(frustración) centrada por perro (restando la media y dividiendo
entre la desviación de las predicciones de ese perro, **sin usar etiquetas**): separa la falta de calibración de la
falta de orden.

**No toca la prueba ni cambia el modelo entregado.** Es un análisis extra para decidir trabajo futuro.

Uso:
    uv run python scripts/calibracion_alternativas.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

REPO = Path(__file__).resolve().parents[1]
C_FN, C_FP = 3, 1
BAYES = C_FP / (C_FP + C_FN)
EPS = 1e-6


def ece(y: np.ndarray, p: np.ndarray, bloques: int = 10) -> float:
    orden = np.argsort(p)
    return float(sum(len(b) / len(p) * abs(y[b].mean() - p[b].mean()) for b in np.array_split(orden, bloques)))


def ece_ancho(y: np.ndarray, p: np.ndarray, bloques: int = 10) -> float:
    """Bloques de igual ancho, como `ece_binaria` del notebook (el 0.033 del reporte)."""
    bordes = np.linspace(0, 1, bloques + 1)
    k = np.clip(np.digitize(p, bordes[1:-1], right=True), 0, bloques - 1)
    return float(sum((k == j).mean() * abs(y[k == j].mean() - p[k == j].mean()) for j in range(bloques) if (k == j).any()))


def murphy(y: np.ndarray, p: np.ndarray, bloques: int = 10) -> tuple[float, float, float]:
    """Fiabilidad, resolución e incertidumbre (bloques de igual tamaño)."""
    base = y.mean()
    fia = res = 0.0
    for b in np.array_split(np.argsort(p), bloques):
        w = len(b) / len(p)
        fia += w * (p[b].mean() - y[b].mean()) ** 2
        res += w * (y[b].mean() - base) ** 2
    return fia, res, base * (1 - base)


def costo(y: np.ndarray, p: np.ndarray, u: float) -> float:
    return 1000 * (C_FN * ((y == 1) & (p < u)).sum() + C_FP * ((y == 0) & (p >= u)).sum()) / len(y)


def mejor_umbral(y: np.ndarray, p: np.ndarray) -> float:
    us = np.round(np.arange(0, 1.0001, 0.01), 2)
    return float(us[int(np.argmin([costo(y, p, u) for u in us]))])


def logit(p: np.ndarray) -> np.ndarray:
    p = np.clip(p, EPS, 1 - EPS)
    return np.log(p / (1 - p))


# Cada calibrador: (ajustar con X_aj, y_aj) -> función que transforma X_ev en P(frustración)
def sin_cambio(P, y):
    return lambda Q: Q[:, 1]


def platt(P, y):
    m = LogisticRegression(C=1e6).fit(logit(P[:, 1])[:, None], y)
    return lambda Q: m.predict_proba(logit(Q[:, 1])[:, None])[:, 1]


def isotonica(P, y):
    m = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(P[:, 1], y)
    return lambda Q: m.predict(Q[:, 1])


def histograma(P, y, bloques: int = 10):
    cortes = np.quantile(P[:, 1], np.linspace(0, 1, bloques + 1)[1:-1])
    idx = np.digitize(P[:, 1], cortes)
    tasa = np.array([y[idx == k].mean() if (idx == k).any() else y.mean() for k in range(bloques)])
    return lambda Q: tasa[np.digitize(Q[:, 1], cortes)]


def vectorial(P, y):
    """Escalado vectorial: regresión logística sobre los log de las tres probabilidades (equivale a logits)."""
    m = LogisticRegression(C=1e6, max_iter=1000).fit(np.log(np.clip(P, EPS, 1)), y)
    return lambda Q: m.predict_proba(np.log(np.clip(Q, EPS, 1)))[:, 1]


METODOS = {
    "Temperatura (entregado)": sin_cambio,
    "Platt binario": platt,
    "Isotónica": isotonica,
    "Histograma (10 bloques)": histograma,
    "Escalado vectorial": vectorial,
}


def main() -> None:
    v = json.loads((REPO / "figures" / "graficas_app.json").read_text())["validacion"]
    P = np.column_stack([v["p_anticipacion"], v["p_frustracion"], v["p_neutral"]])
    y = (np.array(v["clase"]) == "frustracion").astype(int)
    perro = np.array(v["perro"])

    filas = []
    for nombre, metodo in METODOS.items():
        p = np.zeros(len(y))
        costo_elegido = 0.0
        for g in np.unique(perro):
            aj, ev = perro != g, perro == g
            f = metodo(P[aj], y[aj])
            p[ev] = f(P[ev])
            u = mejor_umbral(y[aj], f(P[aj]))  # umbral elegido sin ver al perro evaluado
            costo_elegido += costo(y[ev], p[ev], u) * ev.sum() / len(y)
        fia, res, inc = murphy(y, p)
        filas.append({
            "metodo": nombre, "ece_ancho": ece_ancho(y, p), "ece": ece(y, p), "brier": float(np.mean((p - y) ** 2)),
            "fiabilidad": fia, "resolucion": res, "incertidumbre": inc,
            "auc": float(roc_auc_score(y, p)), "desv_p": float(p.std()),
            "costo_bayes_0.25": costo(y, p, BAYES), "costo_umbral_elegido": costo_elegido,
        })

    siempre = costo(y, np.ones(len(y)), 0.5)
    print(f"Validación S03: {len(y)} recortes, {y.mean():.0%} frustración. Siempre atender: {siempre:.0f} por 1000.\n")
    cab = f"{'Método':26s} {'ECE an':>6s} {'ECE ta':>6s} {'Brier':>6s} {'Fiab.':>7s} {'Resol.':>7s} {'AUC':>5s} {'desv p':>6s} {'C@0.25':>7s} {'C@elegido':>9s}"
    print(cab)
    for f in filas:
        print(f"{f['metodo']:26s} {f['ece_ancho']:6.3f} {f['ece']:6.3f} {f['brier']:6.3f} {f['fiabilidad']:7.4f} {f['resolucion']:7.4f} "
              f"{f['auc']:5.3f} {f['desv_p']:6.3f} {f['costo_bayes_0.25']:7.0f} {f['costo_umbral_elegido']:9.0f}")

    pf = P[:, 1]
    print("\nOrden (AUC) dentro de cada perro, con las probabilidades entregadas:")
    for g in np.unique(perro):
        m = perro == g
        auc = roc_auc_score(y[m], pf[m]) if 0 < y[m].mean() < 1 else float("nan")
        print(f"  {g:9s} n={m.sum():4d}  frustración {y[m].mean():4.0%}  media P {pf[m].mean():.3f}  AUC {auc:.3f}")
    z = pf.copy()
    for g in np.unique(perro):
        m = perro == g
        z[m] = (pf[m] - pf[m].mean()) / pf[m].std()
    print(f"AUC global {roc_auc_score(y, pf):.3f}; centrada por perro, sin etiquetas: {roc_auc_score(y, z):.3f}")

    salida = REPO / "figures" / "calibracion_alternativas.csv"
    claves = list(filas[0])
    salida.write_text(",".join(claves) + "\n" + "\n".join(
        ",".join(f"{f[k]:.4f}" if isinstance(f[k], float) else f[k] for k in claves) for f in filas) + "\n")
    print(f"\n-> {salida.relative_to(REPO)}")


if __name__ == "__main__":
    main()
