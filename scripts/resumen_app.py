"""Junta en `figures/resumen_app.json` los números que muestra la pestaña de resultados de la app.

Lee lo que ya existe y no vuelve a evaluar nada:
- `data/processed/prueba_usada.json` y `prueba_predicciones.csv`: el resultado de la prueba única (solo lectura).
- `data/processed/particion.csv`: recortes por sesión, perro, clase y conjunto.
- `notebooks/01_moka_emociones.ipynb`: las cifras de validación que imprime el notebook ejecutado.
- `models/config.json`, `figures/alternativas.csv`, `figures/un_perro_fuera.csv` y `figures/tiempos.json`.

El JSON solo lleva números (nada de rutas ni imágenes), así que va al repo y la app
muestra los resultados aunque alguien la clone sin los datos.

    uv run python scripts/resumen_app.py
"""
import json
import re
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
PROC = REPO / "data/processed"
CLASES = ["anticipacion", "frustracion", "neutral"]


def salidas_notebook() -> str:
    nb = json.loads((REPO / "notebooks/01_moka_emociones.ipynb").read_text())
    textos = []
    for celda in nb["cells"]:
        for o in celda.get("outputs", []):
            textos.append("".join(o.get("text", "")) or "".join(o.get("data", {}).get("text/plain", "")))
    return "\n".join(textos)


def validacion() -> dict:
    txt = salidas_notebook()
    alt = pd.read_csv(REPO / "figures/alternativas.csv").iloc[0]
    base = {}
    for nombre in ["siempre Frustración", "brillo más cercano", "siempre atender", "nunca atender"]:
        m = re.search(rf"\d+\s+{re.escape(nombre)}\s+(\S+)\s+([\d.]+)", txt.split("Validación (la exactitud")[1])
        base[nombre] = float(m.group(2))
    ece = re.search(r"ECE 3 clases:\s+sin corregir ([\d.]+)\s+corregido ([\d.]+)", txt)
    ece_f = re.search(r"ECE P\(frustración\):\s+sin corregir ([\d.]+)\s+corregido ([\d.]+)", txt)
    c05 = re.search(r"Con umbral 0\.5: costo sin corregir (\d+), con temperatura (\d+)", txt)
    return {
        "n": None,
        "exactitud": round(float(alt.exactitud), 3),
        "costo_umbral": round(float(alt.costo_por_1000), 1),
        "costo_umbral_05": float(c05.group(2)),
        "ece": float(ece.group(2)),
        "ece_p_frustracion": float(ece_f.group(2)),
        "baselines": {k: round(v, 1) for k, v in base.items()},
        "alternativas": pd.read_csv(REPO / "figures/alternativas.csv").round(3).to_dict("records"),
    }


def prueba() -> dict:
    pu = json.loads((PROC / "prueba_usada.json").read_text())
    pred = pd.read_csv(PROC / "prueba_predicciones.csv")
    por_clase = []
    for c in CLASES:
        tp = int(((pred.clase_real == c) & (pred.clase_pred == c)).sum())
        n_pred, n_real = int((pred.clase_pred == c).sum()), int((pred.clase_real == c).sum())
        por_clase.append({"clase": c, "n": n_real, "predichos": n_pred,
                          "precision": round(tp / n_pred, 2) if n_pred else 0.0, "recall": round(tp / n_real, 2)})
    return {
        "fecha": pu["fecha"], "n": pu["n"], "exactitud": round(pu["exactitud"], 3),
        "costo": round(pu["costo_por_1000"], 1), "costo_sin_calibrar": round(pu["sin_calibrar"]["costo_por_1000"], 1),
        "ece": round(pu["ece"], 3), "ece_p_frustracion": round(pu["ece_p_frustracion"], 3),
        "baselines": {b["baseline"]: round(b["costo_por_1000"], 1) for b in pu["baselines"]},
        "por_clase": por_clase,
    }


def datos() -> dict:
    p = pd.read_csv(PROC / "particion.csv")
    p = p[p.descartado.fillna(0).astype(int) == 0] if "descartado" in p else p
    p["s"] = p.sesion.str.split("_").str[0]
    sesiones = []
    for s, g in p.groupby("s"):
        cuenta = g.clase.value_counts()
        sesiones.append({"sesion": s, "fecha": g.fecha.iloc[0], "conjunto": g.conjunto.iloc[0],
                         "perros": sorted(g.perro.unique()), "total": len(g),
                         **{c: int(cuenta.get(c, 0)) for c in CLASES}})
    perros = [{"perro": k, "total": len(g), **{c: int((g.clase == c).sum()) for c in CLASES}}
              for k, g in p.groupby("perro")]
    lodo = pd.read_csv(REPO / "figures/un_perro_fuera.csv").to_dict("records")
    return {"total": len(p), "sesiones": sesiones, "perros": perros, "un_perro_fuera": lodo}


cfg = json.loads((REPO / "models/config.json").read_text())
resumen = {
    "modelo": {"temperatura": round(cfg["temperatura"], 3), "umbral_frustracion": cfg["umbral_frustracion"],
               "umbral_rechazo": round(cfg["umbral_rechazo"], 3), "costo_fn": cfg["costo_fn"], "costo_fp": cfg["costo_fp"],
               "minutos_entrenamiento": round(cfg["minutos_entrenamiento"], 1),
               "tiempos": json.loads((REPO / "figures/tiempos.json").read_text())},
    "validacion": validacion(),
    "prueba": prueba(),
    "datos": datos(),
}
resumen["validacion"]["n"] = next(s["total"] for s in resumen["datos"]["sesiones"] if s["conjunto"] == "validacion")
salida = REPO / "figures/resumen_app.json"
salida.write_text(json.dumps(resumen, ensure_ascii=False, indent=2) + "\n")
print(f"Escrito {salida.relative_to(REPO)}")
