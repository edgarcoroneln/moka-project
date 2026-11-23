"""Predicción de un caso nuevo, compartida por la app y el notebook.

Así la aplicación del video y las 10 entradas fuera de dominio del PDF pasan por
las mismas reglas de rechazo y la misma calibración.
"""

from __future__ import annotations

import time

import torch
import torch.nn.functional as F
from PIL import Image, ImageStat

from comun.modelo import CLASES, IDX_FRUSTRACION, NOMBRES, transform_evaluacion

LADO_MIN = 48
BRILLO_MIN = 25
_TRANSFORM = transform_evaluacion()


def revisar_entrada(img: Image.Image) -> str | None:
    """Regresa el motivo de rechazo antes de pasar por la red, o None si la imagen es aceptable."""
    if min(img.size) < LADO_MIN:
        return "la imagen es demasiado pequeña"
    if ImageStat.Stat(img.convert("L")).mean[0] < BRILLO_MIN:
        return "la imagen es demasiado oscura"
    return None


def predecir(modelo: torch.nn.Module, img: Image.Image, temperatura: float, umbral_frustracion: float,
             umbral_rechazo: float, dev: torch.device) -> dict:
    """Clasifica una cara recortada.

    Regresa un diccionario con `respuesta` (nombre de la clase o "rechazar"), `motivo`,
    `probs` (calibradas, por clase), `confianza`, `p_frustracion`, `alerta` y `ms`.
    """
    t0 = time.perf_counter()
    img = img.convert("RGB")
    motivo = revisar_entrada(img)
    if motivo:
        return {"respuesta": "rechazar", "motivo": motivo, "probs": {}, "confianza": None,
                "p_frustracion": None, "alerta": None, "ms": (time.perf_counter() - t0) * 1000}

    modelo.eval()
    x = _TRANSFORM(img).unsqueeze(0).to(dev)
    with torch.no_grad():
        p = F.softmax(modelo(x) / temperatura, 1).cpu().numpy()[0]
    confianza = float(p.max())
    p_frus = float(p[IDX_FRUSTRACION])
    rechazo = confianza < umbral_rechazo
    return {
        "respuesta": "rechazar" if rechazo else NOMBRES[CLASES[int(p.argmax())]],
        "motivo": f"confianza {confianza:.2f} menor al umbral de rechazo {umbral_rechazo:.2f}" if rechazo else None,
        "probs": {NOMBRES[c]: float(p[i]) for i, c in enumerate(CLASES)},
        "confianza": confianza,
        "p_frustracion": p_frus,
        "alerta": None if rechazo else p_frus >= umbral_frustracion,
        "ms": (time.perf_counter() - t0) * 1000,
    }
