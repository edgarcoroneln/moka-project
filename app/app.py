"""Aplicación de Moka: sube o toma una foto de la cara de tu perro.

Devuelve la clase, la probabilidad calibrada, el umbral aplicado y la decisión,
y rechaza entradas atípicas (muy pequeñas, muy oscuras o con confianza baja).

Uso:
    uv run python app/app.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import gradio as gr
import torch
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from comun.modelo import MokaCNN, dispositivo  # noqa: E402
from comun.prediccion import predecir as predecir_caso  # noqa: E402

RUTA = REPO / "models"
DEV = dispositivo()

modelo, config = None, None
if (RUTA / "moka_cnn.pt").exists() and (RUTA / "config.json").exists():
    config = json.loads((RUTA / "config.json").read_text())
    modelo = MokaCNN().to(DEV)
    modelo.load_state_dict(torch.load(RUTA / "moka_cnn.pt", map_location=DEV))
    modelo.eval()


def a_imagen(valor) -> Image.Image | None:
    """El editor de Gradio entrega un diccionario; la imagen recortada está en 'composite'."""
    if valor is None:
        return None
    if isinstance(valor, dict):
        valor = valor.get("composite") if valor.get("composite") is not None else valor.get("background")
    return valor if isinstance(valor, Image.Image) else None


def predecir(valor):
    if modelo is None:
        return {}, "Todavía no hay modelo entrenado. Corre el notebook para crear `models/moka_cnn.pt`."
    img = a_imagen(valor)
    if img is None:
        return {}, "Sube o toma una foto y recórtala a la cara del perro."
    try:
        r = predecir_caso(modelo, img, config["temperatura"], config["umbral_frustracion"],
                          config["umbral_rechazo"], DEV)
    except Exception as e:  # una entrada atípica nunca debe tumbar la aplicación
        return {}, f"**Entrada rechazada**: no pude leer la imagen ({type(e).__name__})."

    umbral = config["umbral_frustracion"]
    if r["respuesta"] == "rechazar":
        # Sin clase ni decisión: mostrar probabilidades aquí haría pensar que sí hubo una predicción.
        titulo = "Entrada rechazada" if not r["probs"] else "No reconozco con confianza la cara de un perro"
        texto = f"**{titulo}**: {r['motivo']}. No doy clase ni decisión; prueba con otra foto de la cara."
        return {}, texto + f"\n\nTiempo de respuesta: {r['ms']:.0f} ms"

    # La clase más probable y la decisión son cosas distintas: la decisión compara solo P(frustración)
    # con un umbral bajo, porque no atender a un perro frustrado cuesta más que una falsa alarma.
    if r["alerta"]:
        decision = (f"**Decisión: atender.** P(frustración) = {r['p_frustracion']:.2f}, igual o mayor que el "
                    f"umbral de {umbral:.2f}.")
        if r["respuesta"] != "Frustración":
            decision += (" El umbral es bajo a propósito: no atender a un perro frustrado cuesta más que una "
                         "falsa alarma, así que avisa aunque frustración no sea la clase más probable.")
    else:
        decision = (f"**Decisión: sin alerta.** P(frustración) = {r['p_frustracion']:.2f}, por debajo del "
                    f"umbral de {umbral:.2f}.")
    texto = f"**Clase más probable: {r['respuesta']}** ({r['confianza']:.2f})\n\n{decision}"
    return r["probs"], texto + f"\n\nTiempo de respuesta: {r['ms']:.0f} ms"


with gr.Blocks(title="Moka") as demo:
    gr.Markdown("# Moka: ¿cómo se siente tu perro?\n"
                "Sube o toma una foto y **recórtala a la cara** del perro con la herramienta de recorte.")
    with gr.Row():
        entrada = gr.ImageEditor(type="pil", sources=["upload", "webcam", "clipboard"],
                                 transforms=("crop",), brush=False, eraser=False, label="Cara del perro")
        with gr.Column():
            salida = gr.Label(num_top_classes=3, label="Probabilidades calibradas")
            texto = gr.Markdown()
    gr.Button("Analizar").click(predecir, entrada, [salida, texto])

if __name__ == "__main__":
    demo.launch()
