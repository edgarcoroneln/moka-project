"""Figuras animadas (GIF) para el reporte en Word, con la paleta de las gráficas de la app.

- `figures/barrido_umbral.gif`: costo en validación según el umbral sobre P(frustración), dibujándose como el
  botón «Reproducir» de la app.
- `figures/pca_3d.gif`: los rasgos de la red en 3D (PCA), girando, coloreados por perro y por emoción.

Word reproduce los GIF en pantalla; al exportar a PDF queda el primer cuadro, así que el primer cuadro es la
figura completa (y se sostiene un momento antes de animar).

Solo lee `figures/graficas_app.json` (validación y PCA de entrenamiento y validación). **No toca la prueba.**

Uso:
    uv run python scripts/figuras_animadas.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
DATOS = json.loads((REPO / "figures" / "graficas_app.json").read_text())

# Misma paleta que app/graficas.py
COLOR_CLASE = {"anticipacion": "#1baf7a", "frustracion": "#eb6834", "neutral": "#2a78d6"}
NOMBRE_CLASE = {"anticipacion": "Anticipación", "frustracion": "Frustración", "neutral": "Neutral"}
COLOR_PERRO = {"Ines": "#2a78d6", "Miguel": "#eb6834", "Moka": "#1baf7a", "Patricio": "#eda100", "Teo": "#e87ba4"}
NOMBRE_PERRO = {"Ines": "Inés", "Miguel": "Miguel", "Moka": "Moka", "Patricio": "Patricio", "Teo": "Teo"}
TINTA, TINTA_2, MUTED, REJILLA, EJE = "#201A18", "#52443D", "#84746C", "#ECE0DC", "#D7C2BA"
C_FN, C_FP, UMBRAL = 3, 1, 0.23

plt.rcParams.update({
    "font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 10,
    "text.color": TINTA, "axes.labelcolor": TINTA_2, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": EJE, "axes.grid": True, "grid.color": REJILLA, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white", "axes.facecolor": "white",
})


def costos(y: np.ndarray, p: np.ndarray, umbrales: np.ndarray) -> np.ndarray:
    frus = y == "frustracion"
    return np.array([1000 * (C_FN * (frus & (p < u)).sum() + C_FP * (~frus & (p >= u)).sum()) / len(y)
                     for u in umbrales])


def barrido(salida: Path) -> None:
    v = DATOS["validacion"]
    y, p = np.array(v["clase"]), np.array(v["p_frustracion"])
    u = np.round(np.arange(0, 1.0001, 0.01), 2)
    c = costos(y, p, u)
    c_u = float(costos(y, p, np.array([UMBRAL]))[0])
    siempre = float(costos(y, p, np.array([0.0]))[0])

    fig, ax = plt.subplots(figsize=(5.2, 3.3), dpi=110)
    fig.subplots_adjust(left=0.15, right=0.97, top=0.86, bottom=0.17)
    ax.set_xlim(0, 1)
    ax.set_ylim(min(c) * 0.9, max(c) * 1.06)
    ax.set_xlabel("umbral sobre P(frustración)")
    ax.set_ylabel("costo por cada 1000 casos")
    ax.set_title("Costo en validación según el umbral", loc="left", fontsize=11, color=TINTA)
    ax.axhline(siempre, color=MUTED, lw=1, ls=":")
    ax.text(0.99, siempre, f"siempre atender: {siempre:.0f}", ha="right", va="bottom", color=TINTA_2, fontsize=9)
    linea, = ax.plot([], [], color="#2a78d6", lw=2, label="MokaCNN (calibrada)")
    punto, = ax.plot([], [], "o", ms=9, color="#eb6834", mec="white", mew=2, label=f"umbral elegido {UMBRAL:.2f}")
    nota = ax.text(UMBRAL + 0.02, c_u, "", color=TINTA, fontsize=9, va="top")
    ax.legend(loc="upper right", bbox_to_anchor=(1, 0.93), frameon=False, fontsize=8.5, labelcolor=TINTA_2)

    pasos = list(range(3, len(u) + 1, 3)) + [len(u)]
    # Primer cuadro: la figura completa (es la que queda en el PDF); se sostiene ~1.5 s y luego se dibuja.
    cuadros = ["fin"] * 15 + pasos + ["fin"] * 25

    def dibujar(k):
        if k == "fin":
            linea.set_data(u, c)
            punto.set_data([UMBRAL], [c_u])
            nota.set_text(f"{c_u:.0f} por 1000")
        else:
            linea.set_data(u[:k], c[:k])
            j = int(np.argmin(c[:k]))
            punto.set_data([u[j]], [c[j]])
            nota.set_text("")
        return linea, punto, nota

    FuncAnimation(fig, dibujar, frames=cuadros, blit=False).save(salida, writer=PillowWriter(fps=12))
    plt.close(fig)


def pca(salida: Path) -> None:
    d = DATOS["pca"]
    x, yy, z = map(np.array, (d["x"], d["y"], d["z"]))
    perro, clase = np.array(d["perro"]), np.array(d["clase"])
    var = d["varianza"]
    fig = plt.figure(figsize=(7.2, 3.5), dpi=100)
    fig.subplots_adjust(left=0.0, right=1.0, top=0.84, bottom=0.03, wspace=0.0)
    fig.suptitle(f"Rasgos de la red en 3D (PCA, {100 * sum(var):.0f} % de la varianza; entrenamiento y validación)",
                 fontsize=10.5, color=TINTA, x=0.02, ha="left")
    paneles = [("Por perro: el vecino acierta el 71 %", perro, COLOR_PERRO, NOMBRE_PERRO),
               ("Por emoción: el vecino acierta el 29 %", clase, COLOR_CLASE, NOMBRE_CLASE)]
    ejes = []
    orden = np.random.default_rng(42).permutation(len(x))  # mezcla para que ningún grupo tape a los demás
    for i, (titulo, grupo, colores, nombres) in enumerate(paneles):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d")
        cols = np.array([colores[g] for g in grupo])
        ax.scatter(x[orden], yy[orden], z[orden], c=cols[orden], s=3, alpha=0.7, linewidths=0, depthshade=False)
        ax.set_title(titulo, fontsize=9.5, color=TINTA_2, pad=0)
        ax.set_xlabel(f"CP1 {100 * var[0]:.0f} %", fontsize=7.5, labelpad=-10)
        ax.set_ylabel(f"CP2 {100 * var[1]:.0f} %", fontsize=7.5, labelpad=-10)
        ax.set_zlabel(f"CP3 {100 * var[2]:.0f} %", fontsize=7.5, labelpad=-12)
        ax.tick_params(labelsize=0, length=0)
        for eje in (ax.xaxis, ax.yaxis, ax.zaxis):
            eje.set_pane_color((0.99, 0.97, 0.96, 1))
            eje._axinfo["grid"]["color"] = REJILLA
        manijas = [plt.Line2D([], [], ls="", marker="o", ms=5, color=colores[g]) for g in colores]
        ax.legend(manijas, [nombres[g] for g in colores], loc="lower center", bbox_to_anchor=(0.5, -0.06), ncol=5,
                  frameon=False, fontsize=7.5, handletextpad=0.1, columnspacing=0.6, labelcolor=TINTA_2)
        ax.view_init(elev=22, azim=-60)
        ejes.append(ax)

    n = 48
    angulos = [-60] * 10 + list(np.linspace(-60, 300, n, endpoint=False))

    def girar(a):
        for ax in ejes:
            ax.view_init(elev=22, azim=a)
        return ejes

    FuncAnimation(fig, girar, frames=angulos, blit=False).save(salida, writer=PillowWriter(fps=10))
    plt.close(fig)


def main() -> None:
    barrido(REPO / "figures" / "barrido_umbral.gif")
    pca(REPO / "figures" / "pca_3d.gif")
    for f in ("barrido_umbral.gif", "pca_3d.gif"):
        print(f"-> figures/{f} ({(REPO / 'figures' / f).stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
