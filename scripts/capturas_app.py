"""Capturas de la pestaña «Resultados del modelo» de la app para el reporte en Word.

El diagrama de fiabilidad no se captura: la app muestra tal cual `figures/fiabilidad_validacion.png`, y el
reporte usa ese mismo archivo.

Así las gráficas del reporte son las mismas que se ven en la app (y en el video). Requiere la app corriendo en
http://localhost:7860 (`uv run python app/app.py`) y Google Chrome instalado. Solo mira la página: no corre la
prueba ni cambia el modelo.

Uso:
    uv run --with playwright python scripts/capturas_app.py        # -> figures/app_*.png
"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[1]
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:7860/?__theme=light"
FIG = REPO / "figures"


def main() -> None:
    with sync_playwright() as p:
        nav = p.chromium.launch(channel="chrome")
        pg = nav.new_page(viewport={"width": 1180, "height": 1000}, device_scale_factor=2, color_scheme="light")
        pg.goto(URL, wait_until="domcontentloaded")
        pg.get_by_role("tab", name="Resultados del modelo").click()
        pg.wait_for_timeout(1500)

        def subpestana(nombre: str) -> None:
            pg.get_by_role("tab", name=nombre).click()
            pg.wait_for_timeout(2000)

        def foto(loc, nombre: str) -> None:
            loc.scroll_into_view_if_needed()
            pg.mouse.move(0, 0)  # sin el puntero encima, Plotly esconde su barra de herramientas
            pg.wait_for_timeout(800)
            loc.screenshot(path=FIG / nombre)
            print(f"-> figures/{nombre}")

        subpestana("Prueba única")
        foto(pg.locator(".moka-stats:visible").first, "app_prueba_tarjetas.png")
        foto(pg.locator(".moka-hbars:visible").first.locator("xpath=.."), "app_prueba_costos.png")

        # Las gráficas se capturan con la página más angosta, para que el texto se lea en el reporte.
        pg.set_viewport_size({"width": 700, "height": 1000})
        pg.wait_for_timeout(1500)
        foto(pg.locator(".moka-plot:visible").first, "app_matriz_prueba.png")

        subpestana("Cómo aprendió")
        foto(pg.locator(".moka-plot:visible").nth(1), "app_barrido.png")

        subpestana("Aprendizaje en 3D")
        for etiqueta, nombre in [("Perro", "app_pca_perro.png"), ("Emoción (contexto)", "app_pca_emocion.png")]:
            pg.get_by_label(etiqueta, exact=True).check()
            pg.wait_for_timeout(2500)
            foto(pg.locator(".moka-plot:visible").first, nombre)
        nav.close()


if __name__ == "__main__":
    main()
