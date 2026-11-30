"""Pestañas de resultados y del proyecto en la app.

Lee `figures/resumen_app.json` (lo escribe `scripts/resumen_app.py`) y las figuras que genera el notebook.
Si falta algo, muestra un aviso en lugar de fallar.
"""

from __future__ import annotations

import base64
import csv
import json
from html import escape
from pathlib import Path

import gradio as gr

import graficas as gf

REPO = Path(__file__).resolve().parents[1]
FIGS = REPO / "figures"
RECURSOS = Path(__file__).resolve().parent / "recursos"
NOMBRE = {"anticipacion": "Anticipación", "frustracion": "Frustración", "neutral": "Neutral"}
PERROS = {"Ines": "Inés", "Miguel": "Miguel", "Moka": "Moka", "Patricio": "Patricio", "Teo": "Teo"}


def data_uri(ruta: Path) -> str:
    """Incrusta una imagen chica en el HTML, para no tener que abrir rutas del servidor."""
    return "data:image/jpeg;base64," + base64.b64encode(ruta.read_bytes()).decode() if ruta.exists() else ""


def cargar_resumen() -> dict | None:
    ruta = FIGS / "resumen_app.json"
    return json.loads(ruta.read_text()) if ruta.exists() else None


def aviso(texto: str) -> str:
    return f'<div class="moka-aviso">{texto}</div>'


def tarjetas(items: list[tuple[str, str, str]]) -> str:
    """items: (valor, etiqueta, nota)."""
    celdas = "".join(f'<div class="moka-stat"><div class="moka-stat-valor">{v}</div>'
                     f'<div class="moka-stat-etiqueta">{e}</div><div class="moka-stat-nota">{n}</div></div>'
                     for v, e, n in items)
    return f'<div class="moka-stats">{celdas}</div>'


def barras(filas: list[tuple[str, float, str]], maximo: float, formato: str = "{:.0f}", nota: str = "") -> str:
    """filas: (etiqueta, valor, clase CSS del color). El ancho de cada barra es proporcional al valor."""
    html = []
    for etiqueta, valor, clase in filas:
        ancho = 100 * valor / maximo if maximo else 0
        html.append(f'<div class="moka-hbar"><span class="moka-hbar-etiqueta">{escape(etiqueta)}</span>'
                    f'<span class="moka-hbar-pista"><span class="moka-hbar-relleno {clase}" style="width:{ancho:.1f}%">'
                    f'</span></span><span class="moka-hbar-valor">{formato.format(valor)}</span></div>')
    pie = f'<p class="moka-nota">{nota}</p>' if nota else ""
    return f'<div class="moka-hbars">{"".join(html)}</div>{pie}'


def figura(nombre: str, titulo: str) -> None:
    ruta = FIGS / nombre
    if ruta.exists():
        gr.Image(str(ruta), label=titulo, interactive=False, buttons=["fullscreen"], elem_classes="moka-figura",
                 min_width=300)  # en celular las figuras de una fila se apilan
    else:
        gr.HTML(aviso(f"Falta <code>figures/{nombre}</code>: corre el notebook para generarla."))


def grupos_errores() -> str:
    ruta = FIGS / "errores_grupos.csv"
    if not ruta.exists():
        return aviso("Falta <code>figures/errores_grupos.csv</code>: corre <code>scripts/errores_agrupados.py</code>.")
    filas = "".join(
        f"<tr><td><strong>{escape(r['tipo_falla'])}</strong><br><span class='moka-tenue'>{escape(r['perros'])}</span></td>"
        f"<td>{r['casos']}</td><td style='white-space:normal'>{escape(r['hipotesis'])}</td></tr>"
        for r in csv.DictReader(ruta.open(encoding="utf-8")))
    return ("<div class='moka-tabla-envoltura'><table class='moka-tabla moka-tabla-errores'><thead><tr><th>Tipo de falla</th>"
            f"<th>Casos</th><th>Hipótesis y siguiente medición</th></tr></thead><tbody>{filas}</tbody></table></div>")


def texto(md: str) -> None:
    gr.Markdown(md, elem_classes="moka-texto")


def plot(fig, **kw) -> gr.Plot:
    return gr.Plot(fig, show_label=False, container=True, elem_classes="moka-plot", **kw)


def pestana_resultados() -> None:
    g = gf.cargar()  # datos de las gráficas interactivas; si faltan, se usan las PNG del notebook
    r = cargar_resumen()
    if r is None:
        gr.HTML(aviso("Falta <code>figures/resumen_app.json</code>. Genéralo con "
                      "<code>uv run python scripts/resumen_app.py</code>."))
        return
    m, v, p, d = r["modelo"], r["validacion"], r["prueba"], r["datos"]
    u = m["umbral_frustracion"]

    with gr.Tabs(elem_classes="moka-subtabs", overflow_behavior="wrap"):
        with gr.Tab("Cómo aprendió"):
            texto(f"La red se entrenó desde cero con las sesiones S01 y S02 y se ajustó con S03 (validación, "
                  f"{v['n']} recortes). La decisión no usa la clase más probable: compara P(frustración) con un "
                  f"umbral elegido para minimizar el costo, porque no atender a un perro frustrado cuesta "
                  f"{m['costo_fn']:.0f} y una falsa alarma cuesta {m['costo_fp']:.0f}.")
            gr.HTML(tarjetas([
                (f"{v['exactitud']:.2f}", "exactitud en validación", "tres clases; el azar da 0.33"),
                (f"{v['costo_umbral']:.0f}", f"costo por 1000 con umbral {u:.2f}",
                 f"con 0.5 sería {v['costo_umbral_05']:.0f}"),
                (f"{m['temperatura']:.2f}", "temperatura", f"ECE {v['ece']:.3f} tras calibrar"),
                (f"{m['minutos_entrenamiento']:.1f} min", "entrenamiento", f"en {m['tiempos']['dispositivo'].upper()}; límite 20"),
            ]))
            with gr.Row(equal_height=True):
                if g:
                    plot(gf.perdida(g), min_width=300)
                    plot(gf.barrido(g, u, m["costo_fn"], m["costo_fp"], v["baselines"]["siempre atender"]),
                         min_width=300)
                else:
                    figura("curva_perdida.png", "Pérdida por época")
                    figura("barrido_umbral.png", "Costo según el umbral")
            with gr.Row(equal_height=True):
                if g:
                    plot(gf.matriz_validacion(g), min_width=300)
                else:
                    figura("matriz_validacion.png", "Matriz de confusión en validación")
                figura("fiabilidad_validacion.png", "Diagrama de fiabilidad")
            alt = v["alternativas"]
            gr.HTML("<h3 class='moka-h3'>Variantes probadas (costo por 1000 en validación)</h3>" + barras(
                [(a["variante"], a["costo_por_1000"], "moka-acento" if i == 0 else "moka-gris") for i, a in enumerate(alt)],
                max(a["costo_por_1000"] for a in alt) * 1.05,
                nota="Menos es mejor. En S03, por sí sola, la versión sin aumentos sale más barata; se conservaron los "
                     "aumentos porque el criterio, fijado antes, era la pérdida promedio en dos fechas."))

        with gr.Tab("Aprendizaje en 3D"):
            if not g:
                gr.HTML(aviso("Falta <code>figures/graficas_app.json</code>. Genéralo con "
                              "<code>uv run python scripts/datos_graficas.py</code>."))
            else:
                var = g["pca"]["varianza"]
                texto(f"Antes de decidir la clase, la red resume cada cara en 256 números. Aquí están los "
                      f"{len(g['pca']['x'])} recortes de entrenamiento y validación, proyectados en las tres direcciones "
                      f"que más varían (PCA, {100 * sum(var):.0f} % de la varianza). Gira la nube con el dedo o el mouse, "
                      "o pulsa «Girar», y cambia el color.\n\n"
                      "**Qué se ve:** los puntos se agrupan por **perro** y por **día**, no por emoción. Con los 15 vecinos "
                      "más cercanos en esta nube se adivina el perro el 71 % de las veces (al azar, 29 %) y la sesión "
                      "el 56 % (41 %), pero la emoción solo el 29 %, menos que decir siempre la clase más común (46 %). "
                      "Es la misma conclusión del reporte: la red aprendió quién es y qué día fue, no cómo se siente.")
                color = gr.Radio([("Emoción (contexto)", "clase"), ("Perro", "perro"), ("Sesión", "sesion")],
                                 value="clase", label="Colorear por", elem_classes="moka-radio")
                nube = plot(gf.pca(g, "clase"))
                color.change(lambda c: gf.pca(g, c), color, nube, api_visibility="private")

                gr.HTML("<h3 class='moka-h3'>Probabilidades en 3D</h3>")
                texto("Cada punto es un recorte, colocado según las tres probabilidades que da el modelo (suman 1, así que "
                      "caen sobre el triángulo). Un modelo seguro pondría los puntos cerca de las esquinas; MokaCNN los "
                      "junta en una bolita cerca de (0.26, 0.29, 0.45): casi siempre dice neutral con poca confianza, y "
                      "por eso el umbral de frustración de 0.23 avisa casi siempre.")
                conjunto = gr.Radio([("Validación (S03)", "validacion"), ("Prueba (S04, guardada)", "prueba")],
                                    value="validacion", label="Conjunto", elem_classes="moka-radio")
                tri = plot(gf.simplex(g, "validacion"))
                conjunto.change(lambda c: gf.simplex(g, c), conjunto, tri, api_visibility="private")

        with gr.Tab("Prueba única"):
            fecha = p["fecha"][:10]
            texto(f"La prueba es la sesión S04, grabada otro día, y se corrió **una sola vez** ({fecha}). "
                  f"El modelo casi siempre responde neutral: no distingue las expresiones entre días, y su costo "
                  f"queda apenas por debajo de «siempre atender» y por arriba de una regla simple de brillo.")
            gr.HTML(tarjetas([
                (f"{p['n']}", "recortes de prueba", "sesión S04, cinco perros"),
                (f"{p['exactitud']:.2f}", "exactitud", "neutral es el 53 % de la prueba"),
                (f"{p['costo']:.0f}", "costo por 1000", f"umbral {u:.2f}"),
                (f"{p['ece']:.3f}", "error de calibración (ECE)", f"{p['ece_p_frustracion']:.3f} en P(frustración)"),
            ]))
            b = p["baselines"]
            filas = [("Modelo Moka", p["costo"], "moka-acento"), ("Siempre atender", b["siempre atender"], "moka-gris"),
                     ("Nunca atender", b["nunca atender"], "moka-gris"),
                     ("Regla de brillo", b["brillo más cercano"], "moka-gris")]
            gr.HTML("<h3 class='moka-h3'>Costo por cada 1000 casos (menos es mejor)</h3>"
                    + barras(filas, max(x[1] for x in filas) * 1.05,
                             nota="La regla de brillo fue la peor en validación (839) y la mejor en prueba: "
                                  "la luz de cada sesión pesa más que la cara."))
            filas_clase = "".join(
                f"<tr><td><span class='moka-chip moka-{c['clase']}'>{NOMBRE[c['clase']]}</span></td>"
                f"<td>{c['n']}</td><td>{c['predichos']}</td><td>{c['precision']:.2f}</td><td>{c['recall']:.2f}</td></tr>"
                for c in p["por_clase"])
            # Apiladas: en una fila, el ancho mínimo de la tabla estiraba la página en el celular.
            gr.HTML("<h3 class='moka-h3'>Por clase</h3><div class='moka-tabla-envoltura'><table class='moka-tabla'>"
                    "<thead><tr><th>Clase</th><th>Reales</th><th>Predichos</th><th>Precisión</th>"
                    f"<th>Recall</th></tr></thead><tbody>{filas_clase}</tbody></table></div>")
            if g:
                plot(gf.matriz_prueba(g))
            else:
                figura("matriz_prueba.png", "Matriz de confusión en prueba")

        with gr.Tab("Qué mira la red"):
            texto("Grad-CAM marca las zonas que más empujan la predicción. En lugar de ojos, hocico o boca, la red "
                  "mira una mancha ancha sobre toda la cabeza, sobre todo en los perros oscuros; en el de pelo claro "
                  "se va al fondo. Se apoya en la masa oscura de la cara y en la luz de la sesión.")
            figura("grad_cam_validacion.png", "Grad-CAM en validación")
            texto("**Los 20 errores más informativos de la prueba**, uno por ensayo. Los 20 de mayor confianza eran "
                  "cuadros seguidos de solo seis ensayos (17 de Teo), así que se tomó el error más confiado de cada "
                  "ensayo, cubriendo los cinco perros, las dos cámaras y los tres tipos de confusión, y se agruparon "
                  "por tipo de falla viendo cada recorte (`scripts/errores_agrupados.py`).")
            gr.HTML(grupos_errores())
            figura("errores_prueba_20.png", "20 errores de prueba agrupados por tipo de falla")

        with gr.Tab("Datos y perros"):
            caras = "".join(
                f"<figure class='moka-perro'><img src='{data_uri(RECURSOS / 'perros' / (k.lower() + '.jpg'))}' "
                f"alt='Cara de {PERROS[k]}'><figcaption><strong>{PERROS[k]}</strong>"
                f"<span>{x['total']} recortes</span></figcaption></figure>"
                for x in d["perros"] for k in [x["perro"]])
            gr.HTML(f"<div class='moka-perros'>{caras}</div>")
            texto(f"{d['total']} recortes en cuatro fechas. La partición es **por fecha**, nunca por cuadro: "
                  "los cuadros de un mismo video son casi idénticos y mezclarlos inflaría el resultado. "
                  "La etiqueta sale del contexto provocado en cada ensayo, no de cómo se ve la cara.")
            nombre_conj = {"entrenamiento": "Entrenamiento", "validacion": "Validación", "prueba": "Prueba"}
            filas_s = "".join(
                f"<tr><td><strong>{s['sesion']}</strong></td><td>{s['fecha']}</td>"
                f"<td><span class='moka-conj moka-conj-{s['conjunto']}'>{nombre_conj[s['conjunto']]}</span></td>"
                f"<td>{s['anticipacion']}</td><td>{s['frustracion']}</td><td>{s['neutral']}</td><td>{s['total']}</td></tr>"
                for s in d["sesiones"])
            gr.HTML("<h3 class='moka-h3'>Recortes por sesión y clase</h3><div class='moka-tabla-envoltura'>"
                    "<table class='moka-tabla'><thead><tr><th>Sesión</th><th>Fecha</th><th>Conjunto</th>"
                    "<th><span class='moka-punto moka-anticipacion'></span>Anticipación</th>"
                    "<th><span class='moka-punto moka-frustracion'></span>Frustración</th>"
                    "<th><span class='moka-punto moka-neutral'></span>Neutral</th><th>Total</th></tr></thead>"
                    f"<tbody>{filas_s}</tbody></table></div>")
            lodo = d["un_perro_fuera"]
            gr.HTML("<h3 class='moka-h3'>Un perro fuera (exactitud con un perro que la red no vio)</h3>"
                    + barras([(PERROS.get(x["perro fuera"], x["perro fuera"]), x["exactitud"], "moka-acento") for x in lodo],
                             1.0, "{:.2f}", nota="Con tres clases el azar da 0.33. Se calculó solo con entrenamiento y "
                                                 "validación, sin tocar la prueba."))


def pestana_proyecto(ruta_pdf: Path) -> None:
    texto("""
### ¿Qué hace?

Una red convolucional propia, entrenada desde cero, mira la cara de uno de mis cinco Shih Tzu (Moka, Inés, Patricio, Teo y Miguel) y estima si muestra **anticipación positiva**, **frustración** o un estado **neutral**. Es la Práctica 1 de ITI5513 Inteligencia Artificial (Universidad Anáhuac).

### ¿De dónde salen las etiquetas?

Del contexto provocado en cada ensayo, siguiendo el protocolo de Haifa y Lincoln (Scientific Reports, 2022), adaptado del experimento de Bremhorst y colaboradores (2019):

- **Anticipación:** se pone un premio en un plato a la vista y fuera de su alcance; durante los 5 s siguientes el perro lo espera, y luego el plato baja.
- **Frustración:** el premio no llega a los 5 s. La ventana va de 5 a 15 s y el ensayo siempre termina con el premio.
- **Neutral:** el perro descansa sin premio a la vista durante 60 s.

### ¿Por qué el umbral de frustración es 0.23?

No atender a un perro frustrado (falso negativo) cuesta 3; atenderlo sin necesidad (falso positivo) cuesta 1. Con esos costos, el umbral que minimiza el costo en validación es bajo, así que la app avisa aunque frustración no sea la clase más probable.

### ¿Cuándo no usarla?

**Con estos resultados no debe usarse para decidir si atender a un perro.** En la prueba no supera de forma útil a «siempre atender». Tampoco sirve con otros perros u otras razas, con fotos de cuerpo entero o de perfil, ni con imágenes que no sean la cara de un perro: el rechazo por confianza solo atrapa una parte de esas entradas.

### Bienestar animal

La frustración duró como máximo 10 s y cada ensayo terminó con el premio. La sesión se detenía ante cualquier señal de estrés.
""")
    if ruta_pdf.exists():
        gr.DownloadButton("Descargar el reporte (PDF)", value=str(ruta_pdf), variant="secondary")
