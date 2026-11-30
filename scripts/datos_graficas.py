"""Datos para las gráficas interactivas de la app -> figures/graficas_app.json (solo números).

Junta:
- el historial de pérdida por época, leído de la salida del notebook ejecutado;
- las probabilidades calibradas de validación (S03), recalculadas con el modelo entregado;
- una proyección PCA en 3 componentes de los rasgos que aprende la red (la salida del promedio
  global, 256 valores por recorte) para entrenamiento y validación;
- las probabilidades de la prueba, leídas de `prueba_predicciones.csv`, que ya existe.

**No toca la prueba**: no abre ninguna imagen de S04 ni vuelve a evaluar. Revisa que la exactitud y el
costo de validación coincidan con los del notebook antes de escribir.

Uso:
    uv run python scripts/datos_graficas.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from PIL import Image
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from comun.modelo import CLASES, IDX_FRUSTRACION, MokaCNN, dispositivo, transform_evaluacion  # noqa: E402

DATOS = REPO / "data" / "processed"
SALIDA = REPO / "figures" / "graficas_app.json"
SEMILLA = 42


def historial() -> dict:
    nb = json.loads((REPO / "notebooks" / "01_moka_emociones.ipynb").read_text())
    patron = re.compile(r"época\s+(\d+)\s+pérdida entrenamiento ([\d.]+)\s+validación ([\d.]+)")
    for celda in nb["cells"]:
        texto = "".join("".join(o.get("text", "")) for o in celda.get("outputs", []) if o.get("output_type") == "stream")
        filas = patron.findall(texto)
        if filas:
            return {"epoca": [int(e) for e, _, _ in filas],
                    "entrenamiento": [float(a) for _, a, _ in filas],
                    "validacion": [float(b) for _, _, b in filas]}
    raise SystemExit("No encontré el historial de pérdida en el notebook ejecutado.")


def rasgos_y_probs(modelo, rutas: list[str], temperatura: float, dev) -> tuple[np.ndarray, np.ndarray]:
    tf = transform_evaluacion()
    rasgos, probs = [], []
    with torch.no_grad():
        for i in range(0, len(rutas), 128):
            x = torch.stack([tf(Image.open(REPO / r).convert("RGB")) for r in rutas[i:i + 128]]).to(dev)
            mapa = modelo.rasgos(x)
            r = mapa.mean(dim=(2, 3))  # igual que AdaptiveAvgPool2d(1) + Flatten
            logits = modelo.cabeza(mapa)
            rasgos.append(r.cpu().numpy())
            probs.append(F.softmax(logits / temperatura, 1).cpu().numpy())
    return np.concatenate(rasgos), np.concatenate(probs)


def costo_por_1000(y: np.ndarray, p_frus: np.ndarray, umbral: float, c_fn: float, c_fp: float) -> float:
    frus = y == IDX_FRUSTRACION
    alerta = p_frus >= umbral
    return 1000 * (c_fn * (frus & ~alerta).sum() + c_fp * (~frus & alerta).sum()) / len(y)


def main() -> None:
    config = json.loads((REPO / "models" / "config.json").read_text())
    resumen = json.loads((REPO / "figures" / "resumen_app.json").read_text())
    dev = dispositivo()
    modelo = MokaCNN().to(dev)
    modelo.load_state_dict(torch.load(REPO / "models" / "moka_cnn.pt", map_location=dev))
    modelo.eval()

    part = pd.read_csv(DATOS / "particion.csv")
    part = part[part["conjunto"].isin(["entrenamiento", "validacion"])].reset_index(drop=True)  # nunca la prueba
    assert not part["sesion"].str.startswith("S04").any()
    rasgos, probs = rasgos_y_probs(modelo, part["archivo"].tolist(), config["temperatura"], dev)
    y = part["clase"].map(CLASES.index).to_numpy()

    # Control: validación debe dar lo mismo que el notebook.
    val = (part["conjunto"] == "validacion").to_numpy()
    exactitud = float((probs[val].argmax(1) == y[val]).mean())
    costo = costo_por_1000(y[val], probs[val][:, IDX_FRUSTRACION], config["umbral_frustracion"],
                           config["costo_fn"], config["costo_fp"])
    print(f"validación: exactitud {exactitud:.3f} (notebook {resumen['validacion']['exactitud']}), "
          f"costo {costo:.1f} (notebook {resumen['validacion']['costo_umbral']})")
    assert abs(exactitud - resumen["validacion"]["exactitud"]) < 0.005, "la exactitud no coincide con el notebook"
    assert abs(costo - resumen["validacion"]["costo_umbral"]) < 2, "el costo no coincide con el notebook"

    z = StandardScaler().fit_transform(rasgos)
    pca = PCA(n_components=3, random_state=SEMILLA).fit(z)
    xyz = pca.transform(z)

    prueba = pd.read_csv(DATOS / "prueba_predicciones.csv")  # ya existe: no se vuelve a evaluar

    r4 = lambda a: [round(float(v), 4) for v in a]  # noqa: E731
    datos = {
        "nota": "Generado por scripts/datos_graficas.py. Sin imágenes; la prueba solo se lee de lo ya guardado.",
        "historial": historial(),
        "pca": {
            "varianza": r4(pca.explained_variance_ratio_),
            "x": r4(xyz[:, 0]), "y": r4(xyz[:, 1]), "z": r4(xyz[:, 2]),
            "clase": part["clase"].tolist(), "perro": part["perro"].tolist(),
            "sesion": part["sesion"].str[:3].tolist(), "conjunto": part["conjunto"].tolist(),
        },
        "validacion": {
            "clase": part.loc[val, "clase"].tolist(), "perro": part.loc[val, "perro"].tolist(),
            "p_anticipacion": r4(probs[val][:, 0]), "p_frustracion": r4(probs[val][:, 1]),
            "p_neutral": r4(probs[val][:, 2]),
        },
        "prueba": {
            "clase": prueba["clase_real"].tolist(), "pred": prueba["clase_pred"].tolist(),
            "perro": prueba["perro"].tolist(),
            "p_anticipacion": r4(prueba["p_anticipacion"]), "p_frustracion": r4(prueba["p_frustracion"]),
            "p_neutral": r4(prueba["p_neutral"]),
        },
    }
    SALIDA.write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")))
    print(f"{SALIDA.relative_to(REPO)}: {SALIDA.stat().st_size / 1024:.0f} KB, "
          f"{len(part)} recortes en la PCA, varianza {pca.explained_variance_ratio_.round(3).tolist()}")


if __name__ == "__main__":
    main()
