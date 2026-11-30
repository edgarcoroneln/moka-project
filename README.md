# Moka

Práctica 1 de ITI5513 Inteligencia Artificial (Universidad Anáhuac). Una red convolucional **propia** reconoce en la cara de mis perros (Moka, Inés, Patricio, Teo y Miguel) tres estados: **anticipación positiva**, **frustración** o **neutral**. Responde con la clase, la probabilidad calibrada y la decisión con su umbral.

Se basa en el protocolo de las Universidades de Lincoln y Haifa (Bremhorst y colaboradores, 2019; Boneh-Shitrit y colaboradores, 2022, *Scientific Reports*), que trabajó con Labradores (hocico normal). Mis cinco perros son Shih Tzu, una raza de cara chata que mueve menos la cara, y la pregunta es si aun así se distinguen la anticipación y la frustración.

## Entrega

Todo está en el release [`entrega-practica-1`](https://github.com/edgarcoroneln/moka-project/releases/tag/entrega-practica-1):

| Qué | Enlace |
|---|---|
| Video (3 a 5 minutos) | [moka_video.mov](https://github.com/edgarcoroneln/moka-project/releases/download/entrega-practica-1/moka_video.mov) |
| Reporte (PDF, 8 páginas) | [Moka_reporte.pdf](https://github.com/edgarcoroneln/moka-project/releases/download/entrega-practica-1/Moka_reporte.pdf) |
| Modelo entregado | [moka_cnn.pt](https://github.com/edgarcoroneln/moka-project/releases/download/entrega-practica-1/moka_cnn.pt) y [config.json](https://github.com/edgarcoroneln/moka-project/releases/download/entrega-practica-1/config.json) |

Para correr la app en otra computadora sin entrenar, baja el modelo a `models/`:

```bash
uv sync
gh release download entrega-practica-1 --pattern "moka_cnn.pt" --pattern "config.json" --dir models
uv run python app/app.py
```

## Estructura

```
app/app.py                    aplicación Gradio (foto -> clase, probabilidad, umbral)
comun/modelo.py               arquitectura MokaCNN y transformaciones
data/eventos.csv              registro de ensayos por sesión (se llena al grabar)
data/perros.csv               los cinco perros
data/raw/videos/              videos originales (gitignored)
data/processed/               recortes, partición y sellos de la prueba (gitignored)
data/ood/                     las 10 entradas fuera de dominio
docs/protocolo.md             protocolo de grabación, etiquetado y bienestar animal
notebooks/01_moka_emociones.ipynb   generado por scripts/build_notebook.py
reports/reporte/              reporte en Word (reporte_word.js + portada) y su fuente main.tex
scripts/                      extracción, recorte, partición, muestra sintética y generador del notebook
```

## Flujo

```bash
uv sync
# 1. Graba con docs/protocolo.md, copia los videos a data/raw/videos/ y llena data/eventos.csv
uv run python scripts/extraer_cuadros.py
# 2. Recorta la cara de cada cuadro (ENTER guarda, C descarta)
uv run python scripts/recortar.py
# 3. Congela la partición temporal y sella la prueba
uv run python scripts/hacer_particion.py
# 4. Segundo etiquetador (otra persona, a ciegas)
uv run python scripts/segundo_etiquetador.py
# 5. Entrena y evalúa en validación (la prueba no se toca)
uv run python scripts/build_notebook.py
uv run jupyter lab notebooks/01_moka_emociones.ipynb
# 6. Corrida única sobre prueba, una sola vez al final
MOKA_PRUEBA=1 uv run jupyter nbconvert --to notebook --execute --inplace notebooks/01_moka_emociones.ipynb
# 7. Aplicación
uv run python app/app.py
```

## Probar sin datos reales

```bash
uv run python scripts/muestra_sintetica.py
uv run python scripts/hacer_particion.py --datos data/sintetico
MOKA_DATOS=data/sintetico MOKA_EPOCAS=2 MOKA_LODO=0 MOKA_PRUEBA=1 uv run jupyter nbconvert --to notebook --execute notebooks/01_moka_emociones.ipynb --output /tmp/moka_prueba.ipynb
```

## Reglas que respeta

- Nada preentrenado en el modelo entregado; el recorte de la cara es manual.
- Partición temporal por sesión; la prueba se sella y se evalúa una sola vez.
- Sin personas ni audio en los datos; solo recortes de caras de perro.
- Menos de 20 minutos de entrenamiento.
