"""Partición temporal por sesión y sello de la prueba.

Ordena las fechas de las sesiones: la última fecha va a prueba, la penúltima a
validación y el resto a entrenamiento (ajustable). Ninguna sesión queda partida
entre conjuntos. Escribe particion.csv y un sello SHA-256 de la lista de prueba
para demostrar en el PDF que el conjunto no cambió después de congelarlo.

Uso:
    uv run python scripts/hacer_particion.py
    uv run python scripts/hacer_particion.py --dias-prueba 1 --dias-validacion 1
    uv run python scripts/hacer_particion.py --datos data/sintetico
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
SEED = 42


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--datos", type=Path, default=REPO / "data" / "processed")
    ap.add_argument("--dias-prueba", type=int, default=1)
    ap.add_argument("--dias-validacion", type=int, default=1)
    args = ap.parse_args()
    datos = args.datos if args.datos.is_absolute() else REPO / args.datos

    sello = datos / "prueba_sello.json"
    if sello.exists():
        sys.exit(f"Ya existe {sello.relative_to(REPO)}: la partición está congelada. Bórralo solo si aún no entrenas.")

    rec = pd.read_csv(datos / "recortes.csv")
    rec = rec[rec["descartado"] == 0].copy()
    fechas = sorted(rec["fecha"].unique())
    if len(fechas) < args.dias_prueba + args.dias_validacion + 1:
        sys.exit(f"Solo hay {len(fechas)} fechas; hacen falta al menos {args.dias_prueba + args.dias_validacion + 1}.")

    prueba = set(fechas[-args.dias_prueba:])
    validacion = set(fechas[-(args.dias_prueba + args.dias_validacion):-args.dias_prueba])
    rec["conjunto"] = rec["fecha"].map(lambda f: "prueba" if f in prueba else "validacion" if f in validacion else "entrenamiento")
    rec = rec.sample(frac=1, random_state=SEED).sort_values(["conjunto", "fecha", "sesion"]).reset_index(drop=True)
    rec.to_csv(datos / "particion.csv", index=False)

    lista = "\n".join(sorted(rec.loc[rec["conjunto"] == "prueba", "archivo"]))
    sello.write_text(json.dumps({
        "creado": datetime.now().isoformat(timespec="seconds"),
        "fechas_prueba": sorted(prueba),
        "n_prueba": int((rec["conjunto"] == "prueba").sum()),
        "sha256": hashlib.sha256(lista.encode()).hexdigest(),
    }, indent=2, ensure_ascii=False))

    print(f"Total: {len(rec)} recortes de {rec['sesion'].nunique()} sesiones y {rec['perro'].nunique()} perros")
    if len(rec) < 500:
        print("AVISO: menos de 500 ejemplos; la rúbrica pide al menos 500.")
    print(pd.crosstab([rec["conjunto"]], rec["clase"], margins=True))
    print(pd.crosstab(rec["perro"], rec["conjunto"]))


if __name__ == "__main__":
    main()
