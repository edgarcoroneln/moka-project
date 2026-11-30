"""Aplicación de Moka: sube o toma una foto de la cara de tu perro.

Devuelve la clase más probable, las probabilidades calibradas, el umbral aplicado y la decisión,
y rechaza entradas atípicas (muy pequeñas, muy oscuras o con confianza baja). Las pestañas de
resultados muestran cómo aprendió el modelo y qué dio la prueba única.

Uso:
    uv run python app/app.py
"""

from __future__ import annotations

import json
import sys
from html import escape
from pathlib import Path

import gradio as gr
import torch
from PIL import Image, ImageDraw, ImageEnhance, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()  # para que Pillow abra las fotos HEIC del iPhone

APP = Path(__file__).resolve().parent
REPO = APP.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(APP))
from comun.modelo import CLASES, NOMBRES, MokaCNN, dispositivo  # noqa: E402
from comun.prediccion import LADO_MIN, predecir as predecir_caso  # noqa: E402
from resultados import cargar_resumen, data_uri, pestana_proyecto, pestana_resultados  # noqa: E402
from graficas import ANIMACION  # noqa: E402

RUTA = REPO / "models"
DEV = dispositivo()

modelo, config = None, None
if (RUTA / "moka_cnn.pt").exists() and (RUTA / "config.json").exists():
    config = json.loads((RUTA / "config.json").read_text())
    modelo = MokaCNN().to(DEV)
    modelo.load_state_dict(torch.load(RUTA / "moka_cnn.pt", map_location=DEV))
    modelo.eval()


def a_imagen(valor) -> Image.Image | None:
    if isinstance(valor, str):  # por la API también se acepta una ruta
        valor = Image.open(valor)
    return valor if isinstance(valor, Image.Image) else None


# ---------- Foto y recuadro ----------
# Antes se usaba gr.ImageEditor, pero dibuja con WebGL a la densidad de la pantalla y en el iPhone acumulaba
# memoria hasta que Safari cerraba la página. Ahora la foto es una imagen normal: se toca la cara del perro,
# el servidor centra ahí un recuadro cuadrado y recorta. El recorte es lo que ve el modelo.

LADO_FOTO = 1200      # lado mayor de la foto en pantalla; basta para un buen recorte de 112 px
TAMANO_INICIAL = 60   # lado del recuadro, en % del lado corto de la foto


def caja(img: Image.Image, px: float, py: float, pct: float) -> tuple[int, int, int, int]:
    """Recuadro cuadrado con centro en (px %, py %) de la foto, lo más cerca posible sin salirse de ella."""
    w, h = img.size
    lado = min(w, h, max(LADO_MIN, round(min(w, h) * pct / 100)))
    x0 = int(min(max(w * px / 100 - lado / 2, 0), w - lado))
    y0 = int(min(max(h * py / 100 - lado / 2, 0), h - lado))
    return x0, y0, x0 + lado, y0 + lado


def mostrar(img: Image.Image | None, px: float, py: float, pct: float):
    """Foto con el recuadro marcado (fuera de él se oscurece) y el recorte que verá el modelo."""
    if img is None:
        return gr.update(), gr.update()
    c = caja(img, px, py, pct)
    vista = ImageEnhance.Brightness(img).enhance(0.45)
    vista.paste(img.crop(c), c[:2])
    ImageDraw.Draw(vista).rectangle(c, outline="#FFFFFF", width=max(2, round(min(img.size) / 250)))
    return vista, img.crop(c)


def preparar(img: Image.Image, pct: float = TAMANO_INICIAL):
    vista, recorte = mostrar(img, 50, 50, pct)
    return img, vista, recorte, gr.update(value=pct), gr.update(value=50), gr.update(value=50), VACIA


def cargar_foto(ruta):
    """Abre la foto en el servidor (también HEIC del iPhone), la gira según el EXIF y la reduce."""
    if not ruta:
        return (gr.update(),) * 7
    try:
        img = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
    except Exception as e:
        raise gr.Error(f"No pude abrir la foto ({type(e).__name__}).") from e
    img.thumbnail((LADO_FOTO, LADO_FOTO))
    return preparar(img)


# La cámara usa la del navegador (getUserMedia). Funciona en localhost y, en el celular, solo por https
# (ver MOKA_HTTPS abajo); por http el navegador la bloquea y queda «Subir foto», que en el iPhone ofrece
# «Tomar foto». Se pide la cámara trasera si existe; en la compu queda la que haya.
CAMARA = gr.WebcamOptions(mirror=False, constraints={"video": {"facingMode": {"ideal": "environment"},
                                                                "width": {"ideal": 1920}, "height": {"ideal": 1440}}})


def abrir_camara():
    return gr.update(visible=True), None


def foto_camara(img):
    """La foto capturada pasa por el mismo recuadro que una foto subida; luego se cierra la cámara."""
    if img is None:
        return (gr.update(),) * 8
    img = img.convert("RGB")
    img.thumbnail((LADO_FOTO, LADO_FOTO))
    return (*preparar(img), gr.update(visible=False))


def tocar(img, pct, evt: gr.SelectData):
    """Al tocar la foto, el recuadro se centra en ese punto y los controles de posición lo siguen."""
    if img is None or evt.index is None:
        return (gr.update(),) * 4
    px = round(100 * float(evt.index[0]) / img.width)
    py = round(100 * float(evt.index[1]) / img.height)
    return (px, py, *mostrar(img, px, py, pct))


# ---------- Tarjeta de resultado ----------
# El diseño sigue el que se hizo en Stitch: encabezado con insignia, medidor de frustración,
# lista por clase y recuadro «Qué hacer ahora». Los textos son los reales del modelo.

def icono(nombre: str) -> str:
    return f'<span class="material-symbols-outlined" aria-hidden="true">{nombre}</span>'


def tarjeta(cuerpo: str, estado: str) -> str:
    return f'<article class="moka-resultado moka-estado-{estado}">{cuerpo}</article>'


def cabeza(etiqueta: str, titulo: str, insignia: str, tipo: str, nombre_icono: str) -> str:
    return (f'<header class="moka-res-cabeza"><div class="moka-res-titulo"><span class="moka-etiqueta">{etiqueta}</span>'
            f'<h2>{titulo}</h2></div><span class="moka-insignia moka-insignia-{tipo}" role="status">'
            f'{icono(nombre_icono)}<span>{insignia}</span></span></header>')


def recuadro(tipo: str, titulo: str, texto: str, nombre_icono: str = "tips_and_updates") -> str:
    return (f'<div class="moka-recuadro moka-recuadro-{tipo}">{icono(nombre_icono)}'
            f'<div><span class="moka-recuadro-titulo">{titulo}</span><p>{texto}</p></div></div>')


VACIA = tarjeta(f'<div class="moka-vacia">{icono("pets")}<h2>Esperando una foto</h2>'
                "<p>Sube una foto y recórtala a la cara del perro, o carga uno de los ejemplos.</p></div>", "vacia")


def tarjeta_html(r: dict, umbral: float) -> str:
    """Arma la tarjeta a partir del diccionario de `comun.prediccion.predecir`; no decide nada por su cuenta."""
    ms = f'{r["ms"]:.0f} ms'
    if r["respuesta"] == "rechazar":
        titulo = "Entrada rechazada" if not r["probs"] else "No reconozco con confianza la cara de un perro"
        return tarjeta(cabeza("Sin predicción", titulo, "Rechazada", "rechazo", "block")
                       + f'<p class="moka-res-texto">Motivo: {escape(r["motivo"])}. No doy clase ni decisión.</p>'
                       + recuadro("neutro", "Qué hacer ahora", "Prueba con otra foto de frente, recortada a la cara "
                                  "y con buena luz.") + f'<p class="moka-ms">Respuesta en {ms}</p>', "rechazo")

    clase = next(c for c in CLASES if NOMBRES[c] == r["respuesta"])
    pf, alerta = r["p_frustracion"], r["alerta"]
    insignia = (cabeza("Clase más probable", NOMBRES[clase], "Atender", "atender", "warning") if alerta
                else cabeza("Clase más probable", NOMBRES[clase], "Sin alerta", "calma", "check_circle"))

    medidor = (f'<div class="moka-medidor"><div class="moka-medidor-fila"><span class="moka-medidor-nombre">'
               f'Probabilidad de frustración</span><span class="moka-medidor-valor moka-{"alerta" if alerta else "ok"}">'
               f'{100 * pf:.0f}%</span></div>'
               f'<div class="moka-medidor-pista"><span class="moka-medidor-relleno moka-{"alerta" if alerta else "ok"}" '
               f'style="width:{100 * pf:.1f}%"></span><span class="moka-umbral" style="left:{100 * umbral:.0f}%" '
               f'title="umbral {umbral:.2f}"></span></div>'
               f'<div class="moka-medidor-fila moka-medidor-pie"><span><span class="moka-umbral-mini"></span> '
               f'umbral de alerta {umbral:.2f}</span><span class="moka-mono">confianza {r["confianza"]:.2f} · {ms}'
               f'</span></div></div>')

    filas = []
    for c in CLASES:
        p = r["probs"][NOMBRES[c]]
        filas.append(f'<li class="moka-clase-fila{" moka-clase-top" if c == clase else ""}">'
                     f'<span class="moka-punto moka-{c}"></span><span class="moka-clase-nombre">{NOMBRES[c]}</span>'
                     f'<span class="moka-bar-pista"><span class="moka-bar-relleno moka-{c}" style="width:{100 * p:.1f}%">'
                     f'</span></span><span class="moka-mono">{p:.2f}</span></li>')
    lista = f'<div class="moka-seccion"><h3>Probabilidad por clase</h3><ul class="moka-clases">{"".join(filas)}</ul></div>'

    if alerta:
        texto = (f"Revisa si espera algo que no llega (un premio, un juguete, una puerta) y atiéndelo. "
                 f"P(frustración) = {pf:.2f}, igual o mayor que el umbral de {umbral:.2f}.")
        if clase != "frustracion":
            texto += (" El umbral es bajo a propósito: no atender a un perro frustrado cuesta 3 veces más que una "
                      "falsa alarma, así que avisa aunque frustración no sea la clase más probable.")
        caja = recuadro("atender", "Qué hacer ahora", texto)
    else:
        caja = recuadro("calma", "Qué hacer ahora",
                        f"Sin alerta: P(frustración) = {pf:.2f}, por debajo del umbral de {umbral:.2f}. "
                        "Si ves que espera algo, atiéndelo de todos modos: la app es un proyecto de clase.")
    return tarjeta(insignia + medidor + lista + caja, clase)


def predecir(valor) -> str:
    if modelo is None:
        return tarjeta(cabeza("Sin modelo", "Todavía no hay modelo entrenado", "Sin modelo", "rechazo", "block")
                       + '<p class="moka-res-texto">Corre el notebook para crear <code>models/moka_cnn.pt</code>.</p>',
                       "rechazo")
    try:
        img = a_imagen(valor)
        if img is None:
            return VACIA
        r = predecir_caso(modelo, img, config["temperatura"], config["umbral_frustracion"],
                          config["umbral_rechazo"], DEV)
    except Exception as e:  # una entrada atípica nunca debe tumbar la aplicación
        return tarjeta(cabeza("Sin predicción", "Entrada rechazada", "Rechazada", "rechazo", "block")
                       + f'<p class="moka-res-texto">No pude leer la imagen ({type(e).__name__}).</p>', "rechazo")
    return tarjeta_html(r, config["umbral_frustracion"])


# ---------- Ejemplos ----------

EJEMPLOS = [  # (ruta, perro, contexto real); caras de validación (S03), nunca de la prueba
    (APP / "recursos/ejemplos/anticipacion_miguel.png", "Miguel", "Contexto: anticipación"),
    (APP / "recursos/ejemplos/frustracion_moka.png", "Moka", "Contexto: frustración"),
    (APP / "recursos/ejemplos/neutral_ines.png", "Inés", "Contexto: neutral"),
    (REPO / "data/ood/ood_09.jpg", "Dos perros", "Fuera de dominio"),
]
EJEMPLOS = [e for e in EJEMPLOS if e[0].exists()]


def resumen_ejemplo(ruta: Path) -> tuple[str, str]:
    """Lo que dice el modelo de cada ejemplo, calculado al arrancar con la misma función de predicción."""
    if modelo is None:
        return "", "neutro"
    r = predecir_caso(modelo, Image.open(ruta), config["temperatura"], config["umbral_frustracion"],
                      config["umbral_rechazo"], DEV)
    if r["respuesta"] == "rechazar":
        return "rechaza", "neutro"
    return f'{100 * r["p_frustracion"]:.0f}%', "alerta" if r["alerta"] else "ok"


def tarjeta_ejemplo(ruta: Path, perro: str, contexto: str) -> str:
    valor, tono = resumen_ejemplo(ruta)
    mime = "image/png" if ruta.suffix == ".png" else "image/jpeg"
    img = data_uri(ruta).replace("image/jpeg", mime, 1)
    return (f'<div class="moka-ejemplo-cuerpo"><img src="{img}" alt="{escape(perro)}">'
            f'<div class="moka-ejemplo-fila"><strong>{escape(perro)}</strong>'
            f'<span class="moka-mono moka-{tono}" title="P(frustración) según el modelo">{valor}</span></div>'
            f'<p>{escape(contexto)}</p></div>')


def cargador(ruta: Path):
    """Los ejemplos ya son recortes de la cara: el recuadro abarca toda la imagen y se analiza de una vez."""
    def cargar():
        img = Image.open(ruta).convert("RGB")
        grande = img.resize((4 * img.width, 4 * img.height), Image.LANCZOS) if max(img.size) < 300 else img
        original, vista, recorte, tamano, px, py, _ = preparar(grande, 100)  # agrandada solo para verla
        return original, vista, recorte, tamano, px, py, predecir(img)        # se predice con la original
    return cargar


# ---------- Tema ----------
# Paleta de Stitch: primario café, secundario verde azulado y error rojo, con su versión oscura.

class Fuente(gr.themes.GoogleFont):
    """Gradio 6 compara el tema con los incluidos y falla si una fuente se compara con texto."""

    def __eq__(self, otra):
        return isinstance(otra, gr.themes.Font) and super().__eq__(otra)

    __hash__ = gr.themes.GoogleFont.__hash__


TEMA = gr.themes.Base(
    font=[Fuente("Instrument Sans"), "system-ui", "-apple-system", "Segoe UI", "sans-serif"],
    font_mono=[Fuente("Red Hat Mono"), "ui-monospace", "monospace"],
    radius_size=gr.themes.sizes.radius_lg,
).set(
    body_background_fill="#FFF8F6", body_background_fill_dark="#171210",
    body_text_color="#201A18", body_text_color_dark="#ECE0DC",
    body_text_color_subdued="#52443D", body_text_color_subdued_dark="#D7C2BA",
    background_fill_primary="#FFFFFF", background_fill_primary_dark="#241E1C",
    background_fill_secondary="#FDF1EC", background_fill_secondary_dark="#201A18",
    block_background_fill="#FFFFFF", block_background_fill_dark="#241E1C",
    block_border_color="#D7C2BA", block_border_color_dark="#52443D",
    border_color_primary="#D7C2BA", border_color_primary_dark="#52443D",
    block_label_text_color="#52443D", block_label_text_color_dark="#D7C2BA",
    block_title_text_color="#201A18", block_title_text_color_dark="#ECE0DC",
    block_shadow="none", block_shadow_dark="none",
    input_background_fill="#FFFFFF", input_background_fill_dark="#201A18",
    color_accent="#54280F", color_accent_soft="#F8EBE7", color_accent_soft_dark="#3A3330",
    border_color_accent="#54280F", border_color_accent_dark="#FDB793",
    link_text_color="#54280F", link_text_color_dark="#FDB793",
    button_primary_background_fill="#54280F", button_primary_background_fill_dark="#FDB793",
    button_primary_background_fill_hover="#6F3E23", button_primary_background_fill_hover_dark="#F0AB88",
    button_primary_text_color="#FFFFFF", button_primary_text_color_dark="#4F250B",
    button_secondary_background_fill="#FFFFFF", button_secondary_background_fill_dark="#241E1C",
    button_secondary_background_fill_hover="#FDF1EC", button_secondary_background_fill_hover_dark="#2F2926",
    button_secondary_text_color="#54280F", button_secondary_text_color_dark="#FDB793",
    button_secondary_border_color="#D7C2BA", button_secondary_border_color_dark="#52443D",
)
ICONOS = "block,check_circle,dark_mode,info,light_mode,pets,query_stats,science,tips_and_updates,warning"  # en orden alfabético
FUENTES = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
           '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alata&display=swap">'
           '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:'
           f'opsz,wght,FILL,GRAD@24,400,0,0&icon_names={ICONOS}&display=block">')

# ---------- Textos de la página ----------

resumen = cargar_resumen()
emblema = data_uri(APP / "recursos/perros/moka.jpg")

ENCABEZADO = f"""
<header class="moka-barra">
  <div class="moka-marca">
    <img src="{emblema}" alt="" class="moka-emblema">
    <div><span class="moka-nombre">Moka</span><span class="moka-submarca">Práctica 1 · ITI5513 Inteligencia Artificial</span></div>
  </div>
  <div class="moka-barra-der">
    <span class="moka-version" role="status"><span class="moka-version-punto"></span>MokaCNN · prueba única</span>
    <button type="button" class="moka-tema" aria-label="Cambiar entre tema claro y oscuro" title="Cambiar entre tema claro y oscuro">
      <span class="material-symbols-outlined moka-tema-oscuro" aria-hidden="true">dark_mode</span>
      <span class="material-symbols-outlined moka-tema-claro" aria-hidden="true">light_mode</span>
    </button>
  </div>
</header>
"""

INTRO = """
<section class="moka-intro">
  <h1>¿Cómo se siente tu Shih Tzu?</h1>
  <p>Toma o sube una foto de frente de uno de mis cinco perros, recórtala a la cara o prueba con un ejemplo. Una red convolucional
  propia, entrenada desde cero, estima si muestra
  <span class="moka-chip moka-anticipacion">anticipación</span> <span class="moka-chip moka-frustracion">frustración</span>
  o <span class="moka-chip moka-neutral">neutral</span>.</p>
</section>
"""

CABEZA_FOTO = """
<header class="moka-card-cabeza">
  <h2>Fotografía analizada</h2>
  <p>Toma la foto con la cámara o súbela, y <strong>toca la cara del perro</strong> para centrar el recuadro, o muévelo con los controles de abajo. Ajusta su tamaño y pulsa «Analizar».</p>
</header>
"""

PIE_FOTO = ('<p class="moka-card-pie-texto">Usa una foto de frente y con buena luz, a la altura de su cara. «Subir foto» '
            'acepta JPG, PNG y HEIC del iPhone. En el celular, «Usar cámara» abre la cámara del teléfono.</p>')

# Por http (salvo localhost) el navegador no da la cámara y Gradio solo muestra «image.no_webcam_support».
# El script marca la página y, en su lugar, se ve este aviso con un enlace a la copia por https (puerto 7861).
AVISO_HTTPS = ('<div class="moka-aviso-https"><strong>La cámara necesita una conexión segura.</strong> '
               'Abriste la app por http con la dirección de red, y así el navegador no deja usar la cámara. '
               '<span><b>En la Mac donde corre la app:</b> ábrela como localhost, que el navegador sí trata como segura.</span>'
               '<a class="moka-boton-https moka-boton-local" href="#">Abrir en esta computadora (localhost)</a>'
               '<span><b>En el celular:</b> abre la versión https. Su certificado es local, así que la primera vez el '
               'navegador avisa que no es de confianza: en Safari «Mostrar detalles» y «visitar este sitio web»; en Chrome '
               '«Avanzado» y «Continuar». O usa «Subir foto», que en el iPhone ofrece «Tomar foto».</span>'
               '<a class="moka-boton-https" href="#">Abrir versión segura (https)</a></div>')

CAMARA_JS = """
<style>
.moka-aviso-https { display: none; }
body.moka-sin-camara .moka-aviso-https { display: grid; gap: 10px; padding: 14px; border-radius: 12px; font-size: 14px;
  background: var(--moka-aviso-suave); color: var(--moka-sobre-aviso-suave); }
body.moka-sin-camara .moka-camara-visor, body.moka-sin-camara .moka-camara-ayuda { display: none !important; }
.moka-aviso-https span { display: block; }
.moka-boton-local { background: transparent !important; color: var(--moka-primario) !important; border: 1px solid var(--moka-primario); }
.moka-boton-https { justify-self: start; padding: 8px 16px; border-radius: 12px; font-weight: 600; text-decoration: none;
  background: var(--moka-primario); color: var(--moka-sobre-primario, #fff) !important; }
</style>
<script>
(function () {
  function marcar() { if (!window.isSecureContext) document.body.classList.add('moka-sin-camara'); }
  if (document.body) marcar(); else document.addEventListener('DOMContentLoaded', marcar);
  // En el celular, la cámara del navegador exige https con un certificado de confianza, y el nuestro es local.
  // Ahí «Usar cámara» abre la cámara del teléfono con el selector de «Subir foto» (atributo capture), que
  // funciona también por http, y la foto sigue el mismo camino que una subida. En la computadora, el panel de siempre.
  function esCelular() {
    var tactil = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;
    return !!tactil && navigator.maxTouchPoints > 0;
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('#moka-usar-camara');
    if (!b || !esCelular()) return;
    var inp = document.querySelector('.moka-botones-foto input[type=file]');
    if (!inp) return;
    e.preventDefault(); e.stopPropagation();
    var acepta = inp.getAttribute('accept');
    inp.setAttribute('accept', 'image/*');
    inp.setAttribute('capture', 'environment');
    inp.click();
    setTimeout(function () { inp.removeAttribute('capture'); if (acepta) inp.setAttribute('accept', acepta); }, 1500);
  }, true);
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('.moka-boton-https');
    if (!a) return;
    e.preventDefault();
    location.href = a.classList.contains('moka-boton-local') ? 'http://localhost:7860/'
                                                             : 'https://' + location.hostname + ':7861/';
  });
})();
</script>
"""

# Botón de tema: Gradio pone o quita la clase «dark» en <body> según el sistema; el botón la invierte y guarda la
# elección en este navegador. Si Gradio la vuelve a cambiar (al cargar o al cambiar el sistema), se reaplica la guardada.
TEMA_JS = """
<style>
.moka-barra-der { display: flex; align-items: center; gap: 8px; }
.moka-tema { display: grid !important; place-items: center; width: 34px !important; height: 34px !important; min-width: 0; padding: 0 !important;
  line-height: 1; border-radius: 50% !important; cursor: pointer; box-shadow: none !important;
  background: var(--moka-hundido-2) !important; border: 1px solid var(--moka-borde) !important; color: var(--moka-texto) !important; }
.moka-tema:hover { border-color: var(--moka-primario) !important; color: var(--moka-primario) !important; }
.moka-tema:focus-visible { outline: 2px solid var(--moka-primario); outline-offset: 2px; }
.moka-tema .material-symbols-outlined { font-size: 19px; }
.moka-tema-claro { display: none !important; }
body.dark .moka-tema-claro { display: inline-block !important; }
body.dark .moka-tema-oscuro { display: none !important; }
</style>
<script>
(function () {
  var CLAVE = 'moka-tema';
  function guardado() { try { return localStorage.getItem(CLAVE); } catch (e) { return null; } }
  function aplicar() {
    var t = guardado();
    if (!document.body || (t !== 'dark' && t !== 'light')) return;
    var oscuro = document.body.classList.contains('dark');
    if ((t === 'dark') !== oscuro) document.body.classList.toggle('dark', t === 'dark');
  }
  function iniciar() {
    aplicar();
    new MutationObserver(aplicar).observe(document.body, { attributes: true, attributeFilter: ['class'] });
  }
  if (document.body) iniciar(); else document.addEventListener('DOMContentLoaded', iniciar);
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.moka-tema');
    if (!b) return;
    var nuevo = document.body.classList.contains('dark') ? 'light' : 'dark';
    try { localStorage.setItem(CLAVE, nuevo); } catch (err) {}
    document.body.classList.toggle('dark', nuevo === 'dark');
  });
})();
</script>
"""

AYUDA_CAMARA = ('<p class="moka-camara-ayuda">Ponte a la altura de la cara del perro, de frente y con luz. Pulsa el botón '
                'de la cámara para capturar; si tienes varias, elígela en el menú. Si el navegador no la abre, usa «Subir foto».</p>')

CABEZA_EJEMPLOS = (f'<div class="moka-ejemplos-cabeza"><h3>Probar con ejemplos reales</h3>'
                   f'<span>{len(EJEMPLOS)} casos de validación, nunca de la prueba</span></div>')


def franja() -> str:
    total = f'{resumen["datos"]["total"]:,}'.replace(",", " ") if resumen else "4 198"
    minutos = f'{resumen["modelo"]["minutos_entrenamiento"]:.1f}' if resumen else "3.0"
    tarjetas_ = [
        ("01 · Datos propios", "Cinco Shih Tzu de casa",
         f"{total} recortes de cuatro sesiones grabadas en noviembre. La etiqueta sale del contexto provocado en cada "
         "ensayo (protocolo de Haifa y Lincoln), no de cómo se ve la cara."),
        ("02 · CNN desde cero", "MokaCNN, sin preentrenar",
         f"Red convolucional propia, entrenada en {minutos} min. El recorte de la cara es manual; no hay detector ni "
         "pesos preentrenados."),
        ("03 · Uso orientativo", "Proyecto de clase",
         "En la prueba casi siempre dice neutral y no supera a «siempre atender». No la uses para decidir si atender "
         "a un perro; no sustituye a un veterinario o etólogo."),
    ]
    celdas = "".join(f'<div class="moka-franja-celda"><span class="moka-mono moka-franja-etiqueta">{e}</span>'
                     f'<h3>{t}</h3><p>{x}</p></div>' for e, t, x in tarjetas_)
    return f'<section class="moka-franja">{celdas}</section>'


def pie() -> str:
    metrica = (f'Exactitud: validación {resumen["validacion"]["exactitud"]:.2f} · prueba {resumen["prueba"]["exactitud"]:.2f}'
               if resumen else "")
    return (f'<footer class="moka-pie"><span>Moka · Práctica 1 de ITI5513 Inteligencia Artificial, Universidad Anáhuac'
            f'</span><span class="moka-mono">{metrica}</span></footer>')


# ---------- Página ----------

# Desplazan la vista tras cargar o analizar: en celular el resultado queda debajo de la foto.
IR_ANALIZADOR = "() => document.querySelector('.moka-analizador')?.scrollIntoView({behavior: 'smooth', block: 'start'})"
IR_RESULTADO = "() => document.querySelector('.moka-resultado')?.scrollIntoView({behavior: 'smooth', block: 'nearest'})"

with gr.Blocks(title="Moka · ¿cómo se siente tu perro?") as demo:
    gr.HTML(ENCABEZADO)
    with gr.Tabs(elem_classes="moka-tabs", overflow_behavior="wrap"):
        with gr.Tab("Analizador"):
            gr.HTML(INTRO, elem_classes="moka-intro-fila")
            # Los ejemplos van arriba; abajo queda el analizador completo (foto y resultado), para ver juntos
            # la foto cargada y la tarjeta de resultado.
            gr.HTML(CABEZA_EJEMPLOS)
            botones_ejemplo = []
            with gr.Row(elem_classes="moka-ejemplos", equal_height=True):
                for ruta, perro, contexto in EJEMPLOS:
                    with gr.Column(elem_classes="moka-ejemplo", min_width=130):
                        gr.HTML(tarjeta_ejemplo(ruta, perro, contexto))
                        botones_ejemplo.append((ruta, gr.Button("Cargar ejemplo", size="sm", variant="secondary")))
            with gr.Row(equal_height=False, elem_classes="moka-analizador"):
                with gr.Column(scale=7, min_width=320):
                    with gr.Column(elem_classes="moka-card"):
                        with gr.Row(elem_classes="moka-card-cabeza-fila", equal_height=False):
                            gr.HTML(CABEZA_FOTO)
                            with gr.Column(scale=0, min_width=160, elem_classes="moka-botones-foto"):
                                usar_camara = gr.Button("Usar cámara", variant="secondary", size="md", elem_id="moka-usar-camara")
                                subir = gr.UploadButton("Subir foto", file_types=["image", ".heic", ".heif"],
                                                        type="filepath", variant="primary", size="md")
                        with gr.Column(visible=False, elem_classes="moka-camara") as panel_camara:
                            gr.HTML(AVISO_HTTPS)
                            camara = gr.Image(sources=["webcam"], type="pil", label="Cámara", show_label=False,
                                              elem_classes="moka-camara-visor",
                                              height=400, buttons=[], webcam_options=CAMARA)
                            with gr.Row(equal_height=True, elem_classes="moka-camara-pie"):
                                gr.HTML(AYUDA_CAMARA)
                                cerrar_camara = gr.Button("Cerrar cámara", variant="secondary", size="sm",
                                                          scale=0, min_width=130)
                        original = gr.State(None)
                        foto = gr.Image(type="pil", interactive=False, show_label=False, label="Foto",
                                        height=400, buttons=[], elem_classes="moka-foto",
                                        placeholder="Toma una foto con «Usar cámara» o súbela con «Subir foto»")
                        with gr.Row(elem_classes="moka-ajustes", equal_height=False):
                            with gr.Column(scale=3, min_width=200):
                                tamano = gr.Slider(20, 100, value=TAMANO_INICIAL, step=5,
                                                   label="Tamaño del recuadro (% del lado corto)")
                                pos_x = gr.Slider(0, 100, value=50, step=1, label="Horizontal (← izquierda · derecha →)")
                                pos_y = gr.Slider(0, 100, value=50, step=1, label="Vertical (↑ arriba · abajo ↓)")
                            recorte = gr.Image(type="pil", interactive=False, label="Recorte que ve el modelo",
                                               height=150, scale=1, min_width=150, buttons=[],
                                               elem_classes="moka-recorte")
                        with gr.Row(elem_classes="moka-card-pie", equal_height=True):
                            gr.HTML(PIE_FOTO)
                            boton = gr.Button("Analizar", variant="primary", size="md", min_width=140, scale=0)
                with gr.Column(scale=5, min_width=300):
                    resultado = gr.HTML(VACIA)
            gr.HTML(franja())
        with gr.Tab("Resultados del modelo"):
            pestana_resultados()
        with gr.Tab("Sobre el proyecto"):
            pestana_proyecto(REPO / "reports/reporte/main.pdf")
    gr.HTML(pie())

    salidas_foto = [original, foto, recorte, tamano, pos_x, pos_y, resultado]
    subir.upload(cargar_foto, subir, salidas_foto).then(None, js=IR_ANALIZADOR)
    subir.upload(lambda: gr.update(visible=False), None, panel_camara, api_visibility="private")
    usar_camara.click(abrir_camara, None, [panel_camara, camara], api_visibility="private")
    cerrar_camara.click(lambda: gr.update(visible=False), None, panel_camara, api_visibility="private")
    camara.change(foto_camara, camara, [*salidas_foto, panel_camara], api_visibility="private")
    foto.select(tocar, [original, tamano], [pos_x, pos_y, foto, recorte], api_visibility="private")
    for control in (tamano, pos_x, pos_y):  # mientras se arrastra; solo corre la última petición pendiente
        control.input(mostrar, [original, pos_x, pos_y, tamano], [foto, recorte], api_visibility="private",
                      trigger_mode="always_last", show_progress="hidden")
    boton.click(predecir, recorte, resultado, api_name="predecir").then(None, js=IR_RESULTADO)
    for ruta, b in botones_ejemplo:
        b.click(cargador(ruta), None, salidas_foto, api_visibility="private").then(None, js=IR_ANALIZADOR)

if __name__ == "__main__":
    # MOKA_HTTPS=1 abre la app por https con el certificado de scripts/certificado_local.py, para que el
    # celular deje usar la cámara (por http solo funciona «Subir foto»).
    import os
    ssl = {}
    if os.environ.get("MOKA_HTTPS") == "1":
        cert, llave = REPO / ".certs/moka.pem", REPO / ".certs/moka.key"
        if not cert.exists():
            sys.exit("Falta el certificado: corre `uv run python scripts/certificado_local.py`.")
        ssl = {"ssl_certfile": str(cert), "ssl_keyfile": str(llave), "ssl_verify": False}
    demo.launch(theme=TEMA, css_paths=[APP / "estilo.css"], head=FUENTES + ANIMACION + CAMARA_JS + TEMA_JS, footer_links=["api", "settings"],
                **ssl)
