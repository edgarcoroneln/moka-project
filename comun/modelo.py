"""Arquitectura de la CNN y preprocesamiento, compartidos por el notebook y la app.

La red se define desde cero (regla dura de la rúbrica: nada preentrenado en el
modelo entregado).
"""

from __future__ import annotations

import torch
import torch.nn as nn
from torchvision.transforms import v2 as T

CLASES = ["anticipacion", "frustracion", "neutral"]
NOMBRES = {"anticipacion": "Anticipación positiva", "frustracion": "Frustración", "neutral": "Neutral"}
IDX_FRUSTRACION = CLASES.index("frustracion")
TAM = 112
MEDIA = [0.5, 0.5, 0.5]
DESV = [0.25, 0.25, 0.25]


def bloque(c_in: int, c_out: int) -> nn.Sequential:
    """Dos convoluciones 3x3 con normalización por lotes y un submuestreo 2x2."""
    return nn.Sequential(
        nn.Conv2d(c_in, c_out, 3, padding=1, bias=False),
        nn.BatchNorm2d(c_out),
        nn.ReLU(inplace=True),
        nn.Conv2d(c_out, c_out, 3, padding=1, bias=False),
        nn.BatchNorm2d(c_out),
        nn.ReLU(inplace=True),
        nn.MaxPool2d(2),
    )


class MokaCNN(nn.Module):
    """CNN propia: 4 bloques (32, 64, 128, 256 filtros), promedio global y una capa lineal."""

    def __init__(self, n_clases: int = len(CLASES), p_drop: float = 0.5):
        super().__init__()
        self.rasgos = nn.Sequential(bloque(3, 32), bloque(32, 64), bloque(64, 128), bloque(128, 256))
        self.cabeza = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Dropout(p_drop),
            nn.Linear(256, n_clases),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.cabeza(self.rasgos(x))


def transform_entrenamiento() -> T.Compose:
    """Aumentos de datos: la cara del perro es casi simétrica, así que el volteo horizontal es válido.

    Aumentos fuertes de color y encuadre (elegidos el 27 de noviembre contra validación por fecha) para
    que la red dependa menos de la luz y el encuadre de cada sesión.
    """
    return T.Compose([
        T.ToImage(),
        T.RandomResizedCrop(TAM, scale=(0.6, 1.0), antialias=True),
        T.RandomHorizontalFlip(),
        T.RandomRotation(15),
        T.ColorJitter(brightness=0.5, contrast=0.5, saturation=0.4, hue=0.05),
        T.ToDtype(torch.float32, scale=True),
        T.Normalize(MEDIA, DESV),
    ])


def transform_evaluacion() -> T.Compose:
    return T.Compose([
        T.ToImage(),
        T.Resize((TAM, TAM), antialias=True),
        T.ToDtype(torch.float32, scale=True),
        T.Normalize(MEDIA, DESV),
    ])


def dispositivo() -> torch.device:
    if torch.backends.mps.is_available():
        return torch.device("mps")
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")
