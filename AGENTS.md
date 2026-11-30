# AGENTS.md

Práctica 1 de la materia ITI5513 Inteligencia Artificial (Universidad Anáhuac), individual, entrega **lunes 30 de noviembre de 2026, 23:59 (CDMX)**. Una red convolucional propia clasifica la cara de mis perros (Moka, Inés, Patricio, Teo y Miguel; los cinco son Shih Tzu, de cara chata) en **anticipación positiva**, **frustración** o **neutral**. La etiqueta sale del contexto provocado en cada sesión, siguiendo el protocolo de Haifa y Lincoln (Scientific Reports, 2022), adaptado del experimento de Bremhorst y colaboradores (2019).

No es una librería: `package = false` en `pyproject.toml`. La metodología sigue la del repo del curso (friendly-fiesta): uv, scripts que generan los notebooks, semilla 42 y datos crudos fuera de git.

**Al empezar, lee `reports/bitacora.md`** (estado actual, pendientes y decisiones por fecha) en lugar de revisar todo el repo. Al terminar una sesión de trabajo, agrega ahí una entrada fechada y actualiza la tabla de estado.

El contexto de investigación (estudios de Lincoln, Berna, Haifa y Praga, disponibilidad de sus datos y ajustes al protocolo) está en `docs/contexto_investigacion.md`.

## Entorno

- Gestión con [uv](https://docs.astral.sh/uv/). Python `>=3.12`.
- `uv sync` instala el entorno en `.venv`.
- PyTorch usa la aceleración de Apple (MPS) cuando existe; si no, CPU.

## Comandos

```bash
uv sync
uv run python scripts/extraer_cuadros.py        # videos + data/eventos.csv -> data/interim/cuadros/
uv run python scripts/recortar.py               # recorte manual de la cara -> data/processed/recortes/
uv run python scripts/recortar_seguimiento.py   # alternativa: cajas a mano en data/recorte_claves.json + seguimiento clásico
uv run python scripts/hacer_particion.py        # partición temporal por sesión -> data/processed/particion.csv
uv run python scripts/segundo_etiquetador.py    # 150 recortes a ciegas -> kappa de Cohen
uv run python scripts/hoja_sesion.py --sesion S02 --perro Moka Ines Miguel Teo Patricio --fecha 2026-11-24   # registro del día (CSV, una fila por cámara) con orden sorteado
uv run python scripts/sincronizar.py data/hojas/<fecha>.csv                           # copia los tiempos de una cámara a la otra (desfase por audio)
uv run python scripts/registro_a_eventos.py data/hojas/<fecha>.csv                    # registro lleno -> eventos.csv o eventos_piloto.csv
uv run python scripts/build_notebook.py         # regenera notebooks/01_moka_emociones.ipynb
uv run python scripts/resumen_app.py            # números para la pestaña de resultados -> figures/resumen_app.json
uv run python scripts/datos_graficas.py         # gráficas interactivas y PCA en 3D -> figures/graficas_app.json (no toca la prueba)
uv run python scripts/errores_agrupados.py      # 20 errores de prueba, uno por ensayo, agrupados -> figures/errores_prueba_20.png (solo lee predicciones)
uv run python scripts/calibracion_alternativas.py  # calibradores alternativos, solo validación -> figures/calibracion_alternativas.csv (no toca la prueba ni el modelo)
uv run python scripts/figuras_animadas.py      # GIF del barrido de umbral y la PCA en 3D (ya no van en el Word; quedan para la app o la presentación) -> figures/*.gif (no toca la prueba)
uv run --with playwright python scripts/capturas_app.py  # capturas de «Resultados del modelo» para el Word -> figures/app_*.png (requiere la app en :7860; solo mira la página)
NODE_PATH=<carpeta>/node_modules node reports/reporte/reporte_word.js .   # reporte en Word (requiere npm install docx@9.5.1 fuera del repo)
uv run python reports/reporte/poner_portada.py <template.docx> reports/reporte/Moka_reporte.docx   # portada de la Anáhuac
scripts/publicar_entrega.sh <video.mov> <reporte.pdf>   # release entrega-practica-1 en GitHub con video, PDF y modelo
uv run python scripts/certificado_local.py      # certificado para la cámara del celular (https) -> .certs/; en la Mac basta http://localhost:7860
MOKA_HTTPS=1 GRADIO_SERVER_PORT=7861 GRADIO_SERVER_NAME=0.0.0.0 uv run python app/app.py   # opcional: copia por https (el celular ya usa su cámara nativa por http)
uv run jupyter lab
uv run python app/app.py                        # aplicación Gradio
```

Prueba de punta a punta con datos sintéticos (no toca los datos reales):

```bash
uv run python scripts/muestra_sintetica.py
uv run python scripts/hacer_particion.py --datos data/sintetico
MOKA_DATOS=data/sintetico MOKA_EPOCAS=2 MOKA_LODO=0 MOKA_PRUEBA=1 uv run jupyter nbconvert --to notebook --execute notebooks/01_moka_emociones.ipynb --output /tmp/moka_prueba.ipynb
```

## Gotchas

- **`notebooks/01_moka_emociones.ipynb` está GENERADO** por `scripts/build_notebook.py`. Cambia el script, no el notebook.
- **La app y el notebook predicen con la misma función** (`comun/prediccion.py`), con las mismas reglas de rechazo. No dupliques esa lógica.
- **La prueba se toca una sola vez.** La celda de prueba solo corre con `MOKA_PRUEBA=1`; sin esa variable, "ejecutar todo" se detiene antes. Al correr escribe `prueba_usada.json` en la carpeta de datos y se niega a correr de nuevo. Nunca pongas `MOKA_PRUEBA=1` con datos reales salvo en la corrida final:
  ```bash
  MOKA_PRUEBA=1 uv run jupyter nbconvert --to notebook --execute --inplace notebooks/01_moka_emociones.ipynb
  ``` Cualquier ajuste posterior invalida ese resultado y se reporta el anterior con la corrección declarada (regla dura de la rúbrica).
- **Partición temporal por sesión**, nunca por cuadro: cuadros del mismo video son casi idénticos. El análisis de "un perro fuera" se hace solo con entrenamiento y validación.
- **Sin modelos preentrenados en el modelo entregado.** El recorte de la cara es manual (`scripts/recortar.py`, o cajas puestas a mano y seguimiento por correlación de plantillas con `scripts/recortar_seguimiento.py`), sin detector preentrenado. Una red preentrenada solo puede aparecer como comparación.
- **`data/raw/` y `data/interim/` están gitignored**: los videos pueden mostrar la casa, personas o voces. Al repo solo van scripts, plantillas y, si acaso, una muestra de recortes de caras de perro.
- **Bienestar animal**: frustración leve (unos 10 s) y cada ensayo termina con el premio. Ver `docs/protocolo.md`.
- **Cómputo**: el entrenamiento debe tardar menos de 20 minutos (regla dura). El notebook mide el tiempo.
- **Semilla fija 42** en la partición y en el entrenamiento.
- **Reporte**: `reports/reporte/main.tex` usa `reports/anahuac.sty`, copiado del repo del curso (licencia GPL-3.0, J. G. Fuentes). Compila con tectonic (`brew install tectonic`).
- **Redacción** (como en el curso): sin guiones largos, preguntas con ¿ de apertura.
