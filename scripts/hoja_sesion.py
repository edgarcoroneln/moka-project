"""Genera el registro del día (CSV) y una tarjeta con el procedimiento, con el orden ya sorteado.

Para cada perro sortea, con una semilla que depende de 42 y del identificador de la
sesión, si el bloque neutral va antes o después y el orden de los 5 ensayos de
anticipación y los 3 de frustración (empezando con anticipación y sin dos
frustraciones seguidas). La misma sesión siempre da el mismo orden.

Escribe:
    data/hojas/<fecha>.csv   una fila por ensayo; solo se llenan t0, t_mano y, si hace falta, valido y notas
    data/hojas/<fecha>.md    tarjeta para tener a la mano: procedimiento y orden de cada perro

Si el CSV del día ya existe, reemplaza solo las filas de las sesiones que se piden.
Después de llenarlo: uv run python scripts/registro_a_eventos.py data/hojas/<fecha>.csv

Uso:
    uv run python scripts/hoja_sesion.py --sesion P01 --perro Moka Miguel Teo Patricio
    uv run python scripts/hoja_sesion.py --sesion S01 --perro Ines --fecha 2026-11-23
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


def filas_de_sesion(fecha: str, sesion: str, perro: str, piloto: bool) -> list[dict]:
    neutral_primero, ensayos = sortear(sesion)
    base = {"fecha": fecha, "sesion": sesion, "perro": perro, "video": f"{sesion}.mov",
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
    for f in df[df["orden"] > 0].itertuples():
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
        f"2. Con cada video abierto en QuickTime, llena `t0` y `t_mano` en `data/hojas/{fecha}.csv` (segundos con decimales).",
        f"3. `uv run python scripts/registro_a_eventos.py data/hojas/{fecha}.csv`",
        "",
    ]
    return "\n".join(lineas)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--perro", nargs="+", required=True, help="uno o varios, tal como aparecen en data/perros.csv")
    ap.add_argument("--sesion", required=True, help="prefijo: P01 para la piloto, S01, S02... para las grabadas")
    ap.add_argument("--fecha", default=date.today().isoformat())
    ap.add_argument("--salida", type=Path, default=REPO / "data" / "hojas")
    args = ap.parse_args()

    perros = set(pd.read_csv(REPO / "data" / "perros.csv")["perro"])
    faltan = [p for p in args.perro if p not in perros]
    if faltan:
        sys.exit(f"No están en data/perros.csv: {faltan}. Opciones: {sorted(perros)}")
    prefijo = args.sesion.split("_")[0].upper()
    piloto = prefijo.startswith("P")

    nuevas = pd.DataFrame(
        [f for p in args.perro for f in filas_de_sesion(args.fecha, f"{prefijo}_{slug(p)}", p, piloto)],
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
