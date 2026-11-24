"""Genera el registro del día (CSV) y una tarjeta con el procedimiento, con el orden ya sorteado.

Para cada perro sortea, con una semilla que depende de 42 y del identificador de la
sesión, si el bloque neutral va antes o después y el orden de los 5 ensayos de
anticipación y los 3 de frustración (empezando con anticipación y sin dos
frustraciones seguidas). La misma sesión siempre da el mismo orden.

Con dos cámaras (por defecto iPhone e iPad) hay una fila por ensayo y por cámara, con el
nombre del video como lo deja AirDrop renombrado: `Moka_Iphone_24 Nov.MOV`. Basta llenar
los tiempos de una cámara; scripts/sincronizar.py llena la otra con el desfase del audio.

Escribe:
    data/hojas/<fecha>.csv   una fila por ensayo y cámara; solo se llenan t0, t_mano y, si hace falta, valido y notas
    data/hojas/<fecha>.md    tarjeta para tener a la mano: procedimiento y orden de cada perro

Si el CSV del día ya existe, reemplaza solo las filas de las sesiones que se piden.
Después de llenarlo: uv run python scripts/registro_a_eventos.py data/hojas/<fecha>.csv

Uso:
    uv run python scripts/hoja_sesion.py --sesion S02 --perro Moka Ines Miguel Teo Patricio --fecha 2026-11-24
    uv run python scripts/hoja_sesion.py --sesion P01 --perro Moka --camaras Iphone   # una sola cámara
"""

from __future__ import annotations

import argparse
import random
import sys
import unicodedata
from datetime import date
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
SEED = 42
N_ANTICIPACION = 5
N_FRUSTRACION = 3
ESPERA = {"anticipacion": 5, "frustracion": 15}
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
COLUMNAS = ["fecha", "sesion", "perro", "video", "orden", "bloque", "ensayo", "bajar_plato_s",
            "t0", "t_mano", "valido", "notas"]


def sortear(sesion: str) -> tuple[bool, list[str]]:
    rng = random.Random(f"{SEED}-{sesion}")
    neutral_primero = rng.random() < 0.5
    ensayos = ["anticipacion"] * N_ANTICIPACION + ["frustracion"] * N_FRUSTRACION
    # Se empieza con anticipación y nunca hay dos frustraciones seguidas, para no apagar la expectativa.
    while True:
        rng.shuffle(ensayos)
        seguidas = any(a == b == "frustracion" for a, b in zip(ensayos, ensayos[1:]))
        if ensayos[0] == "anticipacion" and not seguidas:
            return neutral_primero, ensayos


def slug(nombre: str) -> str:
    sin_acentos = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return sin_acentos.lower().replace(" ", "")


def nombre_video(perro: str, camara: str, fecha: str) -> str:
    """Como se nombraron los videos de S01: Moka_Iphone_23 Nov.MOV."""
    d = date.fromisoformat(fecha)
    return f"{slug(perro).capitalize()}_{camara}_{d.day} {MESES[d.month - 1]}.MOV"


def filas_de_sesion(fecha: str, sesion: str, perro: str, piloto: bool, camaras: list[str]) -> list[dict]:
    filas = []
    for i, camara in enumerate(camaras):
        video = nombre_video(perro, camara, fecha) if camaras != ["-"] else f"{sesion}.mov"
        filas += [f for f in filas_de_una_camara(fecha, sesion, perro, piloto, video) if i == 0 or f["orden"] > 0]
    return sorted(filas, key=lambda f: f["orden"])


def filas_de_una_camara(fecha: str, sesion: str, perro: str, piloto: bool, video: str) -> list[dict]:
    neutral_primero, ensayos = sortear(sesion)
    base = {"fecha": fecha, "sesion": sesion, "perro": perro, "video": video,
            "t0": "", "t_mano": "", "valido": "", "notas": ""}
    previo = {**base, "bloque": "preentrenamiento" if piloto else "calentamiento", "ensayo": "", "bajar_plato_s": "",
              "notas": "valido=1 si pasó; anota cuántas repeticiones" if piloto else ""}
    neutral = {**base, "bloque": "neutral", "ensayo": 1, "bajar_plato_s": ""}
    premio, cuenta = [], {"anticipacion": 0, "frustracion": 0}
    for clase in ensayos:
        cuenta[clase] += 1
        premio.append({**base, "bloque": clase, "ensayo": cuenta[clase], "bajar_plato_s": ESPERA[clase]})
    orden = [previo] + ([neutral] + premio if neutral_primero else premio + [neutral])
    return [{**f, "orden": i} for i, f in enumerate(orden)]


def resumen_orden(df: pd.DataFrame) -> str:
    pasos = []
    for f in df[df["orden"] > 0].drop_duplicates("orden").itertuples():
        if f.bloque == "neutral":
            pasos.append("**N** 60 s")
        else:
            pasos.append(f"{'A' if f.bloque == 'anticipacion' else '**F**'} {f.bajar_plato_s}")
    return " · ".join(pasos)


def tarjeta(dia: pd.DataFrame, fecha: str) -> str:
    lineas = [
        f"# Sesiones del {fecha}",
        "",
        "## Antes de cada perro (1 minuto)",
        "",
        "Otros perros fuera · arnés y correa corta atada atrás · plato junto al tripié, fuera de su alcance y en una esquina del cuadro ·",
        "**iPhone horizontal, fijo (nunca en la mano) y a la altura de su cabeza** · **Video HDR apagado** · dedo sobre su cara para fijar exposición ·",
        "premios en trozos de media lenteja · **graba y da una palmada**.",
        "**Dos cámaras:** arranca las dos antes de la palmada, para que las dos la oigan, y no las detengas hasta terminar el perro.",
        "Al menos una debe ver el plato levantado (para `t0`) y la otra, la cara de frente.",
        "",
        "**Quien da el premio** se sienta detrás de un cartón junto al celular: el perro solo ve el plato y la mano.",
        "**Ayudante** atrás, fuera de la vista del perro: graba, palmada, cronómetro sin sonido, toque en el hombro a los 5 o 15 s, sigue el orden y anota.",
        "Lente y plato a la altura de los ojos del perro (25 a 30 cm), para que al mirar el plato mire a la cámara.",
        "",
        "## Una repetición",
        "",
        "Premio al plato y la mano sale (**t0**) → el ayudante cuenta → toque en el hombro → baja el plato frente al perro → come → plato de vuelta.",
        "Silencio total, sin mirarlo a los ojos. Toda repetición termina con premio. Nunca se regaña.",
        "**Alto** si jadea fuerte con la lengua muy afuera, ronca, se aleja o gime sin parar.",
        "",
        "## Preentrenamiento rápido (solo sesiones P, unos 4 minutos)",
        "",
        "| Escalón | Repeticiones | Pausa |",
        "|---|---|---|",
        "| 1 s | 2 | 10 s |",
        "| 3 s | 2 | 10 s |",
        "| 5 s | 4 | 10 s |",
        "",
        "Pasa con 3 de las 4 esperas de 5 s (mira el plato y no jala). Si falla, repite el escalón anterior.",
        "Tope: 12 repeticiones u 8 minutos. Si no pasa: una espera fácil de 1 s, se acaba la sesión y hoy no hay frustración.",
        "En sesiones S basta un calentamiento de 3 esperas de 5 s.",
        "",
        "## Orden de cada perro",
        "",
        "A = anticipación, baja el plato a los 5 s. **F** = frustración, el plato se queda arriba y baja a los 15 s. **N** = 60 s sin plato a la vista.",
        "Unos 15 s de pausa entre ensayos. Descanso de 2 minutos entre el preentrenamiento y los ensayos.",
        "",
        "| Perro | Sesión | Orden |",
        "|---|---|---|",
    ]
    for sesion, df in dia.groupby("sesion", sort=False):
        lineas.append(f"| {df['perro'].iloc[0]} | `{sesion}` | {resumen_orden(df)} |")
    lineas += [
        "",
        "## Al terminar",
        "",
        "1. Pasa los videos a la Mac (AirDrop), renómbralos como la columna `video` y cópialos a `data/raw/videos/`.",
        f"2. Con el video abierto en QuickTime, llena `t0` y `t_mano` en `data/hojas/{fecha}.csv` (segundos con decimales)",
        "   en las filas de **una** cámara: la que deje ver el plato levantado. En el neutral, `t0` es el inicio del minuto.",
        f"3. `uv run python scripts/sincronizar.py data/hojas/{fecha}.csv` llena la otra cámara con el desfase del audio.",
        f"4. `uv run python scripts/registro_a_eventos.py data/hojas/{fecha}.csv`",
        "",
    ]
    return "\n".join(lineas)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--perro", nargs="+", required=True, help="uno o varios, tal como aparecen en data/perros.csv")
    ap.add_argument("--sesion", required=True, help="prefijo: P01 para la piloto, S01, S02... para las grabadas")
    ap.add_argument("--fecha", default=date.today().isoformat())
    ap.add_argument("--camaras", nargs="+", default=["Iphone", "Ipad"],
                    help="cámaras de la sesión, como van en el nombre del video; '-' para un solo video <sesion>.mov")
    ap.add_argument("--salida", type=Path, default=REPO / "data" / "hojas")
    args = ap.parse_args()

    perros = set(pd.read_csv(REPO / "data" / "perros.csv")["perro"])
    faltan = [p for p in args.perro if p not in perros]
    if faltan:
        sys.exit(f"No están en data/perros.csv: {faltan}. Opciones: {sorted(perros)}")
    prefijo = args.sesion.split("_")[0].upper()
    piloto = prefijo.startswith("P")

    nuevas = pd.DataFrame(
        [f for p in args.perro for f in filas_de_sesion(args.fecha, f"{prefijo}_{slug(p)}", p, piloto, args.camaras)],
        columns=COLUMNAS,
    )
    args.salida.mkdir(parents=True, exist_ok=True)
    ruta_csv = args.salida / f"{args.fecha}.csv"
    if ruta_csv.exists():
        previo = pd.read_csv(ruta_csv, dtype=str, keep_default_na=False)
        con_datos = previo[previo["sesion"].isin(nuevas["sesion"]) & ((previo["t0"] != "") | (previo["valido"] != ""))]
        if not con_datos.empty:
            sys.exit(f"{ruta_csv.name} ya tiene datos llenados para {sorted(con_datos['sesion'].unique())}; no lo sobrescribo.")
        nuevas = pd.concat([previo[~previo["sesion"].isin(nuevas["sesion"])], nuevas.astype(str)], ignore_index=True)
    nuevas.to_csv(ruta_csv, index=False)

    dia = pd.read_csv(ruta_csv, dtype=str, keep_default_na=False)
    dia["orden"] = dia["orden"].astype(int)
    (args.salida / f"{args.fecha}.md").write_text(tarjeta(dia, args.fecha), encoding="utf-8")

    def corta(ruta: Path) -> Path:
        return ruta.relative_to(REPO) if ruta.is_relative_to(REPO) else ruta

    print(f"{corta(ruta_csv)} y {corta(args.salida / (args.fecha + '.md'))}")
    for sesion, df in dia.groupby("sesion", sort=False):
        print(f"  {sesion}: {resumen_orden(df).replace('**', '')}")


if __name__ == "__main__":
    main()
