"""Los 20 errores más informativos de la prueba, sin repetir ensayo -> figures/errores_prueba_20.png y CSV.

Los 20 errores de mayor confianza que deja el notebook son cuadros seguidos (cada 0.5 s) de solo seis
ensayos, casi todos de Teo, y todos con confianza de 0.50 a 0.51: repiten el mismo caso. Aquí se toma el
error más confiado de **cada ensayo** (perro, cámara, clase y número de ensayo) y se eligen 20 que cubran
los tres tipos de confusión, los cinco perros y las dos cámaras. Las columnas `tipo_falla` e `hipotesis`
de `data/processed/errores_agrupados.csv` se llenan a mano viendo la hoja de contacto.

**No vuelve a evaluar la prueba**: solo lee `data/processed/prueba_predicciones.csv`, que ya existe.

Uso:
    uv run python scripts/errores_agrupados.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from PIL import Image  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
DATOS = REPO / "data" / "processed"
N = 20
NOMBRE = {"anticipacion": "anticipación", "frustracion": "frustración", "neutral": "neutral"}


def elegir(p: pd.DataFrame) -> pd.DataFrame:
    mal = p[p.clase_real != p.clase_pred].copy()
    mal["camara"] = mal.archivo.str.extract(r"_(iphone|ipad)_")[0]
    mal["ensayo"] = mal.archivo.str.extract(r"_(\w+?_\d\d)_[\d.]+\.png")[0]
    mal["confusion"] = mal.clase_real.map(NOMBRE) + " → " + mal.clase_pred.map(NOMBRE)
    # El error más confiado de cada ensayo.
    uno = mal.sort_values("confianza", ascending=False).drop_duplicates("ensayo")
    # Reparto: un cupo por tipo de confusión proporcional a sus ensayos (mínimo 4), y dentro de cada tipo
    # se alternan perros para no repetir siempre al mismo.
    tipos = uno.confusion.value_counts()
    cupo = (tipos / tipos.sum() * N).round().clip(lower=4).astype(int)
    while cupo.sum() > N:
        cupo[cupo.idxmax()] -= 1
    while cupo.sum() < N:
        cupo[cupo.idxmax()] += 1
    elegidos = []
    for tipo, k in cupo.items():
        g = uno[uno.confusion == tipo].copy()
        g["turno"] = g.groupby("perro").cumcount()  # 0 = el más confiado de cada perro
        elegidos.append(g.sort_values(["turno", "confianza"], ascending=[True, False]).head(k))
    hechos = pd.concat(elegidos)
    if len(hechos) < N:  # un tipo con menos ensayos que su cupo (frustración → anticipación sale de uno solo)
        resto = uno[~uno.ensayo.isin(hechos.ensayo)].copy()
        resto["turno"] = resto.groupby("perro").cumcount()
        hechos = pd.concat([hechos, resto.sort_values(["turno", "confianza"], ascending=[True, False])
                            .head(N - len(hechos))])
    return hechos.sort_values(["confusion", "confianza"], ascending=[True, False]).reset_index(drop=True)


def hoja(e: pd.DataFrame, salida: Path) -> None:
    agrupado = e["tipo_falla"].fillna("").astype(str).str.len().gt(0).all()
    if agrupado:  # ya clasificados a mano: se ordenan por grupo y el título lleva la letra
        e = e.sort_values(["tipo_falla", "confianza"], ascending=[True, False]).reset_index(drop=True)
    filas, cols = 4, 5
    fig, ejes = plt.subplots(filas, cols, figsize=(cols * 2.4, filas * 2.9))
    for i, eje in enumerate(ejes.flat):
        eje.axis("off")
        if i >= len(e):
            continue
        r = e.iloc[i]
        eje.imshow(Image.open(REPO / r.archivo).convert("RGB"))
        grupo = f"{r.tipo_falla[0]} · " if agrupado else f"{i + 1}. "
        eje.set_title(f"{grupo}{r.perro} · {r.camara}\n{r.confusion}\nconf. {r.confianza:.2f} · P(frus.) {r.p_frustracion:.2f}",
                      fontsize=7.5)
    titulo = "Prueba S04: 20 errores, uno por ensayo"
    if agrupado:
        titulo += ("\nA pelo negro · B movida o girada · C recorte descentrado · D cara igual que en neutral · "
                   "E señal sutil · F frustración como anticipación")
    fig.suptitle(titulo, fontsize=10)
    fig.tight_layout()
    fig.savefig(salida, dpi=150)
    plt.close(fig)


def main() -> None:
    p = pd.read_csv(DATOS / "prueba_predicciones.csv")  # ya existe: no se vuelve a evaluar
    e = elegir(p)
    destino = DATOS / "errores_agrupados.csv"
    previo = pd.read_csv(destino) if destino.exists() else None
    e["tipo_falla"], e["hipotesis"] = "", ""
    if previo is not None:  # conserva lo ya llenado a mano
        e = e.drop(columns=["tipo_falla", "hipotesis"]).merge(previo[["archivo", "tipo_falla", "hipotesis"]],
                                                              on="archivo", how="left")
    cols = ["archivo", "perro", "camara", "ensayo", "clase_real", "clase_pred", "confusion", "confianza",
            "p_anticipacion", "p_frustracion", "p_neutral", "tipo_falla", "hipotesis"]
    e[cols].to_csv(destino, index=False)
    hoja(e, REPO / "figures" / "errores_prueba_20.png")
    if e["tipo_falla"].fillna("").astype(str).str.len().gt(0).all():  # resumen por grupo, al repo (sin rutas)
        (e.groupby("tipo_falla")
          .agg(casos=("perro", "size"), perros=("perro", lambda s: ", ".join(sorted(set(s)))),
               confusiones=("confusion", lambda s: "; ".join(sorted(set(s)))),
               confianza_media=("confianza", lambda s: round(float(s.mean()), 3)), hipotesis=("hipotesis", "first"))
          .reset_index().to_csv(REPO / "figures" / "errores_grupos.csv", index=False))
    print(e.groupby(["confusion"]).size().to_string())
    print(e.groupby("perro").size().to_string())
    print(f"-> {destino.relative_to(REPO)} y figures/errores_prueba_20.png")


if __name__ == "__main__":
    main()
