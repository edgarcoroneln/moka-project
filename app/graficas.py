"""Gráficas interactivas (Plotly) para la pestaña de resultados.

Lee `figures/graficas_app.json` (lo escribe `scripts/datos_graficas.py`). Si falta, la pestaña usa las
figuras PNG del notebook.

Animaciones: Gradio dibuja las figuras con `Plotly.react` y descarta los cuadros (`frames`). Por eso los
cuadros viajan en `layout.meta.moka` y un script del navegador (ANIMACION, se pasa en `head`) los vuelve
a agregar; así funcionan el botón «Reproducir» y la rotación en 3D.

Paleta: los tonos categóricos de referencia, validados sobre fondo blanco (las gráficas siempre van sobre
blanco, en tema claro y oscuro, igual que las figuras del notebook).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import plotly.graph_objects as go

REPO = Path(__file__).resolve().parents[1]
RUTA = REPO / "figures" / "graficas_app.json"

CLASES = ["anticipacion", "frustracion", "neutral"]
NOMBRE = {"anticipacion": "Anticipación", "frustracion": "Frustración", "neutral": "Neutral"}
PERROS = {"Ines": "Inés", "Miguel": "Miguel", "Moka": "Moka", "Patricio": "Patricio", "Teo": "Teo"}
# Orden fijo de la paleta: azul, naranja, aqua, amarillo, magenta. El color sigue a la entidad.
COLOR_CLASE = {"neutral": "#2a78d6", "frustracion": "#eb6834", "anticipacion": "#1baf7a"}
COLOR_PERRO = {"Ines": "#2a78d6", "Miguel": "#eb6834", "Moka": "#1baf7a", "Patricio": "#eda100", "Teo": "#e87ba4"}
COLOR_SESION = {"S01": "#2a78d6", "S02": "#eb6834", "S03": "#1baf7a"}
RAMPA = [[0, "#f3f8fe"], [0.25, "#cde2fb"], [0.5, "#86b6ef"], [0.75, "#2a78d6"], [1, "#104281"]]

TINTA, TINTA_2, MUTED, REJILLA, EJE = "#201A18", "#52443D", "#84746C", "#ECE0DC", "#D7C2BA"
FUENTE = "Instrument Sans, system-ui, sans-serif"
CONFIG = {"displaylogo": False, "responsive": True,
          "modeBarButtonsToRemove": ["select2d", "lasso2d", "autoScale2d", "toImage"]}


def cargar() -> dict | None:
    return json.loads(RUTA.read_text()) if RUTA.exists() else None


def base(fig: go.Figure, alto: int, titulo: str = "") -> go.Figure:
    fig.update_layout(
        height=alto, paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
        font=dict(family=FUENTE, size=13, color=TINTA),
        title=dict(text=titulo, x=0.01, xanchor="left", font=dict(size=15, color=TINTA)) if titulo else None,
        margin=dict(l=56, r=20, t=56 if titulo else 24, b=48),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=EJE, font=dict(family=FUENTE, color=TINTA)),
        legend=dict(orientation="h", y=-0.18, x=0, font=dict(color=TINTA_2)),
    )
    fig.update_xaxes(gridcolor=REJILLA, linecolor=EJE, zeroline=False, tickfont=dict(color=MUTED),
                     title_font=dict(color=TINTA_2))
    fig.update_yaxes(gridcolor=REJILLA, linecolor=EJE, zeroline=False, tickfont=dict(color=MUTED),
                     title_font=dict(color=TINTA_2))
    return fig


def animable(fig: go.Figure, cuadros: list[dict], etiqueta: str, duracion: int, transicion: int = 0,
             redraw: bool = False, auto: bool = False, y_boton: float = 1.13) -> go.Figure:
    """Guarda los cuadros en layout.meta (ver docstring) y agrega el botón que los reproduce."""
    opciones = {"frame": {"duration": duracion, "redraw": redraw}, "transition": {"duration": transicion},
                "mode": "immediate", "fromcurrent": False}
    fig.update_layout(
        meta={"moka": {"frames": cuadros, "opciones": opciones, "auto": auto}},
        updatemenus=[dict(type="buttons", direction="left", x=1, xanchor="right", y=y_boton, yanchor="top",
                          showactive=False, bgcolor="#FDF1EC", bordercolor=EJE, font=dict(color="#54280F", size=12),
                          pad=dict(t=2, b=2, l=6, r=6),
                          buttons=[dict(label=etiqueta, method="animate", args=[None, opciones])])],
    )
    return fig


# ---------- Cómo aprendió ----------

def perdida(d: dict) -> go.Figure:
    h = d["historial"]
    ep, ent, val = h["epoca"], h["entrenamiento"], h["validacion"]
    mejor = ep[int(np.argmin(val))]
    fig = go.Figure([
        go.Scatter(x=ep, y=ent, name="Entrenamiento", mode="lines+markers", line=dict(color="#2a78d6", width=2),
                   marker=dict(size=8, line=dict(color="#FFFFFF", width=2)),
                   hovertemplate="época %{x}<br>entrenamiento %{y:.3f}<extra></extra>"),
        go.Scatter(x=ep, y=val, name="Validación (S03)", mode="lines+markers", line=dict(color="#eb6834", width=2),
                   marker=dict(size=8, line=dict(color="#FFFFFF", width=2)),
                   hovertemplate="época %{x}<br>validación %{y:.3f}<extra></extra>"),
    ])
    fig.add_vline(x=mejor, line=dict(color=MUTED, width=1, dash="dot"))
    fig.add_annotation(x=mejor, y=max(val), text=f"pesos guardados: época {mejor}", showarrow=False,
                       xanchor="left", xshift=6, font=dict(color=TINTA_2, size=12))
    base(fig, 380, "Pérdida por época")
    fig.update_xaxes(title="época", dtick=1, range=[0.6, max(ep) + 0.4])
    fig.update_yaxes(title="pérdida (entropía cruzada)", range=[0.7, max(val) * 1.08])
    cuadros = [{"name": str(k), "data": [{"x": ep[:k], "y": ent[:k]}, {"x": ep[:k], "y": val[:k]}], "traces": [0, 1]}
               for k in range(1, len(ep) + 1)]
    return animable(fig, cuadros, "▶ Reproducir", 450, 300, auto=True)


def costos(y: np.ndarray, p: np.ndarray, umbrales: np.ndarray, c_fn: float, c_fp: float) -> np.ndarray:
    frus = y == "frustracion"
    return np.array([1000 * (c_fn * (frus & (p < u)).sum() + c_fp * (~frus & (p >= u)).sum()) / len(y)
                     for u in umbrales])


def barrido(d: dict, umbral: float, c_fn: float, c_fp: float, siempre_atender: float) -> go.Figure:
    v = d["validacion"]
    y, p = np.array(v["clase"]), np.array(v["p_frustracion"])
    u = np.round(np.arange(0, 1.0001, 0.01), 2)
    c = costos(y, p, u, c_fn, c_fp)
    c_umbral = float(costos(y, p, np.array([umbral]), c_fn, c_fp)[0])
    fig = go.Figure([
        go.Scatter(x=u, y=c, name="MokaCNN (calibrada)", mode="lines", line=dict(color="#2a78d6", width=2),
                   hovertemplate="umbral %{x:.2f}<br>costo %{y:.0f} por 1000<extra></extra>"),
        go.Scatter(x=[umbral], y=[c_umbral], name=f"umbral elegido {umbral:.2f}", mode="markers",
                   marker=dict(size=11, color="#eb6834", line=dict(color="#FFFFFF", width=2)),
                   hovertemplate="umbral %{x:.2f}<br>costo %{y:.0f} por 1000<extra></extra>"),
    ])
    fig.add_hline(y=siempre_atender, line=dict(color=MUTED, width=1, dash="dot"))
    fig.add_annotation(x=1, y=siempre_atender, xanchor="right", yanchor="bottom", showarrow=False,
                       text=f"siempre atender: {siempre_atender:.0f}", font=dict(color=TINTA_2, size=12))
    base(fig, 380, "Costo en validación según el umbral")
    fig.update_xaxes(title="umbral sobre P(frustración)", range=[0, 1])
    fig.update_yaxes(title="costo por cada 1000 casos")
    cuadros = []
    for k in range(5, len(u) + 1, 5):
        j = int(np.argmin(np.abs(u[:k] - umbral))) if u[k - 1] >= umbral else k - 1
        cuadros.append({"name": str(k), "traces": [0, 1],
                        "data": [{"x": u[:k].tolist(), "y": c[:k].tolist()}, {"x": [float(u[j])], "y": [float(c[j])]}]})
    cuadros.append({"name": "fin", "traces": [0, 1],
                    "data": [{"x": u.tolist(), "y": c.tolist()}, {"x": [umbral], "y": [c_umbral]}]})
    return animable(fig, cuadros, "▶ Reproducir", 90, 0, auto=True)


def matriz(reales: list[str], predichas: list[str], titulo: str) -> go.Figure:
    m = np.zeros((3, 3), dtype=int)
    for r, q in zip(reales, predichas):
        m[CLASES.index(r), CLASES.index(q)] += 1
    fila = m / np.maximum(m.sum(1, keepdims=True), 1)
    etiquetas = [NOMBRE[c] for c in CLASES]
    texto = [[f"{m[i, j]}<br>{100 * fila[i, j]:.0f} %" for j in range(3)] for i in range(3)]
    fig = go.Figure(go.Heatmap(
        z=fila, x=etiquetas, y=etiquetas, text=texto, texttemplate="%{text}", colorscale=RAMPA, zmin=0, zmax=1,
        xgap=2, ygap=2, showscale=False,
        customdata=m, hovertemplate="real %{y}<br>predicha %{x}<br>%{customdata} recortes (%{z:.0%} de la fila)<extra></extra>"))
    # Texto claro sobre celdas oscuras y oscuro sobre claras.
    fig.update_traces(textfont=dict(size=13))
    for i in range(3):
        for j in range(3):
            fig.add_annotation(x=etiquetas[j], y=etiquetas[i], text=texto[i][j], showarrow=False,
                               font=dict(size=13, color="#FFFFFF" if fila[i, j] > 0.55 else TINTA))
    fig.update_traces(texttemplate=None)
    base(fig, 360, titulo)
    fig.update_xaxes(title="predicha", side="bottom", showgrid=False)
    fig.update_yaxes(title="real", autorange="reversed", showgrid=False)
    return fig


def matriz_validacion(d: dict) -> go.Figure:
    v = d["validacion"]
    p = np.stack([v["p_anticipacion"], v["p_frustracion"], v["p_neutral"]], 1)
    return matriz(v["clase"], [CLASES[i] for i in p.argmax(1)], "Matriz de confusión en validación (S03)")


def matriz_prueba(d: dict) -> go.Figure:
    return matriz(d["prueba"]["clase"], d["prueba"]["pred"], "Matriz de confusión en la prueba (S04)")


# ---------- 3D ----------

def giro(n: int = 48, r: float = 1.9, z: float = 0.9) -> list[dict]:
    return [{"name": str(i), "layout": {"scene.camera.eye": {"x": r * math.cos(2 * math.pi * i / n),
                                                             "y": r * math.sin(2 * math.pi * i / n), "z": z}}}
            for i in range(n + 1)]


def escena(fig: go.Figure, ejes: tuple[str, str, str], alto: int, titulo: str) -> go.Figure:
    eje = dict(backgroundcolor="#FFFFFF", gridcolor=REJILLA, zerolinecolor=EJE, showspikes=False,
               tickfont=dict(color=MUTED, size=11), title_font=dict(color=TINTA_2, size=12))
    fig.update_layout(scene=dict(xaxis={**eje, "title": ejes[0]}, yaxis={**eje, "title": ejes[1]},
                                 zaxis={**eje, "title": ejes[2]}, aspectmode="cube",
                                 camera=dict(eye=dict(x=1.9, y=0, z=0.9))))
    base(fig, alto, titulo)
    fig.update_layout(margin=dict(l=0, r=0, t=56, b=0), legend=dict(orientation="h", y=0, x=0))
    return animable(fig, giro(), "↻ Girar", 70, 0, redraw=True, y_boton=1.06)


COLORES_PCA = {"clase": (COLOR_CLASE, NOMBRE), "perro": (COLOR_PERRO, PERROS),
               "sesion": (COLOR_SESION, {"S01": "S01 · 23 nov (entrenamiento)", "S02": "S02 · 24 nov (entrenamiento)",
                                         "S03": "S03 · 25 nov (validación)"})}


def pca(d: dict, color: str = "clase") -> go.Figure:
    p = d["pca"]
    colores, nombres = COLORES_PCA[color]
    grupo = np.array(p[color])
    x, y, z = map(np.array, (p["x"], p["y"], p["z"]))
    clase, perro, sesion = np.array(p["clase"]), np.array(p["perro"]), np.array(p["sesion"])
    trazos = []
    for g in colores:
        k = grupo == g
        trazos.append(go.Scatter3d(
            x=x[k], y=y[k], z=z[k], mode="markers", name=nombres[g],
            marker=dict(size=3, color=colores[g], opacity=0.75, line=dict(width=0)),
            customdata=np.stack([[NOMBRE[c] for c in clase[k]], [PERROS[q] for q in perro[k]], sesion[k]], 1),
            hovertemplate="%{customdata[0]} · %{customdata[1]} · %{customdata[2]}<extra></extra>"))
    var = p["varianza"]
    fig = go.Figure(trazos)
    return escena(fig, (f"CP1 ({100 * var[0]:.0f} %)", f"CP2 ({100 * var[1]:.0f} %)", f"CP3 ({100 * var[2]:.0f} %)"),
                  540, f"Rasgos de la red en 3D (PCA, {100 * sum(var):.0f} % de la varianza)")


def simplex(d: dict, conjunto: str = "validacion") -> go.Figure:
    s = d[conjunto]
    pa, pf, pn = map(np.array, (s["p_anticipacion"], s["p_frustracion"], s["p_neutral"]))
    clase, perro = np.array(s["clase"]), np.array(s["perro"])
    trazos = [go.Scatter3d(x=[1, 0, 0, 1], y=[0, 1, 0, 0], z=[0, 0, 1, 0], mode="lines", name="probabilidades posibles",
                           line=dict(color=EJE, width=4), hoverinfo="skip")]
    for c in CLASES:
        k = clase == c
        trazos.append(go.Scatter3d(
            x=pa[k], y=pf[k], z=pn[k], mode="markers", name=f"real: {NOMBRE[c]}",
            marker=dict(size=3, color=COLOR_CLASE[c], opacity=0.8),
            customdata=np.array([PERROS[q] for q in perro[k]]),
            hovertemplate="%{customdata}<br>P(ant.) %{x:.2f} · P(frus.) %{y:.2f} · P(neutral) %{z:.2f}<extra></extra>"))
    nombre = "validación (S03)" if conjunto == "validacion" else "prueba (S04, guardada)"
    fig = go.Figure(trazos)
    fig = escena(fig, ("P(anticipación)", "P(frustración)", "P(neutral)"), 540,
                 f"Probabilidades de cada recorte en 3D, {nombre}")
    fig.update_layout(scene=dict(xaxis=dict(range=[0, 1]), yaxis=dict(range=[0, 1]), zaxis=dict(range=[0, 1])))
    return fig


# Vuelve a agregar los cuadros que Gradio descarta y reproduce una vez las gráficas marcadas «auto»
# cuando quedan a la vista. Se pasa en `head` al lanzar la app.
ANIMACION = """
<script>
(function () {
  function revisar() {
    if (!window.Plotly) return;
    document.querySelectorAll('.js-plotly-plot').forEach(function (div) {
      var m = div.layout && div.layout.meta && div.layout.meta.moka;
      if (!m) return;
      var td = div._transitionData;
      var tiene = td && td._frames && td._frames.length;
      var listo = tiene ? Promise.resolve() : (div.__mokaCargando ? null : (div.__mokaCargando = true,
        window.Plotly.addFrames(div, m.frames).then(function () { div.__mokaCargando = false; })));
      if (!listo) return;
      listo.then(function () {
        var visible = div.offsetParent !== null && div.getBoundingClientRect().top < window.innerHeight;
        if (m.auto && visible && !div.__mokaAuto) {
          div.__mokaAuto = true;
          if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) window.Plotly.animate(div, null, m.opciones);
        }
      });
    });
  }
  setInterval(revisar, 600);
})();
</script>
"""
