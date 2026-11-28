"""Genera notebooks/01_moka_emociones.ipynb a partir de celdas definidas aquí.

Sigue la metodología del curso: el notebook es un artefacto generado; si quieres
cambiar una celda, cambia este script y regenera.

Variables de entorno que lee el notebook:
    MOKA_DATOS   carpeta con particion.csv (por omisión data/processed)
    MOKA_EPOCAS  épocas máximas de entrenamiento (por omisión 30)
    MOKA_LODO    1 para correr el análisis de un perro fuera (por omisión 1)
    MOKA_ALTERNATIVAS  1 para entrenar las alternativas descartadas (por omisión 1)
    MOKA_PRUEBA  1 para la corrida única sobre prueba (por omisión 0). Sin esta
                 variable, "ejecutar todo" nunca toca la prueba.
"""

from pathlib import Path

import nbformat as nbf

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "notebooks" / "01_moka_emociones.ipynb"

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = []

# ---------------------------------------------------------------------------
cells.append(md(r"""# Moka: anticipación, frustración o calma en la cara de mis perros

Práctica 1 de ITI5513 Inteligencia Artificial. Una **red convolucional propia** recibe el recorte de la cara de uno de mis perros (Moka, Inés, Patricio, Teo y Miguel) y devuelve la clase, la probabilidad calibrada y la decisión con su umbral.

**Por qué importa.** Un modelo publicado (Universidades de Haifa y Lincoln, *Scientific Reports*, 2022) distingue anticipación de frustración en Labradores con más de 89% de exactitud. Los perros de cara chata mueven menos la cara (*BMC Veterinary Research*, 2025), y mis cinco perros son Shih Tzu. La pregunta de este cuaderno es si aun así se distinguen la anticipación y la frustración en su cara.

**Decisión de uso.** ¿Está frustrado y conviene atenderlo? Un falso negativo (no notar la frustración) cuesta 3 y un falso positivo (atenderlo sin necesidad) cuesta 1.

| Sección | Criterio de la rúbrica |
|---|---|
| 1. Datos y partición | 2. Datos y honestidad del experimento |
| 2. Baseline | 3. Evaluación y umbral |
| 3. Red propia | 3 |
| 4. Calibración y umbral por costo | 3 |
| 5. Alternativas descartadas | 5. Razonamiento escrito |
| 6. Un perro fuera y qué mira la red | 4 y 5 |
| 7. Prueba, corrida única | 2 y 3 |
| 8. Errores y fuera de dominio | 4 |

**La prueba solo se evalúa con `MOKA_PRUEBA=1`.** Mientras desarrollas, "ejecutar todo" se detiene antes de la prueba y el análisis de errores usa validación.

El cuaderno se genera con `scripts/build_notebook.py`."""))

cells.append(code(r"""import hashlib
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from IPython.display import display
from PIL import Image
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import classification_report, cohen_kappa_score, confusion_matrix
from sklearn.model_selection import GroupKFold
from torch.utils.data import DataLoader, Dataset

REPO = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(REPO))
from comun.modelo import (CLASES, IDX_FRUSTRACION, NOMBRES, MokaCNN, dispositivo,
                          transform_entrenamiento, transform_evaluacion)
from comun.prediccion import predecir

T_INICIO = time.time()

DATOS = REPO / os.environ.get("MOKA_DATOS", "data/processed")
EPOCAS = int(os.environ.get("MOKA_EPOCAS", "30"))
CORRER_LODO = os.environ.get("MOKA_LODO", "1") == "1"
CORRER_ALTERNATIVAS = os.environ.get("MOKA_ALTERNATIVAS", "1") == "1"
CORRER_PRUEBA = os.environ.get("MOKA_PRUEBA", "0") == "1"
SINTETICO = "sintetico" in DATOS.name
SALIDA = DATOS / "resultados" if SINTETICO else REPO
FIGS = SALIDA / "figures"
MODELOS = SALIDA / "models"
FIGS.mkdir(parents=True, exist_ok=True)
MODELOS.mkdir(parents=True, exist_ok=True)

SEED = 42
torch.manual_seed(SEED)
np.random.seed(SEED)
DEV = dispositivo()
COSTO_FN, COSTO_FP = 3.0, 1.0
MARCA = DATOS / "prueba_usada.json"
RUTA_MODELO = MODELOS / "moka_cnn.pt"
MINUTOS = {}  # cómputo por etapa, para declarar el total en el PDF
print(f"Datos: {DATOS.relative_to(REPO)}   dispositivo: {DEV}   sintético: {SINTETICO}   prueba: {'SÍ' if CORRER_PRUEBA else 'no'}")"""))

# ---------------------------------------------------------------------------
cells.append(md(r"""## 1. Datos y partición

Cada recorte viene de una sesión grabada con el protocolo de `docs/protocolo.md`. La partición es **temporal por sesión** (`scripts/hacer_particion.py`): la última fecha es prueba y la penúltima, validación. El sello SHA-256 comprueba que la lista de prueba no cambió desde que se congeló."""))

cells.append(code(r"""part = pd.read_csv(DATOS / "particion.csv")
sello = json.loads((DATOS / "prueba_sello.json").read_text())
lista = "\n".join(sorted(part.loc[part["conjunto"] == "prueba", "archivo"]))
assert hashlib.sha256(lista.encode()).hexdigest() == sello["sha256"], "La lista de prueba cambió después de sellarla"

print(f"{len(part)} recortes, {part['sesion'].nunique()} sesiones, {part['perro'].nunique()} perros")
print(f"Prueba sellada el {sello['creado']} con fechas {sello['fechas_prueba']}")
display(pd.crosstab(part["conjunto"], part["clase"], margins=True))
display(pd.crosstab(part["perro"], part["conjunto"]))

rec = pd.read_csv(DATOS / "recortes.csv")
if "metodo" in rec.columns and (rec["metodo"] == "cajas_a_mano_y_seguimiento").any():
    print(f"\nRecorte: {len(rec)} cuadros con cajas puestas a mano al inicio de cada ventana y donde el seguimiento "
          f"se perdía, seguimiento por correlación de plantillas entre ellas (sin aprendizaje) y revisión visual; "
          f"se descartaron {int(rec['descartado'].sum())}.")
else:
    print(f"\nEtiquetado: una persona revisó {len(rec)} cuadros y descartó {int(rec['descartado'].sum())}.")
if "segundos" in rec.columns and pd.to_numeric(rec["segundos"], errors="coerce").notna().any():
    print(f"Tiempo de recorte manual: {rec['segundos'].sum() / 3600:.1f} h ({rec['segundos'].median():.1f} s por cuadro, mediana)")
seg_csv = DATOS / "segundo_etiquetador.csv"
if seg_csv.exists():
    seg = pd.read_csv(seg_csv)
    kappa = cohen_kappa_score(seg["clase"], seg["clase_segundo"])
    print(f"Segundo etiquetador, sin conocer el contexto: {len(seg)} recortes, acuerdo {np.mean(seg['clase'] == seg['clase_segundo']):.2f}, kappa de Cohen {kappa:.2f}")
    display(pd.crosstab(seg["clase"], seg["clase_segundo"], rownames=["contexto"], colnames=["segundo etiquetador"]))
else:
    print("Falta el segundo etiquetador: uv run python scripts/segundo_etiquetador.py")"""))

cells.append(code(r"""class Recortes(Dataset):
    def __init__(self, df, transform):
        self.rutas = [REPO / a for a in df["archivo"]]
        self.y = [CLASES.index(c) for c in df["clase"]]
        self.t = transform

    def __len__(self):
        return len(self.rutas)

    def __getitem__(self, i):
        return self.t(Image.open(self.rutas[i]).convert("RGB")), self.y[i]


ent = part[part["conjunto"] == "entrenamiento"].reset_index(drop=True)
val = part[part["conjunto"] == "validacion"].reset_index(drop=True)
pru = part[part["conjunto"] == "prueba"].reset_index(drop=True)
y_val = np.array([CLASES.index(c) for c in val["clase"]])

fig, axes = plt.subplots(3, 6, figsize=(12, 6.3))
for ax in axes.flat:
    ax.axis("off")
for fila, clase in zip(axes, CLASES):
    sub = ent[ent["clase"] == clase]
    for ax, ruta in zip(fila, sub.sample(min(6, len(sub)), random_state=SEED)["archivo"]):
        ax.imshow(Image.open(REPO / ruta))
    fila[0].set_title(NOMBRES[clase], loc="left")
plt.tight_layout()
plt.show()"""))

# ---------------------------------------------------------------------------
cells.append(md(r"""## 2. Baseline

Sin baseline no hay escala para interpretar el resto. El costo por cada 1000 casos usa la decisión "atender si predice frustración". Se reportan cuatro:

- **Siempre la clase mayoritaria**, la referencia de exactitud.
- **Regla tonta**: la clase cuyo brillo medio de la cara está más cerca del de la imagen.
- **Siempre atender** y **nunca atender**: las dos decisiones triviales. Con un falso negativo que cuesta 3, *siempre atender* suele ser el baseline de costo más difícil de vencer."""))

cells.append(code(r"""def costo_por_mil(y, p_frus, umbral):
    alerta = p_frus >= umbral
    es_frus = y == IDX_FRUSTRACION
    fn = np.sum(es_frus & ~alerta)
    fp = np.sum(~es_frus & alerta)
    return 1000 * (COSTO_FN * fn + COSTO_FP * fp) / len(y)


def barrido(y, p_frus):
    umbrales = np.linspace(0, 1, 101)
    costos = np.array([costo_por_mil(y, p_frus, u) for u in umbrales])
    return umbrales, costos, float(umbrales[costos.argmin()]), float(costos.min())


def ece(probs, y, bins=10):
    conf, acierto = probs.max(1), probs.argmax(1) == y
    bordes = np.linspace(0, 1, bins + 1)
    total = 0.0
    for a, b in zip(bordes[:-1], bordes[1:]):
        m = (conf > a) & (conf <= b)
        if m.any():
            total += m.mean() * abs(acierto[m].mean() - conf[m].mean())
    return float(total)


def ece_binaria(p, y_bin, bins=10):
    # ECE de la decisión que importa: P(frustración) contra si de verdad era frustración.
    bordes = np.linspace(0, 1, bins + 1)
    total = 0.0
    for a, b in zip(bordes[:-1], bordes[1:]):
        m = (p > a) & (p <= b) if a > 0 else (p >= a) & (p <= b)
        if m.any():
            total += m.mean() * abs(y_bin[m].mean() - p[m].mean())
    return float(total)


def tabla_baselines(y, pred_may, pred_regla):
    n = len(y)
    filas = [
        (f"siempre {NOMBRES[mayoritaria]}", (pred_may == y).mean(), (pred_may == IDX_FRUSTRACION).astype(float)),
        ("brillo más cercano", (pred_regla == y).mean(), (pred_regla == IDX_FRUSTRACION).astype(float)),
        ("siempre atender", (y == IDX_FRUSTRACION).mean(), np.ones(n)),
        ("nunca atender", np.nan, np.zeros(n)),
    ]
    return pd.DataFrame([{"baseline": nombre, "exactitud": exac, "costo_por_1000": costo_por_mil(y, alerta, 0.5)}
                         for nombre, exac, alerta in filas])


def regla_brillo(b):
    return np.array([CLASES.index(min(centros, key=lambda c: abs(centros[c] - v))) for v in b])


def brillo(df):
    return np.array([np.asarray(Image.open(REPO / a).convert("L")).mean() for a in df["archivo"]])


mayoritaria = ent["clase"].value_counts().idxmax()
pred_may = np.full(len(val), CLASES.index(mayoritaria))
b_ent, b_val = brillo(ent), brillo(val)
centros = {c: b_ent[ent["clase"].values == c].mean() for c in CLASES}
pred_regla = regla_brillo(b_val)

base = tabla_baselines(y_val, pred_may, pred_regla)
print("Validación (la exactitud de 'siempre atender' es la proporción de frustración)")
base.round(3)"""))

# ---------------------------------------------------------------------------
cells.append(md(r"""## 3. Red convolucional propia

`comun/modelo.py` define `MokaCNN`: 4 bloques de dos convoluciones 3x3 (32, 64, 128 y 256 filtros) con normalización por lotes, promedio global, dropout de 0.5 y una capa lineal. Se entrena desde cero con AdamW (tasa 3e-4, decaimiento de pesos 1e-2), pesos por clase, aumentos fuertes de color y encuadre y paro temprano sobre la pérdida de validación. Esta configuración se eligió el 27 de noviembre, antes de usar la prueba, por tener la menor pérdida de validación promedio al validar por fecha (S03 y, rotando, S02) entre siete variantes; la primera versión (tasa 1e-3, decaimiento 1e-4, dropout 0.3, aumentos suaves) quedó por debajo del azar. La rúbrica exige menos de 20 minutos de cómputo; la celda lo mide."""))

cells.append(code(r"""def entrenar(df_ent, df_val, epocas=EPOCAS, lr=3e-4, paciencia=6, verbose=True, pesos_clase=True, aumentos=True):
    torch.manual_seed(SEED)
    modelo = MokaCNN().to(DEV)
    conteo = df_ent["clase"].value_counts().reindex(CLASES).fillna(0).values
    pesos = torch.tensor(conteo.sum() / np.maximum(conteo, 1) / len(CLASES), dtype=torch.float32, device=DEV)
    criterio = nn.CrossEntropyLoss(weight=pesos if pesos_clase else None)
    opt = torch.optim.AdamW(modelo.parameters(), lr=lr, weight_decay=1e-2)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epocas)
    t_ent = transform_entrenamiento() if aumentos else transform_evaluacion()
    dl_ent = DataLoader(Recortes(df_ent, t_ent), batch_size=64, shuffle=True)
    dl_val = DataLoader(Recortes(df_val, transform_evaluacion()), batch_size=128)
    mejor, mejor_estado, sin_mejora, hist = np.inf, None, 0, []
    for ep in range(epocas):
        modelo.train()
        perdida = 0.0
        for x, y in dl_ent:
            x, y = x.to(DEV), y.to(DEV)
            opt.zero_grad()
            loss = criterio(modelo(x), y)
            loss.backward()
            opt.step()
            perdida += loss.item() * len(y)
        sched.step()
        modelo.eval()
        pv = 0.0
        with torch.no_grad():
            for x, y in dl_val:
                pv += F.cross_entropy(modelo(x.to(DEV)), y.to(DEV), reduction="sum").item()
        hist.append((perdida / len(dl_ent.dataset), pv / len(dl_val.dataset)))
        if verbose:
            print(f"época {ep + 1:2d}   pérdida entrenamiento {hist[-1][0]:.3f}   validación {hist[-1][1]:.3f}")
        if hist[-1][1] < mejor - 1e-4:
            mejor, sin_mejora = hist[-1][1], 0
            mejor_estado = {k: v.detach().cpu().clone() for k, v in modelo.state_dict().items()}
        else:
            sin_mejora += 1
            if sin_mejora >= paciencia:
                break
    modelo.load_state_dict(mejor_estado)
    return modelo, hist


def logits_de(modelo, df):
    dl = DataLoader(Recortes(df, transform_evaluacion()), batch_size=128)
    modelo.eval()
    salida = []
    with torch.no_grad():
        for x, _ in dl:
            salida.append(modelo(x.to(DEV)).cpu())
    return torch.cat(salida)"""))

cells.append(code(r"""if MARCA.exists() and RUTA_MODELO.exists():
    print("La prueba ya se usó: se carga el modelo entregado en lugar de reentrenar.")
    modelo = MokaCNN().to(DEV)
    modelo.load_state_dict(torch.load(RUTA_MODELO, map_location=DEV))
    hist, minutos = [], float("nan")
else:
    t0 = time.time()
    modelo, hist = entrenar(ent, val)
    minutos = (time.time() - t0) / 60
    MINUTOS["modelo final"] = minutos
    print(f"\nEntrenamiento: {minutos:.1f} min en {DEV} (regla dura: menos de 20)")
print(f"{sum(p.numel() for p in modelo.parameters()):,} parámetros")

if hist:
    h = np.array(hist)
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.plot(h[:, 0], label="entrenamiento")
    ax.plot(h[:, 1], label="validación")
    ax.set_xlabel("época")
    ax.set_ylabel("pérdida")
    ax.legend()
    plt.tight_layout()
    fig.savefig(FIGS / "curva_perdida.png", dpi=150)
    plt.show()"""))

cells.append(code(r"""def dibujar_matriz(y, pred, titulo, archivo):
    cm = confusion_matrix(y, pred, labels=range(len(CLASES)))
    fig, ax = plt.subplots(figsize=(4.8, 4.2))
    ax.imshow(cm, cmap="Blues")
    nombres = [NOMBRES[c] for c in CLASES]
    ax.set_xticks(range(len(CLASES)), nombres, rotation=30, ha="right")
    ax.set_yticks(range(len(CLASES)), nombres)
    for i in range(len(CLASES)):
        for j in range(len(CLASES)):
            ax.text(j, i, cm[i, j], ha="center", va="center")
    ax.set_xlabel("predicha")
    ax.set_ylabel("real")
    ax.set_title(titulo)
    plt.tight_layout()
    fig.savefig(FIGS / archivo, dpi=150)
    plt.show()


logit_val = logits_de(modelo, val)
p_val = F.softmax(logit_val, 1).numpy()
pred_val = p_val.argmax(1)
print(classification_report(y_val, pred_val, labels=range(len(CLASES)),
                            target_names=[NOMBRES[c] for c in CLASES], zero_division=0))
dibujar_matriz(y_val, pred_val, "Validación", "matriz_validacion.png")"""))

# ---------------------------------------------------------------------------
cells.append(md(r"""## 4. Calibración y umbral por costo

La rúbrica pregunta si la probabilidad sirve **para decidir** o solo **para ordenar**. Se mide con la curva de fiabilidad y el ECE (10 bins), se corrige con *temperature scaling* ajustado en validación y se compara el costo esperado antes y después.

Se miden dos calibraciones: la de la clase con mayor probabilidad (ECE de 3 clases) y la de **P(frustración)**, que es la que usa la decisión (ECE binario).

Nota honesta: la temperatura se ajusta y se mide en la misma validación, así que el ECE corregido de validación es optimista. La sección 5 lo mide con validación cruzada por sesión, y la cifra que cuenta es la de prueba, en la sección 7."""))

cells.append(code(r"""def ajustar_temperatura(logits, y):
    log_t = torch.zeros(1, requires_grad=True)
    yt = torch.tensor(y)
    opt = torch.optim.LBFGS([log_t], lr=0.1, max_iter=200)

    def cierre():
        opt.zero_grad()
        loss = F.cross_entropy(logits / log_t.exp(), yt)
        loss.backward()
        return loss

    opt.step(cierre)
    return float(log_t.exp().detach())


def curva_fiabilidad(probs, y, etiqueta, ax, bins=10):
    conf, acierto = probs.max(1), probs.argmax(1) == y
    bordes = np.linspace(0, 1, bins + 1)
    xs, ys = [], []
    for a, b in zip(bordes[:-1], bordes[1:]):
        m = (conf > a) & (conf <= b)
        if m.any():
            xs.append(conf[m].mean())
            ys.append(acierto[m].mean())
    ax.plot(xs, ys, "o-", label=etiqueta)


def curva_binaria(p, y_bin, etiqueta, ax, bins=10):
    bordes = np.linspace(0, 1, bins + 1)
    xs, ys = [], []
    for a, b in zip(bordes[:-1], bordes[1:]):
        m = (p > a) & (p <= b) if a > 0 else (p >= a) & (p <= b)
        if m.any():
            xs.append(p[m].mean())
            ys.append(y_bin[m].mean())
    ax.plot(xs, ys, "o-", label=etiqueta)


T_opt = ajustar_temperatura(logit_val, y_val)
p_val_cal = F.softmax(logit_val / T_opt, 1).numpy()
yb_val = (y_val == IDX_FRUSTRACION).astype(float)
print(f"Temperatura {T_opt:.2f}")
print(f"ECE 3 clases:      sin corregir {ece(p_val, y_val):.3f}   corregido {ece(p_val_cal, y_val):.3f}")
print(f"ECE P(frustración): sin corregir {ece_binaria(p_val[:, IDX_FRUSTRACION], yb_val):.3f}   "
      f"corregido {ece_binaria(p_val_cal[:, IDX_FRUSTRACION], yb_val):.3f}")

fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.2))
for ax in axes:
    ax.plot([0, 1], [0, 1], "--", color="gray", label="calibración perfecta")
curva_fiabilidad(p_val, y_val, f"sin corregir (ECE {ece(p_val, y_val):.3f})", axes[0])
curva_fiabilidad(p_val_cal, y_val, f"con temperatura (ECE {ece(p_val_cal, y_val):.3f})", axes[0])
axes[0].set(xlabel="confianza de la clase predicha", ylabel="exactitud", title="3 clases")
curva_binaria(p_val[:, IDX_FRUSTRACION], yb_val, "sin corregir", axes[1])
curva_binaria(p_val_cal[:, IDX_FRUSTRACION], yb_val, "con temperatura", axes[1])
axes[1].set(xlabel="P(frustración)", ylabel="proporción real de frustración", title="La decisión")
for ax in axes:
    ax.legend(fontsize=8)
plt.tight_layout()
fig.savefig(FIGS / "fiabilidad_validacion.png", dpi=150)
plt.show()"""))

cells.append(code(r"""u_sin, c_sin, umbral_sin, min_sin = barrido(y_val, p_val[:, IDX_FRUSTRACION])
u_cal, c_cal, umbral_cal, min_cal = barrido(y_val, p_val_cal[:, IDX_FRUSTRACION])
UMBRAL = umbral_cal

fig, ax = plt.subplots(figsize=(6.5, 3.8))
ax.plot(u_sin, c_sin, label=f"sin corregir: mínimo {min_sin:.0f} con umbral {umbral_sin:.2f}")
ax.plot(u_cal, c_cal, label=f"con temperatura: mínimo {min_cal:.0f} con umbral {umbral_cal:.2f}")
ax.axhline(base["costo_por_1000"].min(), ls=":", color="gray", label=f"mejor baseline ({base.loc[base['costo_por_1000'].idxmin(), 'baseline']})")
ax.set_xlabel("umbral sobre P(frustración)")
ax.set_ylabel("costo esperado por 1000 casos")
ax.legend(fontsize=8)
plt.tight_layout()
fig.savefig(FIGS / "barrido_umbral.png", dpi=150)
plt.show()

print(f"Con umbral 0.5: costo sin corregir {costo_por_mil(y_val, p_val[:, IDX_FRUSTRACION], 0.5):.0f}, "
      f"con temperatura {costo_por_mil(y_val, p_val_cal[:, IDX_FRUSTRACION], 0.5):.0f} por cada 1000 casos")

# Rechazo de entradas raras: confianza máxima calibrada bajo el percentil 5 de validación
UMBRAL_RECHAZO = float(np.quantile(p_val_cal.max(1), 0.05))
print(f"Umbral de decisión {UMBRAL:.2f}   umbral de rechazo {UMBRAL_RECHAZO:.2f}")"""))

# ---------------------------------------------------------------------------
cells.append(md(r"""## 5. Alternativas descartadas

La rúbrica pide cada decisión con su cifra y la alternativa que se descartó. Todo se mide en validación; la prueba no participa.

**Calibración: nada, temperatura o isotónica.** Para no medir en los mismos datos con los que se ajusta, se usa validación cruzada **agrupada por sesión** dentro de validación: el calibrador y el umbral se eligen con unas sesiones y el costo se mide en las otras.

**Entrenamiento: sin pesos por clase y sin aumentos de datos.** Se reentrena la misma red quitando una cosa a la vez. El umbral y la temperatura se eligen en validación igual que para el modelo final, así que las cifras de esta tabla son optimistas por igual para todas las variantes."""))

cells.append(code(r"""def calibrar_y_costo(metodo, logits, y, grupos):
    # Costo por cada 1000 y ECE de P(frustración) fuera de pliegue, agrupando por sesión.
    n_pliegues = min(5, len(np.unique(grupos)))
    if n_pliegues < 2:
        return np.nan, np.nan
    p_fuera = np.zeros(len(y))
    costo_total = 0.0
    yb = (y == IDX_FRUSTRACION).astype(float)
    for i_aj, i_ev in GroupKFold(n_pliegues).split(logits, y, grupos):
        l_aj, l_ev = logits[i_aj], logits[i_ev]
        if metodo == "temperatura":
            t = ajustar_temperatura(l_aj, y[i_aj])
            p_aj = F.softmax(l_aj / t, 1).numpy()[:, IDX_FRUSTRACION]
            p_ev = F.softmax(l_ev / t, 1).numpy()[:, IDX_FRUSTRACION]
        else:
            p_aj = F.softmax(l_aj, 1).numpy()[:, IDX_FRUSTRACION]
            p_ev = F.softmax(l_ev, 1).numpy()[:, IDX_FRUSTRACION]
            if metodo == "isotónica":
                iso = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(p_aj, yb[i_aj])
                p_aj, p_ev = iso.predict(p_aj), iso.predict(p_ev)
        umbral = barrido(y[i_aj], p_aj)[2]
        costo_total += costo_por_mil(y[i_ev], p_ev, umbral) * len(i_ev) / 1000
        p_fuera[i_ev] = p_ev
    return 1000 * costo_total / len(y), ece_binaria(p_fuera, yb)


grupos_val = val["sesion"].values
calib = pd.DataFrame([
    {"calibración": m, **dict(zip(["costo_por_1000", "ece_p_frustracion"], calibrar_y_costo(m, logit_val, y_val, grupos_val)))}
    for m in ["ninguna", "temperatura", "isotónica"]
])
print(f"Calibración, validación cruzada con {min(5, len(np.unique(grupos_val)))} pliegues por sesión")
display(calib.round(3))"""))

cells.append(code(r"""def resumen_val(m):
    lg = logits_de(m, val)
    t = ajustar_temperatura(lg, y_val)
    p = F.softmax(lg / t, 1).numpy()
    return {"exactitud": float((p.argmax(1) == y_val).mean()), "ece": ece(p, y_val),
            "costo_por_1000": barrido(y_val, p[:, IDX_FRUSTRACION])[3]}


if CORRER_ALTERNATIVAS and not MARCA.exists():
    filas = [{"variante": "modelo final (pesos por clase y aumentos)", **resumen_val(modelo), "minutos": minutos}]
    for nombre, opciones in [("sin pesos por clase", {"pesos_clase": False}), ("sin aumentos de datos", {"aumentos": False})]:
        t0 = time.time()
        m, _ = entrenar(ent, val, verbose=False, **opciones)
        filas.append({"variante": nombre, **resumen_val(m), "minutos": (time.time() - t0) / 60})
        print(filas[-1])
    MINUTOS["alternativas"] = sum(f["minutos"] for f in filas[1:])
    alternativas = pd.DataFrame(filas)
    alternativas.to_csv(FIGS / "alternativas.csv", index=False)
    display(alternativas.round(3))
else:
    print("Alternativas de entrenamiento omitidas (MOKA_ALTERNATIVAS=0 o la prueba ya se usó).")"""))

# ---------------------------------------------------------------------------
cells.append(md(r"""## 6. Un perro fuera y qué mira la red

**Un perro fuera.** Para cada perro se entrena sin él y se evalúa solo con él. Usa únicamente entrenamiento y validación: la prueba sigue intocada. Responde si el modelo generaliza a un perro que nunca vio de la misma raza, y en cuáles falla más.

**Qué mira la red.** Grad-CAM sobre el último bloque muestra qué zonas de la cara decidieron la predicción. Se compara contra las unidades de acción facial del perro (DogFACS): ojos, orejas y boca. En el Shih Tzu las orejas son largas y cubiertas de pelo, así que se espera que la red se apoye más en ojos y boca."""))

cells.append(code(r"""if CORRER_LODO and not MARCA.exists():
    t0_lodo = time.time()
    filas = []
    tv = pd.concat([ent, val])
    for perro in sorted(tv["perro"].unique()):
        df_e = tv[(tv["perro"] != perro) & (tv["conjunto"] == "entrenamiento")]
        df_v = tv[(tv["perro"] != perro) & (tv["conjunto"] == "validacion")]
        df_fuera = tv[tv["perro"] == perro]
        if df_e.empty or df_v.empty:
            continue
        m, _ = entrenar(df_e, df_v, verbose=False)
        p = F.softmax(logits_de(m, df_fuera), 1).numpy()
        y = np.array([CLASES.index(c) for c in df_fuera["clase"]])
        filas.append({"perro fuera": perro, "n": len(y), "exactitud": round(float((p.argmax(1) == y).mean()), 3)})
        print(filas[-1])
    MINUTOS["un perro fuera"] = (time.time() - t0_lodo) / 60
    lodo = pd.DataFrame(filas)
    lodo.to_csv(SALIDA / "figures" / "un_perro_fuera.csv", index=False)
    display(lodo)
else:
    print("Análisis de un perro fuera omitido (MOKA_LODO=0 o la prueba ya se usó).")"""))

cells.append(code(r"""def grad_cam(modelo, x, clase):
    modelo.eval()
    guardado = {}

    def gancho(_m, _i, salida):
        salida.retain_grad()
        guardado["a"] = salida

    h = modelo.rasgos[-1].register_forward_hook(gancho)
    salida = modelo(x)
    modelo.zero_grad()
    salida[0, clase].backward()
    h.remove()
    a = guardado["a"]
    pesos = a.grad.mean(dim=(2, 3), keepdim=True)
    mapa = F.relu((pesos * a).sum(1, keepdim=True))
    mapa = F.interpolate(mapa, size=x.shape[-2:], mode="bilinear", align_corners=False)[0, 0]
    return (mapa / (mapa.max() + 1e-8)).detach().cpu().numpy()


muestra = val.sample(min(8, len(val)), random_state=SEED)
fig, axes = plt.subplots(2, 4, figsize=(11, 6))
for ax in axes.flat:
    ax.axis("off")
for ax, fila in zip(axes.flat, muestra.itertuples()):
    img = Image.open(REPO / fila.archivo).convert("RGB")
    x = transform_evaluacion()(img).unsqueeze(0).to(DEV)
    with torch.no_grad():
        pred = int(modelo(x).argmax(1))
    ax.imshow(img.resize((112, 112)))
    ax.imshow(grad_cam(modelo, x, pred), cmap="jet", alpha=0.4)
    ax.set_title(f"real {NOMBRES[fila.clase]}\npred {NOMBRES[CLASES[pred]]}", fontsize=8)
plt.tight_layout()
fig.savefig(FIGS / "grad_cam_validacion.png", dpi=150)
plt.show()"""))

cells.append(code(r"""config = {
    "clases": CLASES,
    "temperatura": T_opt,
    "umbral_frustracion": UMBRAL,
    "umbral_rechazo": UMBRAL_RECHAZO,
    "costo_fn": COSTO_FN,
    "costo_fp": COSTO_FP,
    "minutos_entrenamiento": minutos,
}
if not MARCA.exists():
    torch.save(modelo.state_dict(), RUTA_MODELO)
    (MODELOS / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False))
    print(f"Modelo y configuración guardados en {MODELOS.relative_to(REPO)}")
else:
    print("La prueba ya se usó: el modelo entregado no se sobrescribe.")
config"""))

# ---------------------------------------------------------------------------
cells.append(md(r"""## 7. Prueba: corrida única

Regla dura de la rúbrica: el modelo final se corre **una sola vez** sobre prueba. **Solo corre con `MOKA_PRUEBA=1`**; sin esa variable se salta, para que ejecutar todo el cuaderno durante el desarrollo no gaste la prueba.

Además del resultado calibrado, se reporta el mismo modelo sin calibrar (con su propio umbral elegido en validación) y los cuatro baselines. Es solo reporte: ninguna de esas cifras se usa para decidir. Esta celda guarda el resultado en `prueba_usada.json` y las predicciones en `prueba_predicciones.csv`. Si se vuelve a ejecutar, carga lo guardado en lugar de evaluar de nuevo. Cualquier ajuste posterior invalida este resultado y se reporta con la corrección declarada."""))

cells.append(code(r"""pred_df = None
if MARCA.exists():
    print("La prueba ya se usó; se cargan los resultados de esa única corrida.")
    resultado = json.loads(MARCA.read_text())
    pred_df = pd.read_csv(DATOS / "prueba_predicciones.csv")
elif not CORRER_PRUEBA:
    resultado = None
    print("Prueba NO evaluada. Para la corrida única y definitiva: MOKA_PRUEBA=1 (ver AGENTS.md).")
else:
    logit_pru = logits_de(modelo, pru)
    p_pru_sin = F.softmax(logit_pru, 1).numpy()
    p_pru = F.softmax(logit_pru / T_opt, 1).numpy()
    pred_df = pru[["archivo", "perro", "sesion", "clase"]].rename(columns={"clase": "clase_real"})
    pred_df["clase_pred"] = [CLASES[i] for i in p_pru.argmax(1)]
    for i, c in enumerate(CLASES):
        pred_df[f"p_{c}"] = p_pru[:, i]
    pred_df["confianza"] = p_pru.max(1)
    pred_df.to_csv(DATOS / "prueba_predicciones.csv", index=False)

    y_pru = np.array([CLASES.index(c) for c in pru["clase"]])
    yb_pru = (y_pru == IDX_FRUSTRACION).astype(float)
    pred_may_pru = np.full(len(y_pru), CLASES.index(mayoritaria))
    base_pru = tabla_baselines(y_pru, pred_may_pru, regla_brillo(brillo(pru)))
    resultado = {
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "n": int(len(y_pru)),
        "exactitud": float((p_pru.argmax(1) == y_pru).mean()),
        "temperatura": T_opt,
        "umbral": UMBRAL,
        "costo_por_1000": float(costo_por_mil(y_pru, p_pru[:, IDX_FRUSTRACION], UMBRAL)),
        "ece": ece(p_pru, y_pru),
        "ece_p_frustracion": ece_binaria(p_pru[:, IDX_FRUSTRACION], yb_pru),
        "sin_calibrar": {
            "umbral": umbral_sin,
            "costo_por_1000": float(costo_por_mil(y_pru, p_pru_sin[:, IDX_FRUSTRACION], umbral_sin)),
            "ece": ece(p_pru_sin, y_pru),
            "ece_p_frustracion": ece_binaria(p_pru_sin[:, IDX_FRUSTRACION], yb_pru),
        },
        "baselines": base_pru.replace({np.nan: None}).to_dict(orient="records"),
    }
    MARCA.write_text(json.dumps(resultado, indent=2, ensure_ascii=False))

if resultado is not None:
    print(json.dumps(resultado, indent=2, ensure_ascii=False))
    y_pru = np.array([CLASES.index(c) for c in pred_df["clase_real"]])
    pred_pru = np.array([CLASES.index(c) for c in pred_df["clase_pred"]])
    print(classification_report(y_pru, pred_pru, labels=range(len(CLASES)),
                                target_names=[NOMBRES[c] for c in CLASES], zero_division=0))
    dibujar_matriz(y_pru, pred_pru, "Prueba (corrida única)", "matriz_prueba.png")"""))

# ---------------------------------------------------------------------------
cells.append(md(r"""## 8. Errores y fuera de dominio

**Los 20 errores más informativos** son los equivocados con mayor confianza. Salen de prueba; si prueba tiene menos de 20, se completan con errores de validación y la columna `conjunto` lo dice (hay que declararlo en el PDF). Mientras la prueba no se use, la celda muestra solo errores de validación, para ir viendo los tipos de falla. Se exportan a `errores_para_agrupar.csv` con dos columnas vacías, `tipo_falla` e `hipotesis`, para llenarlas a mano. Tipos esperados: pelo sobre los ojos, imagen movida, perro de perfil, anticipación confundida con frustración, ensayo sin reacción del perro, luz cálida o contraluz.

**Diez entradas fuera de dominio.** Copia `data/ood/ood_plantilla.csv` a `data/ood/ood.csv` y agrega las 10 imágenes. La celda usa la misma función de predicción que la aplicación (`comun/prediccion.py`), con las mismas reglas de rechazo, y muestra qué responde contra lo que debería responder."""))

cells.append(code(r"""pred_val_df = val[["archivo", "perro", "sesion", "clase"]].rename(columns={"clase": "clase_real"})
pred_val_df["clase_pred"] = [CLASES[i] for i in p_val_cal.argmax(1)]
pred_val_df["confianza"] = p_val_cal.max(1)
pred_val_df["conjunto"] = "validacion"


def peores(df):
    return df[df["clase_real"] != df["clase_pred"]].sort_values("confianza", ascending=False)


if pred_df is None:
    print("Prueba sin usar: errores de VALIDACIÓN, solo para desarrollo.")
    errores = peores(pred_val_df).head(20).copy()
else:
    errores = peores(pred_df.assign(conjunto="prueba")).head(20)
    if len(errores) < 20:
        print(f"Prueba tiene {len(errores)} errores; se completan con validación.")
        errores = pd.concat([errores, peores(pred_val_df).head(20 - len(errores))])
    errores = errores.copy()
errores["tipo_falla"] = ""
errores["hipotesis"] = ""
destino = DATOS / ("errores_para_agrupar.csv" if pred_df is not None else "errores_validacion.csv")
if destino.exists() and pd.read_csv(destino)["tipo_falla"].notna().any():
    destino = destino.with_name(destino.stem + "_nuevo.csv")
    print(f"El archivo anterior ya tiene tipos de falla llenados a mano; no se sobrescribe.")
errores.to_csv(destino, index=False)
print(f"{len(errores)} errores exportados a {destino.relative_to(REPO)}")

if len(errores):
    filas_fig = int(np.ceil(len(errores) / 5))
    fig, axes = plt.subplots(filas_fig, 5, figsize=(12, 2.7 * filas_fig), squeeze=False)
    for ax in axes.flat:
        ax.axis("off")
    for ax, e in zip(axes.flat, errores.itertuples()):
        ax.imshow(Image.open(REPO / e.archivo))
        ax.set_title(f"{e.perro} ({e.conjunto}): {NOMBRES[e.clase_real]}\n→ {NOMBRES[e.clase_pred]} ({e.confianza:.2f})", fontsize=7.5)
    plt.tight_layout()
    fig.savefig(FIGS / ("errores_prueba.png" if pred_df is not None else "errores_validacion.png"), dpi=150)
    plt.show()"""))

cells.append(code(r"""ood_csv = REPO / "data" / "ood" / "ood.csv"
if not ood_csv.exists():
    print("Copia data/ood/ood_plantilla.csv a data/ood/ood.csv y agrega las 10 imágenes.")
else:
    filas = []
    for r in pd.read_csv(ood_csv).itertuples():
        res = predecir(modelo, Image.open(REPO / "data" / "ood" / r.archivo), T_opt, UMBRAL, UMBRAL_RECHAZO, DEV)
        filas.append({"archivo": r.archivo, "descripcion": r.descripcion, "esperado": r.respuesta_esperada,
                      "responde": res["respuesta"], "motivo": res["motivo"],
                      "confianza": None if res["confianza"] is None else round(res["confianza"], 3),
                      "ms": round(res["ms"], 1)})
    display(pd.DataFrame(filas))"""))

cells.append(md(r"""## Cómputo total

La regla dura es menos de 20 minutos. El modelo final se mide aparte; el total incluye además las alternativas y el análisis de un perro fuera. Se declaran las dos cifras."""))

cells.append(code(r"""MINUTOS["cuaderno completo"] = (time.time() - T_INICIO) / 60
ruta_tiempos = FIGS / "tiempos.json"
if MINUTOS.get("modelo final") is not None:  # solo cuando hubo entrenamiento; no pisa la cifra al recargar
    ruta_tiempos.write_text(json.dumps({**MINUTOS, "dispositivo": str(DEV)}, indent=2, ensure_ascii=False))
    display(pd.Series(MINUTOS, name="minutos").round(2))
elif ruta_tiempos.exists():
    print("Cómputo de la corrida en que se entrenó el modelo entregado:")
    print(ruta_tiempos.read_text())"""))

cells.append(md(r"""## Para el PDF

- Caso y costo de cada error: sección de introducción.
- Datos y etiquetado: `docs/protocolo.md`, la sección 1 (cuántos cuadros, horas de recorte y kappa del segundo etiquetador).
- Decisiones y alternativas descartadas, con cifra: calibración (sección 5, `alternativas.csv`), pesos por clase y aumentos (sección 5), anticipación de 3 s contra 5 s y frustración de 10 s contra 55 s (`docs/protocolo.md`), recorte manual contra detector preentrenado (regla dura).
- Evaluación con cifras: los cuatro baselines, matrices, barrido de umbral, ECE de 3 clases y de P(frustración) antes y después, y `prueba_usada.json` (calibrado y sin calibrar).
- Cómputo: `figures/tiempos.json`.
- Análisis de errores: `errores_para_agrupar.csv` agrupado, con Grad-CAM.
- Qué invalidaría la aplicación: otros perros, otra cámara, otra luz, y que el contexto no garantiza la emoción."""))

nb = nbf.v4.new_notebook()
nb.metadata = {
    "kernelspec": {"display_name": "Python 3 (ipykernel)", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.12"},
}
nb.cells = cells
OUT.parent.mkdir(parents=True, exist_ok=True)
nbf.write(nb, OUT)
print(f"Escrito {OUT.relative_to(REPO)} con {len(cells)} celdas")
