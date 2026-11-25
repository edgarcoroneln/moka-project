"""Convierte el registro del día (data/hojas/<fecha>.csv) en filas de eventos.

Calcula la ventana de cada ensayo a partir de t0 y t_mano (ver docs/protocolo.md):

    neutral       inicio = t0        fin = t_mano (o t0 + 60)
    anticipacion  inicio = t0        fin = t_mano (o t0 + 5)
    frustracion   inicio = t0 + 5    fin = t_mano (o t0 + 15)

La ventana nunca pasa de la duración del protocolo: si el plato bajó tarde (una
anticipación de 7 s o una frustración de 18 s), `fin` se corta en t0 + 5, t0 + 15 o
t0 + 60. Así todas las anticipaciones miden lo mismo y la frustración sigue siendo de
10 s, como se declara en el reporte.

Los tiempos aceptan segundos (83.4) o minutos:segundos (1:23.4). `valido` vacío
cuenta como 1. Las sesiones P van a data/eventos_piloto.csv y las demás a
data/eventos.csv. Si una sesión ya estaba, sus filas se reemplazan, así que se
puede correr las veces que haga falta.

Uso:
    uv run python scripts/registro_a_eventos.py data/hojas/2026-11-22.csv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
COLUMNAS = ["sesion", "fecha", "perro", "video", "bloque", "ensayo", "inicio_s", "fin_s", "valido", "notas"]
DURACION = {"neutral": 60.0, "anticipacion": 5.0, "frustracion": 15.0}
TOLERANCIA_S = 2.0


def segundos(valor: str) -> float | None:
    valor = str(valor).strip().replace(",", ".")
    if not valor:
        return None
    partes = valor.split(":")
    total = 0.0
    for p in partes:
        total = total * 60 + float(p)
    return total


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("registro", type=Path)
    ap.add_argument("--videos", type=Path, default=REPO / "data" / "raw" / "videos")
    ap.add_argument("--carpeta", type=Path, default=REPO / "data", help="dónde viven eventos.csv y eventos_piloto.csv")
    args = ap.parse_args()

    reg = pd.read_csv(args.registro, dtype=str, keep_default_na=False)
    avisos, salida = [], {"piloto": [], "datos": []}
    sin_t0: dict[str, list[str]] = {}
    total: dict[str, int] = {}

    for f in reg.itertuples(index=False):
        if f.bloque in ("preentrenamiento", "calentamiento"):
            estado = {"1": "pasó", "0": "NO pasó"}.get(f.valido.strip(), "sin anotar")
            print(f"{f.sesion}: {f.bloque} {estado}. {f.notas}".rstrip(". ") + ".")
            continue
        try:
            t0, t_mano = segundos(f.t0), segundos(f.t_mano)
        except ValueError:
            avisos.append(f"{f.sesion} {f.bloque} {f.ensayo}: no entiendo t0='{f.t0}' o t_mano='{f.t_mano}'")
            continue
        total[f.sesion] = total.get(f.sesion, 0) + 1
        if t0 is None:
            sin_t0.setdefault(f.sesion, []).append(f"{f.bloque} {f.ensayo}")
            continue
        esperado = DURACION[f.bloque]
        if t_mano is None:
            t_mano = t0 + esperado
        elif abs((t_mano - t0) - esperado) > TOLERANCIA_S:
            avisos.append(f"{f.sesion} {f.bloque} {f.ensayo}: duró {t_mano - t0:.1f} s y se esperaban {esperado:.0f} s; revísalo")
        # t0 puede ser negativo si el premio se puso antes de empezar a grabar: la ventana se corta en 0 s
        inicio = max(0.0, t0 + 5.0 if f.bloque == "frustracion" else t0)
        t_mano = min(t_mano, t0 + esperado)
        if t_mano <= inicio:
            avisos.append(f"{f.sesion} {f.bloque} {f.ensayo}: la ventana queda vacía (t_mano antes del inicio), se omite")
            continue
        destino = "piloto" if f.sesion.upper().startswith("P") else "datos"
        salida[destino].append({
            "sesion": f.sesion, "fecha": f.fecha, "perro": f.perro, "video": f.video, "bloque": f.bloque,
            "ensayo": int(f.ensayo), "inicio_s": round(inicio, 2), "fin_s": round(t_mano, 2),
            "valido": 0 if f.valido.strip() == "0" else 1, "notas": f.notas,
        })

    for destino, filas in salida.items():
        if not filas:
            continue
        ruta = args.carpeta / ("eventos_piloto.csv" if destino == "piloto" else "eventos.csv")
        nuevas = pd.DataFrame(filas, columns=COLUMNAS)
        if ruta.exists():
            previas = pd.read_csv(ruta, dtype=str, keep_default_na=False)
            previas = previas[~previas["sesion"].isin(nuevas["sesion"])]
            nuevas = pd.concat([previas, nuevas.astype(str)], ignore_index=True)
        nuevas.to_csv(ruta, index=False, columns=COLUMNAS)
        validas = sum(f["valido"] for f in filas)
        print(f"{ruta.relative_to(REPO) if ruta.is_relative_to(REPO) else ruta}: {len(filas)} ensayos ({validas} válidos) de {len({f['sesion'] for f in filas})} sesiones")
        faltan = sorted({f["video"] for f in filas if not (args.videos / f["video"]).exists()})
        if faltan:
            avisos.append(f"Faltan en {args.videos.relative_to(REPO) if args.videos.is_relative_to(REPO) else args.videos}: {faltan}")

    for sesion, faltan in sin_t0.items():
        if len(faltan) == total[sesion]:
            print(f"{sesion}: sin tiempos todavía")
        else:
            avisos.append(f"{sesion}: faltan t0 en {', '.join(faltan)}; esos ensayos se omiten")
    for a in avisos:
        print(f"AVISO: {a}")
    if not any(salida.values()):
        sys.exit("No hay ensayos con t0 todavía.")


if __name__ == "__main__":
    main()
