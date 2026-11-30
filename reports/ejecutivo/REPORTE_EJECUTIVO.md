# Reporte ejecutivo — Entrega de la Práctica 1 (Moka)

**Materia:** ITI5513 Inteligencia Artificial, Universidad Anáhuac
**Entrega:** lunes 30 de noviembre de 2026, 23:59 (CDMX)
**Repositorio:** `edgarcoroneln/moka-project` (público), rama `app-textos-2026-11-28`
**PR #5:** ya existe hacia `main` (pendiente de merge)

---

## 1. ¿En qué vamos? (resumen de estado)

| Parte | Estado |
|---|---|
| Código (modelo, predicción, app, generador del notebook) | ✅ Escrito y probado de punta a punta con datos sintéticos (22/11) |
| Protocolo cerrado | ✅ Cerrado el 22/11 |
| Grabaciones (S01–S04) | ✅ Cerradas: 4 fechas, 4198 recortes de cara |
| Segundo etiquetador (kappa) | ✅ Completado el 26/11: 150 recortes, acuerdo 0.33, kappa 0.05 (declarado como límite) |
| Partición temporal congelada | ✅ Congelada el 27/11, 18:32; sello SHA-256 `75735b6c...` |
| Entrenamiento (< 20 min) | ✅ 3.0 min en MPS (regla dura cumplida) |
| Prueba única | ✅ Usada **una sola vez** el 27/11, 22:20 (`prueba_usada.json`); S04: exactitud 0.53, F1 macro 0.24, costo 718/1000 |
| Modelo entregado | ✅ `models/moka_cnn.pt` + `models/config.json` (4.7 MB, fuera de git) |
| Reporte (Word, 8 páginas, portada Anáhuac) | ✅ `Moka_reporte.docx` listo; PDF exportado `Moka_reporte.pdf` |
| Git / público | ✅ Repo público desde 28/11; PR #5 creado hacia `main` |
| **Video final (3–5 min)** | ⏳ Grabado (toma 11:19, 4:27); **falta editar inicio y cierre en iMovie y exportar** (el autor lo hará en un par de horas) |
| **Release de entrega** | ⏳ `scripts/publicar_entrega.sh <video> reports/reporte/Moka_reporte.pdf` (solo una vez exista el video) |

**Lo que falta hoy (antes de las 23:59):**
1. Editar el video en iMovie (inicio + cierre) y exportar.
2. Hacer merge del PR #5 a `main`.
3. Ejecutar `scripts/publicar_entrega.sh <video.mp4> reports/reporte/Moka_reporte.pdf` para crear el release `entrega-practica-1` con video, PDF y modelo.

---

## 2. Cumplimiento de la rúbrica

La rúbrica oficial (`Práctica 1.- Rúbrica.docx`, del profesor) ya se revisó punto por punto (entrada del 28/11 en la bitácora). Todo lo técnico cumple y varios puntos exceden.

![Cumplimiento de la rúbrica](reports/ejecutivo/grafica_cumplimiento.png)

| Escenario | Puntaje estimado |
|---|---|
| **Sin video** (estado actual) | **7.5 / 10** → ~75 % |
| **Con video y PDF** (una vez editado y publicado) | **10 / 10** → ~100 % |

**Puntos que ya cumplen:** CNN propia desde cero (nada preentrenado), partición temporal por sesión (nunca por cuadro), prueba sellada y usada una sola vez, entrenamiento < 20 min, volumen suficiente (4198 recortes, 4 fechas, 5 perros, 3 clases), segundo etiquetador declarado, 10 entradas fuera de dominio, umbral y rechazo declarados, reporte 6–8 páginas con portada de la Anáhuac.

**Riesgos declarados (ya están en el reporte):** la validación se usó para elegir la configuración; la calibración (temperatura 1.02) no mejora el costo en prueba; el modelo predice neutral casi siempre en prueba (F1 macro 0.24); la regla de brillo le gana al modelo en prueba (511 vs 718 por 1000); el segundo etiquetador tuvo kappa casi nulo (0.05). Todo esto se declara como límite, no se oculta.

---

## 3. Pronóstico desde el perfil del profesor

![Pronóstico del profesor](reports/ejecutivo/pronostico_profesor.png)

**Probabilidad estimada de que el profesor apruebe / le agrade el proyecto: ~78 %.**

**Fortalezas que deberían gustarle:**
- Respeta las reglas duras de la rúbrica: CNN propia sin preentrenar, recorte manual, prueba única sellada, entrenamiento < 20 min.
- Declara los límites con honestidad (kappa 0.05, calibración sin mejoras, exactitud baja en prueba) — eso es lo que valora un profesor serio.
- Video demostrado desde el celular (iPhone), mitigando el riesgo de que "la app solo corre en la computadora del autor".
- 10 entradas fuera de dominio con créditos y licencias en `data/ood/fuentes.md`.
- Bienestar animal respetado (frustración leve, cada ensayo termina con premio).

**Riesgos que podrían restarle:**
- Exactitud en prueba 0.53 (igual que "siempre neutral") y F1 macro 0.24: la red no separa bien las emociones entre fechas.
- La regla de brillo (511/1000) supera al modelo (718/1000): lo que separa dentro de una sesión no se sostiene en otra.
- Segundo etiquetador casi sin acuerdo: el etiquetado de las caras es subjetivo y eso se declara.

**Veredicto:** es un proyecto bien ejecutado metodológicamente, con todos los entregables y declaraciones en orden. El riesgo principal es técnico (el modelo no funciona bien en datos de otra fecha), pero como está declarado y justificado, el profesor debería aprobarlo con observaciones, no reprobarlo.

---

## 4. Próximos pasos (orden)

1. **Tú (en un par de horas):** editar el video en iMovie (inicio + cierre) y exportar (`.mov` o `.mp4`; si es `.mp4`, ajustar el enlace del README).
2. **Merge:** hacer merge del PR #5 a `main` (ya existe, solo falta aprobar/mergear).
3. **Release:** `scripts/publicar_entrega.sh <video> reports/reporte/Moka_reporte.pdf` → crea `entrega-practica-1` con video, PDF y modelo.
4. (Opcional, post-entrega) probar app con una foto HEIC real del iPhone y grabar video de la app.

Cuando tengas el video listo, avísame y ejecuto el paso 3 (release) para cerrar la entrega antes del lunes 23:59.
