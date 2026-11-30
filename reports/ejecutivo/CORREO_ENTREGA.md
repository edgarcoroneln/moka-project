# Correo de entrega — Práctica 1 Moka (ITI5513 IA)

Asunto sugerido: Entrega Práctica 1 ITI5513 — Moka: emociones en la cara de mis perros — Edgar Coronel

---

Para: [Correo del profesor]
Copia: [si aplica]
Asunto: Entrega Práctica 1 ITI5513 Inteligencia Artificial — Moka: emociones en la cara de mis perros — Edgar Coronel

Estimado profesor:

Le envío la entrega de la Práctica 1 de la materia ITI5513 Inteligencia Artificial (Universidad Anáhuac), correspondiente al proyecto "Moka: emociones en la cara de mis perros".

El repositorio está público en GitHub y el release de la entrega contiene los tres entregables solicitados por la rúbrica: video, reporte y modelo entrenado.

## Entregables

| Qué | Enlace |
|---|---|
| Repositorio (código, scripts, app, notebook generado) | https://github.com/edgarcoroneln/moka-project |
| Release de la entrega | https://github.com/edgarcoroneln/moka-project/releases/tag/entrega-practica-1 |
| Video (3–5 min, demo de la app desde el iPhone) | https://github.com/edgarcoroneln/moka-project/releases/download/entrega-practica-1/moka_video.mp4 |
| Reporte final (PDF, 8 páginas, portada Anáhuac) | https://github.com/edgarcoroneln/moka-project/releases/download/entrega-practica-1/Moka_reporte.pdf |
| Modelo entregado (pesos) | https://github.com/edgarcoroneln/moka-project/releases/download/entrega-practica-1/moka_cnn.pt |
| Configuración del modelo | https://github.com/edgarcoroneln/moka-project/releases/download/entrega-practica-1/config.json |

## Sobre la entrega

- **Video:** grabación de una sola toma (4 min 51 s) que demuestra la app desde el iPhone: caso nuevo con clase, probabilidad y umbral en pantalla, respuesta en segundos (~15 ms), caso fuera de dominio ("Dos perros" rechazado), caso difícil (foto oscura rechazada), métricas y análisis de errores en la pestaña "Resultados del modelo", sin cortes.
- **Reporte:** 8 páginas (portada Anáhuac + 7 de contenido), con resumen de la prueba, fiabilidad, barrido del umbral, matriz de confusión, PCA en 3D y tarjeta de resultado. Todas las gráficas captadas de la app local para que reporte, app y video coincidan.
- **Modelo:** CNN propia entrenada desde cero (sin pesos preentrenados), 4.7 MB, junto con su `config.json`. Con ellos la app corre en otra computadora sin volver a entrenar (`uv run python app/app.py`).

## Cómo correr la app en otra computadora

```bash
git clone https://github.com/edgarcoroneln/moka-project.git
cd moka-project
uv sync
gh release download entrega-practica-1 --pattern "moka_cnn.pt" --pattern "config.json" --dir models
uv run python app/app.py
# Abrir http://localhost:7860 en el navegador
```

Quedo atento a cualquier comentario o duda.

Saludos cordiales,

Edgar Coronel

---

Firma sugerida:
Edgar Coronel
Universidad Anáhuac
ITI5513 Inteligencia Artificial — Práctica 1
