# Bitácora de Moka

Registro corto de avances y decisiones, para retomar sin revisar todo el repo. La entrada más reciente va arriba. Cada sesión de trabajo agrega una entrada: qué se hizo, qué se decidió y qué sigue. Sirve también como fuente para el reporte (`reports/reporte/main.tex`): quién etiquetó, cuánto tomó, qué cambió en el protocolo y por qué.

Entrega: **lunes 30 de noviembre de 2026, 23:59 (CDMX)**.

## Estado actual

| Parte | Estado |
|---|---|
| Código (scripts, modelo, predicción, app, generador del notebook) | Escrito y probado de punta a punta con datos sintéticos (22 de noviembre) |
| Protocolo (`docs/protocolo.md`) | Cerrado el 22 de noviembre |
| Montaje | Bien desde S02 (24 de noviembre): las dos cámaras a ras de piso y a la altura de los ojos, el plato a la vista en las dos, sin personas en cuadro (solo la mano), 1920 x 1080, SDR, 29.97 cuadros por segundo. En S02 y S03 **no se siguió el orden de la tarjeta** y en S03 el plato vacío quedó a la vista durante el neutral. En S04 (27 de noviembre) se siguió el reloj del artefacto: 5 A, 3 F y 1 N por perro, ninguno descartado, aunque Miguel y Teo recibieron el orden de otro perro (ver entradas del 24, 26 y 27) |
| Datos reales (`data/eventos.csv`, `data/processed/recortes.csv`) | **Grabaciones cerradas: cuatro fechas, 4198 recortes de cara.** S01 (23 de noviembre): **554** (117 A, 437 F), sin neutral. S02 (24): **1056** (279 A, 449 F, 328 N). S03 (26): **1121** (231 A, 360 F, 530 N). S04 (27): 90 ventanas válidas, 2284 cuadros y **1467 recortes** (316 A, 371 F, 780 N). Total: 943 A, 1617 F y 1638 N. Plan A: entrenamiento 1610, validación 1121 y prueba 1467 (entrada del 27) |
| Piloto P01 (22 de noviembre) | Solo preentrenamiento, montaje no válido; no entra a los datos |
| Segundo etiquetador y kappa | Completado el 26 de noviembre: 150 recortes, acuerdo 0.33, kappa de Cohen 0.05. Baja concordancia; se declara en el reporte como límite. |
| Partición | **Congelada el 27 de noviembre, 18:32.** `hacer_particion.py`: entrenamiento S01 y S02 (1610), validación S03 (1121) y prueba S04 (1467); ninguna sesión partida. Sello SHA-256 de la lista de prueba: `75735b6c51b262fa44e2f8f62297de790b26753279c773eb4021cb0b364ef788` (`data/processed/prueba_sello.json`, fuera de git) |
| Entrenamiento, calibración, prueba única | **Prueba usada una sola vez el 27 de noviembre, 22:20** (`prueba_usada.json`). Configuración fijada el 27 antes de la prueba. Prueba S04: exactitud 0.53 (igual a «siempre neutral»), F1 macro 0.24; predice neutral casi siempre. Costo 718 por cada 1000 contra 747 de «siempre atender» y 511 de la regla de brillo, que gana. Entrenamiento de 3.0 min, notebook completo de 22.4 min (entrada del 27, prueba única) |
| Entradas fuera de dominio (10) | **10 de 10** en `data/ood/` y en `data/ood/ood.csv`: 8 de Wikimedia Commons, `ood_04` (foto de un Shih Tzu en la pantalla de un iPad, tomada por el autor el 24) y `ood_07` (Teo de espaldas, de un video de S01). Créditos en `data/ood/fuentes.md` |
| Reporte PDF | **Borrador completo el 27 de noviembre** (10 páginas, compila con tectonic): caso y costo, datos y declaraciones, decisiones con la tabla de configuraciones, evaluación (validación, un perro fuera, prueba, ¿por qué no funciona?), errores con Grad-CAM, fuera de dominio y límites. Falta la revisión del autor |
| Correos a Haifa (Zamansky) y al profesor | Correo a Zamansky enviado el 22 de noviembre de 2026, sin respuesta registrada. Correo al profesor enviado: respondió que se puede usar la información para un caso de uso adicional, si da tiempo. |
| Git | `edgarcoroneln/moka-project` (privado), primer commit `4f66668` |

## Pendientes, en orden

1. Revisar el borrador del reporte (`reports/reporte/main.pdf`), probar que `app/app.py` carga el modelo final y hacer el commit de entrega antes del lunes 30, 23:59.
2. **Después de entrenar** (sin tocar el clasificador ni la prueba): página propia e interactiva en lugar de la interfaz de Gradio, con la cámara dentro de la página, recorte automático y la información de las sesiones; ver la entrada del 26.

## 2026-11-27, noche (diagnóstico al repo y borrador del reporte)

- **Scripts del diagnóstico en `scripts/diagnostico/`** (antes vivían en una carpeta temporal): `base.py` (carga solo entrenamiento y validación, nunca la prueba), `configuraciones.py`, `cara_centrada_binaria.py`, `normalizacion_sesion.py` y `resnet18_comparacion.py`. Las tablas originales, las que citan esta bitácora y el reporte, están en `reports/diagnostico/`. Variables: `MOKA_EPOCAS` (30) y `MOKA_DIAG_SALIDA`.
- **Prueba rápida** con `MOKA_EPOCAS=1` en una carpeta temporal: los cuatro corren desde el repo, y las configuraciones cuya mejor época fue la primera dan exactamente las cifras originales (por ejemplo, aumentos fuertes de color 0.358 y 0.268).
- **Reporte reescrito** (`reports/reporte/main.tex`, 10 páginas): datos de las cuatro fechas, partición con su sello, declaraciones de S01 a S04, tabla de las configuraciones probadas contra validación, ResNet-18 como comparación (antes decía MobileNet), temperatura contra isotónica con cifras, evaluación con la prueba única y los baselines, un perro fuera, ¿por qué no funciona?, los 20 errores (17 de Teo, casi todos cuadros seguidos de cuatro ventanas, con confianza de 0.50 a 0.51), Grad-CAM (mancha ancha sobre la cabeza, no ojos ni boca) y la tabla de fuera de dominio.

## 2026-11-27, noche (prueba única)

`MOKA_PRUEBA=1 uv run jupyter nbconvert --to notebook --execute --inplace notebooks/01_moka_emociones.ipynb`, con la configuración final (dropout 0.5, AdamW 3e-4 con decaimiento 1e-2, aumentos fuertes). Terminó sin errores y escribió `data/processed/prueba_usada.json` a las 22:20. **La prueba ya no se vuelve a correr**; cualquier ajuste posterior se reporta junto a este resultado, como corrección declarada.

**Tiempos** (MPS): modelo final 3.0 min (regla de menos de 20 min cumplida), alternativas 6.8, un perro fuera 12.2 y el notebook completo 22.4 min.

**Prueba S04** (1467 recortes: 316 A, 371 F, 780 N):

| Clase | Precisión | Recall | F1 |
|---|---|---|---|
| Anticipación positiva | 0.00 | 0.00 | 0.00 |
| Frustración | 1.00 | 0.01 | 0.01 |
| Neutral | 0.54 | 1.00 | 0.70 |
| **Macro** | 0.51 | 0.34 | **0.24** |

Exactitud 0.533, la misma que «siempre neutral» (780 de 1467). El modelo repite en la prueba lo que hacía en validación (F1 0.24): casi todo lo manda a neutral.

**Calibración y decisión de costo** (falso negativo 3, falso positivo 1; umbral 0.23 elegido en validación):

| | Costo por cada 1000 | Exactitud |
|---|---|---|
| Modelo calibrado (T = 1.02) | 718 | 0.53 |
| Modelo sin calibrar | 701 | |
| Siempre atender | 747 | 0.25 |
| Nunca atender | 759 | |
| Siempre frustración | 747 | 0.25 |
| **Regla de brillo más cercano** | **511** | 0.54 |

- El modelo le gana por poco a «siempre atender» y a «nunca atender», pero **la regla de brillo le gana a todo** en prueba. En validación fue la peor (839 contra 679 de «siempre atender»), así que no es señal de la emoción: el brillo depende de la luz, la cámara y el perro de cada sesión, y en S04 coincidió con las clases. Es coherente con el diagnóstico (lo que separa dentro de una sesión no se sostiene en otra); se reporta tal cual.
- ECE 0.087 (0.057 en P(frustración)), contra 0.033 en validación. La temperatura casi no cambia nada (1.02) y, sin calibrar, el costo sale un poco menor.

**Fuera de dominio**: rechaza 2 de 10 (los dos perros juntos y el dibujo, confianza 0.37 y 0.39 contra el umbral 0.39). El gato sale como anticipación con 0.48 y las otras siete como neutral, con confianzas de 0.43 a 0.50: el umbral de rechazo queda pegado a la confianza típica y no separa.

**Un perro fuera** (solo entrenamiento y validación, antes de la prueba): exactitud de 0.25 (Patricio) a 0.38 (Teo).

**Figuras y salidas**: `figures/matriz_prueba.png`, `errores_prueba.png`, `grad_cam_validacion.png`, `un_perro_fuera.csv`, `alternativas.csv`; 20 errores en `data/processed/errores_para_agrupar.csv`; modelo en `models/moka_cnn.pt` y `models/config.json`. Copia del notebook anterior a la prueba en el scratchpad de la sesión (no en el repo).

**Siguiente**: reporte (evaluación, errores, fuera de dominio, las 11 configuraciones probadas contra validación, la comparación con ResNet-18, la regla de brillo como hallazgo y las declaraciones de S02 a S04).

## 2026-11-27, noche (primer entrenamiento y diagnóstico, sin tocar la prueba)

- Notebook regenerado y ejecutado completo con datos reales, sin `MOKA_PRUEBA` (salida en el scratchpad; el notebook del repo solo cambió por la regeneración). No existe `prueba_usada.json`. Cómputo: modelo final 1.8 min en MPS, alternativas 3.2, un perro fuera 6.6 y cuaderno completo 11.7 min.
- **Resultado en validación (S03): la red no aprende nada que sirva en otra fecha.** Exactitud 0.23 y F1 macro 0.23; 341 de 530 neutrales salen como anticipación. La pérdida de validación nunca baja de 1.40 (adivinar parejo da 1.10) y el mejor punto es la época 2. Baselines: siempre frustración 0.32, brillo 0.37; costo por 1000: siempre atender 679, la red con su umbral 679. La temperatura se fue a 110 716, así que las probabilidades quedan planas (0.333), el umbral de frustración queda en 0 y no se rechaza ninguna de las 10 entradas fuera de dominio. Sin pesos por clase: 0.32; sin aumentos: 0.37. Un perro fuera: de 0.22 (Teo) a 0.42 (Inés).
- **Diagnóstico** (`scratchpad/entreno/diagnostico*.py`, solo S01 a S03, validando por fecha: S03 y, rotando, S02):

| Configuración | Exactitud S03 / S02 | F1 macro S03 / S02 | Pérdida S03 / S02 |
|---|---|---|---|
| Regresión logística sobre píxeles 24 x 24 | 0.28 / 0.38 | 0.28 / 0.34 | |
| Red actual | 0.47 / 0.38 | 0.21 / 0.37 | 1.38 / 1.24 |
| Regularizada (lr 3e-4, wd 1e-2, dropout 0.5) | 0.53 / 0.34 | 0.33 / 0.25 | 1.13 / 1.09 |
| Regularizada y aumentos fuertes, color | 0.53 / 0.33 | 0.36 / 0.27 | 1.04 / 1.10 |
| Regularizada y aumentos fuertes, gris | 0.47 / 0.43 | 0.21 / 0.20 | 1.05 / 1.10 |
| Cara centrada (65 %) y aumentos fuertes | 0.47 / 0.31 | 0.27 / 0.24 | 1.07 / 1.16 |
| Binaria, frustración contra el resto | 0.51 / 0.52 | 0.48 / 0.51 | 0.75 / 0.72 (la previa da 0.63 / 0.68) |
| **Control con fuga**: al azar por cuadro dentro de S02 y S03 | 0.86 | 0.85 | 0.44 |

- Lectura: con la partición al azar por cuadro la red llega a 0.86, así que las caras se pueden aprender **dentro de una sesión**; entre fechas todo queda en el azar (F1 macro de 0.20 a 0.37 con tres clases, 0.48 a 0.51 con dos) y casi siempre el mejor punto es la primera época. Lo que la red aprende es propio de la sesión (luz, encuadre, ropa, momento de la sesión), no la expresión. Coincide con el segundo etiquetador (kappa 0.05): a simple vista tampoco se distingue. Las exactitudes de 0.47 a 0.53 en S03 son sobre todo predecir neutral, la clase mayoritaria de S03.
- **Dos últimos intentos** (28 de noviembre, madrugada; mismos pliegues por fecha):

| Intento | F1 macro S03 / S02 |
|---|---|
| CNN regularizada, normalizada por canal en cada sesión y cámara | 0.24 / 0.24 |
| CNN regularizada, restando la imagen media de cada sesión y cámara | 0.21 / 0.25 |
| Regresión logística, normalizada por canal / imagen media | 0.29 / 0.39 y 0.32 / 0.37 |
| **ResNet-18 preentrenada en ImageNet, congelada, con regresión logística (solo comparación)** | 0.37 / 0.35 |
| ResNet-18, rasgos centrados por sesión y cámara | 0.35 / 0.45 |
| ResNet-18, control con fuga (al azar por cuadro en S02 y S03) | 0.82 |
| ResNet-18, un perro fuera (S01 a S03) | de 0.29 (Moka) a 0.41 (Miguel) |

  La normalización por sesión no ayuda a la CNN. Una red preentrenada con millones de fotos apenas pasa el azar entre fechas (0.33 con tres clases) y llega a 0.82 dentro de la sesión: el límite está en los datos (5 perros, 4 fechas, diferencias de expresión pequeñas frente a las de cada sesión), no en la arquitectura. Se descargaron con permiso los pesos `resnet18-f37072fd.pth` (44.7 MB, download.pytorch.org) en `~/.cache/torch`; no forman parte del modelo entregado. Scripts en el scratchpad (`norm_sesion.py`, `preentrenada.py`); falta pasarlos al repo si van al reporte.
- **Configuración final** (elegida antes de usar la prueba, con el criterio de la menor pérdida de validación promedio en los dos pliegues por fecha): dropout 0.5, AdamW con tasa 3e-4 y decaimiento 1e-2, pesos por clase y aumentos fuertes (recorte de 60 a 100 %, rotación de 15°, brillo y contraste 0.5, saturación 0.4, tono 0.05). Cambios en `comun/modelo.py` y `scripts/build_notebook.py`; el notebook lo explica en la sección 3. En total se probaron 11 configuraciones contra validación; se declaran.
- **Notebook con la configuración final, sin la prueba**: entrenamiento 2.0 min, cuaderno completo 12.9 min. Validación S03: exactitud 0.48, F1 macro 0.24; predice neutral casi siempre (recall de neutral 1.00, de frustración 0.00). La mejor época es la primera (pérdida de validación 1.06, apenas bajo el 1.10 de adivinar parejo). Ahora sí calibra: temperatura 1.02, ECE de P(frustración) 0.033. Umbral de frustración 0.23 con costo de 662 por 1000 contra 679 de siempre atender (elegido en la misma validación, optimista); rechazo con confianza menor a 0.39, que rechaza 2 de las 10 entradas fuera de dominio. Sin pesos por clase: 0.32; sin aumentos: 0.51 (costo 578). Un perro fuera: de 0.25 (Patricio) a 0.38 (Teo).
- Siguiente: corrida única de prueba con `MOKA_PRUEBA=1` (pendiente de confirmación del autor) y reporte.

## 2026-11-27, noche (partición congelada)

- `uv run python scripts/hacer_particion.py` con los 4198 recortes de 20 sesiones (4 fechas, 5 perros). Entrenamiento: 23 y 24 de noviembre (396 A, 886 F, 328 N); validación: 26 (231 A, 360 F, 530 N); prueba: 27 (316 A, 371 F, 780 N). Ninguna sesión queda en dos conjuntos.
- Por perro (entrenamiento / validación / prueba): Inés 176 / 101 / 215, Miguel 428 / 365 / 343, Moka 382 / 187 / 347, Patricio 297 / 159 / 225, Teo 327 / 309 / 337.
- Sello: `n_prueba` 1467, SHA-256 `75735b6c51b262fa44e2f8f62297de790b26753279c773eb4021cb0b364ef788`, creado 2026-11-27T18:32:33. Como `data/processed/` está fuera de git, el hash queda aquí para citarlo en el reporte. Desde ahora no se tocan los recortes ni las cajas de S04; si algo cambia, se declara.

## 2026-11-27 (S04: tiempos, cuadros, recorte de caras y cierre de las grabaciones)

**Videos.** Los 10 de S04 en `data/raw/videos/` (`<Perro>_Iphone_27 Nov.MOV` y `<Perro>_Ipad_27 Nov.MOV`), 1920 x 1080 a 29.97 cuadros por segundo, SDR, de 6.9 a 7.1 minutos, grabados entre las 15:31 y las 16:10. Mismo cuarto que S02 y S03, con el perro más lejos de las cámaras (sobre el tapete turquesa) y el plato en primer plano, sobre la tabla roja; se ve el premio encima del plato. Desfases del iPad respecto al iPhone (audio, dispersión de 0.00 a 0.01 s): Moka -0.13, Inés +1.12, Miguel -2.14, Teo -2.00 y Patricio -1.88 s.

**Se siguió el reloj del artefacto «Moka en el tapete».** Neutral de 60 s desde el segundo 0 con el plato fuera del banco, 10 s para poner el plato, 3 esperas de calentamiento y los 8 ensayos. Los tiempos medidos caen en el horario del reloj con un corrimiento fijo por perro (de 5 a 14 s, lo que tardaron en tocar Iniciar después de arrancar las cámaras). Cada perro tuvo **5 anticipaciones y 3 frustraciones** e Inés, por fin, sus 3 frustraciones. Moka, Inés y Patricio siguieron su orden; **Miguel recibió el orden de Moka y Teo el de Miguel** (las pestañas se cruzaron). Como siempre, la clase sale de la espera medida, y la hoja `data/hojas/2026-11-27.csv` se reescribió con el orden real (la tarjeta `2026-11-27.md` conserva el sorteado).

**Cómo se sacaron los tiempos.** El brazo de quien da el premio entra por arriba del cuadro y el perro nunca llega a esa franja, así que se midió, a 10 cuadros por segundo, el cambio en la franja superior del iPhone (y < 220 px) contra un fondo móvil (mediana de ±20 s, para tolerar que la cámara se mueva). Cada ensayo deja tres apariciones del brazo: poner el premio (su final es `t0`), bajar el plato (su inicio es `t_mano`) y regresarlo. Se verificaron 14 ensayos cuadro a cuadro cada 0.25 s: coinciden a 0.25 s o menos, salvo Miguel A4, donde la mano sale 0.4 s después (se usó 355.8 s). El neutral son los 60 s antes de que la mano entre a poner el plato.

**Orden real** (A = anticipación, F = frustración, N = neutral; ningún ensayo descartado):

| Perro | Orden | Neutral (iPhone) | Notas |
|---|---|---|---|
| Moka | N A F A F A A A F | 7.3 a 67.3 s | el iPhone se cae del 236 al 239 s, entre A2 y F2; el encuadre cambia un poco |
| Inés | N A F A F A A A F | 9.9 a 69.9 s | desde los 318 s está echada a un lado del tapete, sujeta por la correa; no alcanza el plato y la cara se ve en el iPhone |
| Miguel | N A F A F A A A F | 8.5 a 68.5 s | en la tarjeta tocaba A F A F A F A A |
| Teo | N A F A F A F A A | 5.3 a 65.3 s | en la tarjeta tocaba A F A F A A A F |
| Patricio | N A F A F A A F A | 14.2 a 74.2 s | el plato se retira a los 6.5 s, antes del neutral |

**Esperas.** Anticipación: 6.8 s en promedio (de 4.9 a 8.1). Frustración: 17.2 s (de 15.7 a 19.2). Son unos 2 s más largas que en el protocolo porque el reloj daba 4 s para poner el premio y quien lo pone saca la mano antes, a 1 o 2 s; la cuenta de 5 o 15 s empezaba cuando el reloj terminaba esos 4 s. Las ventanas se cortan en t0 + 5 y t0 + 15, así que lo etiquetado no cambia: los primeros 5 s después de t0 en anticipación y de t0 + 5 a t0 + 15 en frustración. Se declara.

**Registro y eventos.** `sincronizar.py` copió los 90 tiempos del iPhone al iPad y `registro_a_eventos.py` dio **90 ventanas válidas** en S04 (por cámara: 25 A, 15 F y 5 N); los avisos de «duró … se esperaban» son los de las esperas largas y no cambian las ventanas. `extraer_cuadros.py` sacó **2284 cuadros** de S04 (unos 97 A, 120 F y 240 N por perro), sin tocar los de S01 a S03.

**Recorte de caras.** Los 10 videos entraron a `data/recorte_claves.json` con cajas puestas a mano por Claude, igual que en S02 y S03: una por ventana A y F y seis en el neutral (cada 20 cuadros), con umbral de pérdida 0.35 (0.45 en los dos videos de Patricio, que es negro y el seguimiento se soltaba). Dos revisiones con las hojas de `--hoja`: 185 cajas en total (97 de la segunda pasada, donde el seguimiento se había perdido), 48 cortes a propósito (cara de lado o cabeza abajo hasta la siguiente caja) y **381 cuadros descartados** (perfil, cabeza agachada, movimiento, caja sobre el cuerpo o la silla). Quedan **1467 recortes** de 2284 cuadros (737 del iPhone y 730 del iPad). Una muestra al azar de 60 recortes: las 60 son caras. La corrida completa de `recortar_seguimiento.py` reescribió `recortes.csv` y los PNG: S01 a S03 quedaron idénticos (2731, mismos archivos) y hay 4198 PNG, uno por fila no descartada.

| S04 | A | F | N | Total | Ventanas sin recortes |
|---|---|---|---|---|---|
| Moka | 73 | 80 | 194 | 347 | |
| Inés | 33 | 46 | 136 | 215 | F3 (echada fuera del tapete) |
| Miguel | 94 | 97 | 152 | 343 | |
| Teo | 77 | 83 | 177 | 337 | |
| Patricio | 39 | 65 | 121 | 225 | F3 (cabeza abajo todo el ensayo) |
| **Total** | **316** | **371** | **780** | **1467** | 43 de 45 ventanas con recortes |

Inés y Patricio, oscuros, conservan menos de la mitad de sus cuadros de A y F; Miguel, Moka y Teo, entre 67 y 97 %.

**Cierre de las grabaciones.** No hace falta grabar más. Con el plan A (S01 y S02 de entrenamiento, S03 de validación y S04 de prueba):

| Partición | A | F | N | Total |
|---|---|---|---|---|
| Entrenamiento (S01, S02) | 396 | 886 | 328 | 1610 |
| Validación (S03) | 231 | 360 | 530 | 1121 |
| Prueba (S04) | 316 | 371 | 780 | 1467 |
| **Total** | **943** | **1617** | **1638** | **4198** |

- Las tres clases están en las tres particiones y los cinco perros están en las tres. El único hueco es Inés sin frustración en validación (S03); en prueba sí tiene (46).
- El entrenamiento está cargado a frustración (55 %) y la prueba a neutral (53 %). Se reporta F1 macro y la matriz de confusión, no solo exactitud, y el entrenamiento pondera las clases.
- Revisado contra la rúbrica: cuatro fechas, partición temporal por sesión, dos cámaras, el orden real registrado, bienestar respetado (cada ensayo terminó con premio), 10 entradas fuera de dominio y el segundo etiquetador hecho. Pendiente de los datos: nada.

**Qué sigue.** `hacer_particion.py` (escribe `prueba_sello.json` y congela S04), entrenamiento de menos de 20 minutos con validación en S03 y «un perro fuera» solo en entrenamiento y validación, calibración y reglas de rechazo, una sola corrida de prueba con `MOKA_PRUEBA=1` y el reporte con las declaraciones de abajo. Después, la página interactiva.

**Para declarar en el reporte (S04):** pestañas cruzadas (Miguel y Teo con el orden de otro perro; la clase sale de la espera medida), esperas unos 2 s más largas que el protocolo (las ventanas se cortan igual), calentamiento después del neutral, la caída del iPhone de Moka entre A2 y F2, Inés fuera del tapete desde los 318 s y los tiempos sacados de la franja del brazo en lugar de las tiras del plato.

## 2026-11-26, cierre (decisión: S04 el viernes 27)

- Se elige el **plan A**: grabar S04 el 27 para tener cuatro fechas. Entrenamiento con S01 y S02 (las tres clases), validación con S03 y prueba con S04. La partición sigue siendo temporal por sesión, sin nada extra que declarar sobre ella.
- `hoja_sesion.py --sesion S04 --perro Moka Ines Miguel Teo Patricio --fecha 2026-11-27`. Orden sorteado (semilla 42 + sesión); los cinco empiezan con el neutral:

| Perro | Orden |
|---|---|
| Moka | N A F A F A A A F |
| Inés | N A F A F A A A F |
| Miguel | N A F A F A F A A |
| Teo | N A F A F A A A F |
| Patricio | N A F A F A A F A |

- La tarjeta `data/hojas/2026-11-27.md` tiene una sección nueva, «Correcciones para hoy», con lo que falló en S03. Se agregó a mano: si se vuelve a correr `hoja_sesion.py` para esa fecha, se pierde.
- La guía `gui_sesion_2026-11-27.html` sale de la misma plantilla que la de S03, con la lista de cambios respecto a S03 y avisos para Inés (3 F) y Patricio (correa corta).
- Calendario: grabar el 27; procesar el 27 y 28; partición, entrenamiento y corrida única de prueba el 28; reporte el 29; entrega el 30.

## 2026-11-26, noche (S03: tiempos, cuadros, recorte de caras y ¿alcanzan los datos?)

**Videos.** Los 10 de S03 en `data/raw/videos/` (`<Perro>_Iphone_26 Nov.MOV` y `<Perro>_Ipad_26 Nov.MOV`), 1920 x 1080 a 29.97 cuadros por segundo, de 3.5 a 5.2 minutos. Mismo cuarto y montaje que S02. Desfases del iPad respecto al iPhone (audio, dispersión 0.00 s en todas las ventanas): Moka +0.86, Inés -2.20, Miguel +0.89, Teo -2.53 y Patricio -2.21 s.

**Cómo se sacaron los tiempos.** La señal de mano en cuadro de S02 se confunde con los movimientos del perro, así que esta vez la referencia fue una **tira de la esquina del plato cada segundo** (en el iPad para Moka, que tapa el plato en el iPhone): se ve cuándo aparece el premio en el plato del banco y cuándo el plato baja. `t0` es cuando la mano sale después de poner el premio y `t_mano` cuando vuelve a entrar a bajar el plato; se afinaron con la señal de mano y, en los casos dudosos, con cuadros cada 0.25 s. Quien da el premio regresa el plato vacío y pone el premio unos segundos después; `t0` es el segundo momento. Como en S02, **la clase sale de la espera medida**, no de la tarjeta. La hoja `data/hojas/2026-11-26.csv` se reescribió con el orden real (la tarjeta `2026-11-26.md` conserva el orden sorteado).

**Orden real** (A = anticipación, F = frustración, N = neutral; x = ensayo descartado):

| Perro | Orden | A | F | N |
|---|---|---|---|---|
| Moka | A A F A F F A A F F N | 5 | 5 | al final |
| Inés | N A A x A A F | 4 | 1 | al inicio |
| Miguel | F F A A A F F N F | 3 | 5 | después del 7.º ensayo |
| Teo | N A A F F A A F F | 4 | 4 | al inicio |
| Patricio | N A x x F F A A A | 4 | 2 | al inicio |

Esperas medias: 5.9 s en anticipación (de 3.8 a 6.8) y 16.4 s en frustración (de 14.4 a 18.1) (las ventanas se cortan en 5 y 15 s). **Tres ensayos con `valido = 0`:** Inés A3 y Patricio A2 (el plato bajó unos 2 s después de poner el premio; Patricio alcanzaba el plato en el banco) y Patricio A3 (Patricio fuera de cuadro del 102 al 122 s). El calentamiento no se distingue en el video. Otros problemas: el plato vacío queda a la vista durante el neutral (el protocolo pide taparlo), alguien mueve el iPhone del 35 al 43 s en el neutral de Patricio (esos cuadros se cortaron), y a Inés le tocó **una sola** frustración y Miguel tuvo 5 F y 3 A (al revés de la tarjeta).

**Pipeline.** `registro_a_eventos.py`: 90 ventanas (84 válidas). `extraer_cuadros.py`: 2192 cuadros nuevos (5306 en total; los de S01 y S02 salieron idénticos). Recorte con `recortar_seguimiento.py`: **133 cajas iniciales** puestas por Claude sobre hojas con rejilla (una por ventana y una cada 20 cuadros en el neutral, o `null` si la cara no se ve) y `"perdida": 0.35`. Luego se revisaron los 1395 recortes en hojas por video y se marcaron **274 descartes** (pelo, nuca, la cara de espaldas o el seguimiento corrido al fondo). Quedan **1121 recortes de S03**; en una muestra al azar de 120, unos 116 muestran la cara. Se borraron 274 PNG que sobraban del primer recorte; los PNG coinciden con `recortes.csv` (2731).

| S03 | A | F | N | Total |
|---|---|---|---|---|
| Moka | 41 | 82 | 64 | 187 |
| Inés | 50 | **0** | 51 | 101 |
| Miguel | 58 | 150 | 157 | 365 |
| Teo | 34 | 90 | 185 | 309 |
| Patricio | 48 | 38 | 73 | 159 |
| **Total** | **231** | **360** | **530** | **1121** |

**Inés y la frustración.** Su única frustración de S03 la pasó de perfil o con la cabeza abajo y no dejó ningún recorte (en S02 dejó 3). Con 0 + 3 + 0, el modelo prácticamente no ve frustración de Inés: hay que declararlo y, si hay S04, darle al menos 3 frustraciones con el plato más arriba.

### ¿Alcanzan los datos para terminar?

- **Volumen: sí.** 2731 recortes (la rúbrica pide 500), tres fechas, cinco perros y tres clases.
- **Partición por defecto con 3 fechas: no sirve.** `hacer_particion.py` dejaría S01 de entrenamiento (554 recortes, **sin neutral**), S02 de validación y S03 de prueba: la red nunca vería la clase neutral al entrenar.
- **Plan A (recomendado): grabar S04 el viernes 27.** S01 y S02 de entrenamiento (1610: 396 A, 886 F, 328 N), S03 de validación (1121) y S04 de prueba. Es la partición planeada desde el 23 y la más limpia. Calendario: grabar el 27, procesar esa noche o el 28 (unas 3 a 4 horas con este método), entrenar el 28 (menos de 20 minutos), reporte el 29, entrega el 30.
- **Plan B (si no se puede grabar): con lo que hay.** S01 y S02 de entrenamiento y S03 partida **por perro** entre validación y prueba (por ejemplo Teo e Inés a validación, 410 recortes; Moka, Miguel y Patricio a prueba, 711). La prueba sigue siendo de otro día que el entrenamiento, pero validación y prueba comparten día y cuarto, y hay que agregar la opción a `hacer_particion.py`. Es defendible si se declara.
- **Límites que pesan más que la cantidad:** kappa de 0.05 con el segundo etiquetador; desbalance (en entrenamiento hay el doble de F que de A); el orden no siguió la tarjeta en S02 ni en S03; Inés casi sin frustración.

## 2026-11-26 (segundo etiquetador y validación de pipeline)

**Decisión: la página nueva va después de entrenar.** Para no romper la rúbrica ni las instrucciones del profesor, nada de esto cambia el modelo entregado ni gasta la prueba:

- **Página interactiva** servida por Python, con la cámara en vivo, el resultado (probabilidades, alerta de frustración, rechazo) y una sección con la información de las sesiones: fechas, perros, ensayos y recortes por clase, y las métricas de validación y de la prueba única. Predice con `comun/prediccion.py`, como la app actual.
- **Recorte automático con un localizador propio**, entrenado desde cero con las cajas de `recortes.csv` (`x`, `y`, `lado`) **solo de las sesiones de entrenamiento**. Se mide la coincidencia (IoU) con las cajas de referencia y cuánto cambia la exactitud con recorte automático contra manual. El recorte manual se queda como respaldo.
- **Video y premios automáticos**: no entran a la entrega; van como trabajo futuro en el reporte, con dos cautelas. El kappa de 0.05 sugiere que la red podría usar pistas del contexto (la mirada al plato) más que la emoción. Además, premiar al detectar frustración enseñaría esa conducta: lo sensato es premiar la calma y usar la frustración como aviso a la persona.

**Segundo etiquetador completado.** 150 recortes etiquetados a ciegas por una persona externa.

- Resultado: acuerdo 0.33 (33%), kappa de Cohen 0.05.
- Kappa prácticamente nulo: el segundo etiquetador no coincidió casi con la etiqueta original más allá del azar.
- Dificultad particular con frustración (22 de 86 correctamente identificadas) y anticipación (9 de 34).
- Se declara en el reporte como límite del etiquetado.

**Validación del pipeline con datos sintéticos.**

- `hacer_particion.py` con datos reales (`data/processed`): confirma que no se puede particionar con solo 2 fechas. Salida: *"Solo hay 2 fechas; hacen falta al menos 3."* (bloqueador esperado).
- `muestra_sintetica.py`: generó 1.080 recortes sintéticos en `data/sintetico`.
- Notebook `01_moka_emociones.ipynb` ejecutado completo con `MOKA_DATOS=data/sintetico MOKA_EPOCAS=2 MOKA_LODO=0 MOKA_PRUEBA=1`. Todas las 29 celdas corrieron sin errores. Salida en `/tmp/moka_prueba.ipynb`. El `prueba_usada.json` preexistente (22/11) se cargó en lugar de reejecutar la prueba, como exige la regla de un solo uso.
- Conclusión: el pipeline de punta a fondo funciona. Cuando haya 3 fechas reales, solo falta `hacer_particion.py` + notebook con `MOKA_PRUEBA=1`.

**Git:** 3 archivos sin commitear (`gui_sesion_grabacion.html`, `gui_sesion_un_perro.html`, `reports/reporte/main.pdf`). Último commit `7ddd947` (S02 completa).

## 2026-11-24 (S02: revisión de los videos, tiempos, cuadros y `ood_04`)

**Videos.** 10 videos en `data/raw/videos/` (5 perros, iPhone e iPad), todos de 1920 x 1080, SDR (bt709) y 29.97 cuadros por segundo. Se corrigieron los nombres en la hoja para que coincidan con los archivos (`Moka_Iphone 24 Nov.MOV`, `Moka_ipad 24 Nov.MOV`).

| Perro | Inicio (CDMX) | iPhone | iPad | Desfase iPad (audio) | Palmada | Neutral | Orden real |
|---|---|---|---|---|---|---|---|
| Moka | 17:40 | 252.2 s | 251.5 s | −1.77 s | 2.4 s | al inicio, 5 a 65 s | N A A A A A F F F |
| Ines | 17:32 | 305.8 s | 301.4 s | −2.07 s | 2.0 s | al final, 254 a 304 s (solo 50 s) | A A A A F F F F N |
| Miguel | 17:48 | 265.8 s | 264.9 s | +0.49 s | 1.2 s | al inicio, 5 a 65 s | N A A A A F F F F |
| Teo | 18:04 | 283.9 s | 280.6 s | −1.74 s | no se oye clara | al inicio, 3 a 63 s | N A A A A F F F F F |
| Patricio | 17:55 | 239.6 s | 238.3 s | +0.69 s | no al inicio | al final, 177.5 a 237.5 s | A F A F F F F N |

- **Desfases**: `sincronizar.py` los midió con dispersión de 0.00 s en 11 a 14 ventanas de 20 s y copió los 90 tiempos del iPhone al iPad. El neutral final de Ines y de Patricio se cortó en el iPad a 301.0 y 238.0 s porque ese video termina antes.
- **La regla de la palmada no se cumplió en dos perros.** El autor indicó que con palmada el neutral va al inicio y sin palmada, al final. En la imagen, Moka y Miguel sí cumplen; Ines tiene palmada y su neutral está al final (empieza con ensayos a los 6 s), y Teo no tiene palmada clara y su neutral está al inicio (nada se mueve hasta los 64 s). Se siguió lo que se ve en los videos.
- **Cómo se leyeron los tiempos.** Hojas de contacto del iPhone a 1 cuadro por segundo (y a 0.5 s con el iPad donde había duda) para ubicar cada ensayo, y luego se afinó con una señal de "mano en cuadro" (diferencia contra el fondo en la orilla izquierda e inferior de las dos cámaras, a 5 cuadros por segundo): `t0` es cuando la mano sale después de poner el premio y `t_mano`, cuando vuelve a entrar para bajar el plato. El plato se ve en las dos cámaras, así que esta vez `t0` se pudo leer en todos los ensayos (en S01 no).
- **La clase sale de la espera medida**, no de la tarjeta, porque el orden sorteado no se siguió. Anticipación: 19 ensayos, espera media de 5.8 s (2.4 a 7.4). Frustración: 21 ensayos, espera media de 15.5 s (11.8 a 17.6). No hay esperas ambiguas: ninguna cae entre 7.4 y 11.8 s. Por perro: Moka 5 A y 3 F, Ines 4 y 4, Miguel 4 y 4, Teo 4 y 5, Patricio 2 y 5.
- **El calentamiento no aparece en ningún video** (anotado en la hoja).

**Cambio en `registro_a_eventos.py`: la ventana se corta a la duración del protocolo.** La anticipación va de `t0` a `min(t_mano, t0 + 5)` y la frustración, de `t0 + 5` a `min(t_mano, t0 + 15)`. Así, una anticipación de 7 s no mete 2 s de espera "de más" (que ya podría ser frustración) y la frustración sigue siendo de 10 s aunque el plato bajara a los 17 s. En S01 cambian 3 ensayos (Moka anticipación 2, que duraba 6.1 s; Teo anticipación 4, 6.5 s; Miguel frustración 3, que terminaba a los 16.8 s): se regeneró su `eventos.csv` y se volvieron a extraer los cuadros. Los recortes de S01 que caen fuera de la nueva ventana salen al volver a correr `recortar_seguimiento.py`. S02 queda con 179 s de anticipación, 402 s de frustración y 579 s de neutral, sumando las dos cámaras.

**Cambio en `extraer_cuadros.py`: umbral de nitidez relativo a cada video.** Con el umbral fijo de 60, el iPad perdía 3 de cada 4 cuadros. No estaban movidos: la escena del iPad tiene más piso liso y su varianza del laplaciano típica es de 50 a 57 aunque esté enfocado. Ahora el umbral de cada video es el menor entre 60 y 0.6 veces su nitidez típica (mediana de 40 cuadros repartidos en el video). Resultado: S02 da **2306 cuadros** (iPhone 1141, iPad 1165) y S01 queda en 808 cuadros (821 antes, más los que recupera el umbral nuevo, menos los que quedan fuera por el corte de las 3 ventanas).

| S02 | Anticipación | Frustración | Neutral | Total |
|---|---|---|---|---|
| Ines | 55 | 127 | 199 | 381 |
| Miguel | 78 | 160 | 238 | 476 |
| Moka | 100 | 120 | 240 | 460 |
| Patricio | 40 | 192 | 240 | 472 |
| Teo | 79 | 198 | 240 | 517 |
| **Total** | **352** | **797** | **1157** | **2306** |

**¿Qué tal salió S02, comparado con S01?** Mucho mejor; es la primera sesión que sirve casi completa.

- *Lo que se corrigió:* las dos cámaras a ras de piso y a la altura de los ojos, así que el perro mira al plato y a la cámara al mismo tiempo y la cara sale de frente (sobre todo Moka, Miguel y Patricio). No aparece ninguna persona, solo la mano y el antebrazo. El plato y la mano se ven en las dos cámaras. Hay neutral en los 5 perros (en S01 no había). Las esperas se acercan al protocolo (5.8 y 15.5 s, contra unos 10 s en S01). Las cámaras no se movieron, salvo con Ines. La correa mantuvo a todos en el tapete.
- *Problema principal: el orden no fue intercalado.* Con Moka, Miguel, Teo e Ines se hicieron primero todas las anticipaciones y después todas las frustraciones; solo Patricio las alternó. Así, la frustración queda confundida con el final de la sesión (más saciedad o cansancio, ya sin el entusiasmo del principio), y el perro pudo aprender que "al final las esperas son largas". El total de ensayos también se movió (19 A y 21 F; la tarjeta pedía 25 y 15). Se declara en el reporte, y S03 debe seguir la tarjeta.
- *Ines, la más desordenada:* las dos cámaras se reacomodaron a los 132 s; en el primer ensayo la mano se quedó junto al plato; en varias esperas la mano descansa visible abajo a la izquierda (si cae dentro del recorte, ese cuadro se descarta); su neutral duró 50 s; y en la primera mitad el iPad apuntaba al piso y solo muestra la parte de arriba de su cabeza.
- *Detalles menores:* Teo pasa muchas esperas sentado de lado, de perfil hacia el plato. Patricio es negro y con la luz cálida de la tarde su cara sale oscura y con poco detalle. Los premios fueron trozos grandes (dos pedazos), no de media lenteja. En los videos de Patricio se ven premios de reserva sobre la caja roja, junto al plato. Y el plato queda a la vista durante el neutral (la hoja pedía que no).

**`ood_04`.** `~/Downloads/Foto de perro en pantalla.HEIC` (foto con celular de un iPad que muestra la foto de un Shih Tzu) se convirtió a `data/ood/ood_04.jpg`: 960 x 720 px, JPEG, sin metadatos (se revisó que no queden EXIF, GPS ni fecha). La barra superior de la app de Fotos mostraba la hora y el **nombre del lugar** de la foto, y abajo había una tira de miniaturas de la fototeca: las dos zonas se difuminaron antes de agregarla al repo. Respuesta esperada: rechazar. Con esto hay 10 de 10 entradas fuera de dominio.

### Recorte de S02 (24 de noviembre, noche)

Hecho por Claude a pedido del autor ("sí, recorta S02"), con el mismo método que S01 (`recortar_seguimiento.py`, sin ningún modelo entrenado), más dos cambios:

- **`recortar_seguimiento.py` acepta ventanas neutrales** (`n1` en `data/recorte_claves.json`).
- **Regla automática de "cara perdida"** (clave `"perdida": 0.35`, solo en los videos de S02; S01 no cambia). En S02 el seguimiento se iba al fondo (silla, cojín, piso) en las ventanas largas y en los perros oscuros, y la correlación del seguimiento no lo detectaba: seguía entre 0.7 y 0.9 porque la plantilla se va adaptando. Lo que sí separa los buenos de los perdidos es el histograma de color (H y S) del recorte comparado con el de la última caja puesta a mano: en los buenos, la distancia de Bhattacharyya casi siempre queda abajo de 0.30, y en los perdidos sube a más de 0.35. Si se pasa de 0.35, la cara se da por perdida hasta la siguiente caja.

**Cajas.** 137 cajas iniciales, leídas sobre una cuadrícula en pixeles: una al inicio de cada ventana de premio y una cada 20 cuadros (10 s) en los neutrales, con `null` donde no se veía la cara. Después, 38 cajas más para reanclar donde la cara volvía a verse tras perderse (cada 5 cuadros en frustración y cada 3 en anticipación, revisando 78 cuadros; en los demás no había cara). Luego se revisaron hojas con **todos los recortes conservados** de los 10 videos y se descartaron a mano 357 cuadros: de espaldas, la parte de arriba de la cabeza, de perfil marcado, movidos, el arnés o el fondo. En S01 se descartaron 2 cuadros nuevos sin cara (Patricio, iPad, anticipación 1) y se borraron 13 PNG viejos que quedaron fuera de las ventanas recortadas.

**Resultado de S02: 1056 recortes** (iPhone 491, iPad 565).

| S02 | Anticipación | Frustración | Neutral |
|---|---|---|---|
| Ines | 28 | 3 | 44 |
| Miguel | 67 | 106 | 103 |
| Moka | 74 | 116 | 84 |
| Patricio | 39 | 102 | 39 |
| Teo | 71 | 122 | 58 |
| **Total** | **279** | **449** | **328** |

- **Ines casi no aporta frustración (3 recortes).** Pasó las 4 esperas largas con la cabeza abajo, de perfil hacia la silla o de espaldas, y en la primera mitad el iPad solo muestra la parte de arriba de su cabeza.
- Los neutrales conservan menos de la mitad (328 de 1157 cuadros): en el minuto sin plato los perros caminan, olfatean el piso o se voltean.
- En el iPad de Moka, del cuadro 40 al 90 del neutral la cara queda pegada a la orilla de arriba del video y el recorte la muestra incompleta (ojos y hocico sí se ven); se conservaron.
- **Para el reporte:** el método de S02 es el de S01 más la regla del histograma. Se declara igual que en S01: las cajas las puso un modelo de lenguaje con visión (Claude), no una persona.

**Totales con las dos fechas: 1610 recortes** (396 de anticipación, 886 de frustración y 328 neutrales).

## 2026-11-23 (preparación de S02)

- **Hoja con dos cámaras.** `hoja_sesion.py` escribe ahora una fila por ensayo y por cámara (`--camaras`, por defecto `Iphone Ipad`), con los videos nombrados como en S01 (`Moka_Iphone_24 Nov.MOV`). El calentamiento o preentrenamiento va solo en la primera cámara. La tarjeta pide arrancar las dos cámaras antes de la palmada y explica los pasos al terminar. Se regeneró la hoja de S02 (`data/hojas/2026-11-24.csv`, 95 filas): el orden sorteado no cambia.
- **`scripts/sincronizar.py`** (nuevo). Mide el desfase entre las cámaras de cada sesión por correlación de la envolvente del audio, lo confirma en ventanas de 20 s y llena los tiempos de la cámara que quedó vacía. Si las ventanas no coinciden (dispersión mayor de 0.05 s), avisa y no copia. Probado con S01: se borraron los tiempos del iPad, el script recuperó los 5 desfases medidos a mano (−3.71, −2.59, +0.61, +1.53 y +1.99 s, con dispersión de 0.00 a 0.01 s) y los 66 tiempos, todos iguales menos el `t0` de Ines 1 en el iPad, que antes se había cortado a mano en −5 s.
- **`registro_a_eventos.py`** corta la ventana en 0 s si `t0` es negativo (premio puesto antes de empezar a grabar). `eventos.csv` de S01 quedó idéntico.
- **`extraer_cuadros.py`** usa ahora por defecto 2 cuadros por segundo y sin filtro de repetidos, lo que funcionó con S01.
- **`ood_07`**: Teo de espaldas, recortado de un cuadro del iPad de `S01_teo` (segundo 32.0). Ese cuadro no está en los recortes de entrenamiento: toda esa ventana se descartó porque no se veía la cara.
- **Correo al profesor**: enviado. Respondió que se puede usar la información para un caso de uso adicional, si da tiempo. Queda como extra opcional después de la entrega principal, igual que los datos de Haifa: no entra al modelo entregado.

## 2026-11-23 (recorte)

**Decisiones del autor.** Teo y Patricio cuentan como `S01`: son muy inquietos y el preentrenamiento por escalones no se pudo hacer con ellos. Las esperas de Ines fueron de unos 10 s en promedio, según quien grabó.

- **Ines.** Sus 6 ensayos sin clase pasan a frustración con `t0 = t_mano − 10` (inferido, anotado en `notas`). En el primero el plato ya estaba arriba al empezar el video, así que en el iPad la ventana se corta en 0 s. Con esto hay 33 ensayos, 66 ventanas y **821 cuadros** (Ines pasó de 20 a 136). Riesgo declarado: si alguna de esas esperas fue en realidad de 5 s, su ventana sería anticipación etiquetada como frustración.
- **¿Por qué está bien contar a Teo y Patricio?** La etiqueta sale del contexto del ensayo (espera corta o larga), no del preentrenamiento, y el contexto se dio igual. El preentrenamiento solo asegura que el perro entienda que el plato trae premio. Si no lo entendió, su "frustración" sería más débil y la clase más ruidosa, pero no al revés. Se declara en el reporte y el análisis de "un perro fuera" dirá si esos dos perros se comportan distinto.
- **Recorte de la cara, hecho por Claude a pedido del autor** (`scripts/recortar_seguimiento.py`, cajas en `data/recorte_claves.json`). Claude puso a mano una caja de la cabeza al inicio de cada una de las 66 ventanas (o en el primer cuadro con la cara visible), leyéndola sobre una cuadrícula en pixeles. Entre cajas, el script sigue el centro de la cara (ojos, nariz y barba) a 30 cuadros por segundo con correlación normalizada de plantillas, sin ningún modelo entrenado. Después Claude revisó hojas con todos los recortes de cada video. Donde el seguimiento se perdía, puso otra caja (96 cajas en total, contando las iniciales) o descartó el cuadro: cara de espaldas, hacia abajo, tapada por el plato o movida. Son dos rondas de revisión.
  - **Resultado:** de 821 cuadros quedan **563 recortes** y se descartan 258. Hay 120 de anticipación y 443 de frustración. Por perro: Ines 101, Miguel 160, Moka 111, Patricio 115 y Teo 76.
  - **Patricio tiene solo 4 de anticipación**: su único ensayo A se ve de espaldas en el iPhone.
  - **Para el reporte:** el modelo entregado no usa redes preentrenadas, pero las cajas de referencia las puso un modelo de lenguaje con visión (Claude) y no una persona. Hay que declararlo así en la sección de etiquetado. Si la rúbrica lo exige, el autor puede revisar las hojas o rehacer una muestra con `recortar.py` y medir el acuerdo.
  - **Calidad:** en una muestra al azar de 120 recortes, todos muestran la cara. Patricio (negro) sale oscuro y casi siempre con la cabeza baja. En algunos cuadros de Miguel (iPhone, frustración 2) la cara ocupa menos del recorte porque la escala del seguimiento se fue haciendo más grande.
  - `build_notebook.py` ahora describe este método cuando `recortes.csv` trae la columna `metodo`; el notebook se regeneró.
- **¿Dónde va el neutral?** En la hoja, cada perro tiene sorteado si el neutral va al inicio o al final (semilla por sesión), para que el orden no se confunda con el cansancio o la saciedad. Se generó la hoja de S02 para el 24 (`data/hojas/2026-11-24.csv` y `.md`): Ines, Miguel y Patricio empiezan con el neutral, y Moka y Teo terminan con él. En el neutral el plato no debe estar a la vista.

## 2026-11-23 (noche)

**Revisión de los 10 videos y llenado de la hoja.** Se revisaron los videos cuadro por cuadro con hojas de contacto (1 cuadro por segundo, y cada 0.5 s alrededor de cada ensayo) y con el movimiento en las orillas del cuadro, por donde entra la mano. La hoja `data/hojas/2026-11-23.csv` se reescribió con **lo que se ve en los videos**, no con el orden sorteado: ese orden no se siguió. Hay una fila por ensayo y por cámara (`video` = iPhone o iPad), con los tiempos de cada video.

- **Sincronización.** El iPad se alineó con el iPhone por correlación del audio: Ines −3.71 s, Moka −2.59 s, Miguel +0.61 s, Teo +1.53 s y Patricio +1.99 s (iPad = iPhone + desfase). El desfase sale igual, con diferencias de 0.01 s, en 7 u 8 ventanas de 20 s a lo largo de cada video. Los metadatos de hora de Ines tenían el signo al revés.
- **Qué cámara deja ver `t0`.** Para Moka, el iPhone muestra el plato levantado y la mano que pone el premio. Para Miguel, Teo y Patricio se ve en el iPad. Para Ines, el plato levantado solo sale en cuadro en el último ensayo. `t_mano` (la mano entra para bajar el plato) se ve en todos.
- **Clase según la espera medida** (`t_mano − t0`): 7.5 s o menos es anticipación; más, frustración. La columna `bajar_plato_s` guarda la espera medida.
- **Lo que pasó de verdad.** Ninguna sesión tuvo el neutral de 60 s ni un calentamiento aparte; cada video dura unos 3 minutos y tiene de 6 a 7 ensayos. Varias esperas fueron de **unos 10 s** (Moka 3, Ines 1, Teo 1 y Patricio 1), no de 15. Se cuentan como frustración con una ventana de 5 s (de t0 + 5 a t_mano) y `registro_a_eventos.py` lo avisa.

| Perro | Ensayos | Anticipación | Frustración | Sin clase | Esperas medidas (s) |
|---|---|---|---|---|---|
| Ines | 7 | 0 | 1 | 6 | ?, ?, ?, ?, ?, ?, 9.9 |
| Moka | 7 | 2 | 5 | 0 | 4.7, 6.1, 13.0, 10.0, 10.0, 13.9, 10.0 |
| Miguel | 6 | 3 | 3 | 0 | 4.5, 5.0, 13.0, 13.7, 4.3, 16.8 |
| Teo | 7 | 4 | 3 | 0 | 4.3, 9.5, 4.5, 14.0, 4.5, 13.0, 6.5 |
| Patricio | 6 | 1 | 5 | 0 | 4.2, 13.7, 10.5, 13.2, 13.1, 14.8 |

- **Sin clase (6 de Ines).** No se ve cuándo se puso el premio en ninguna de las dos cámaras. Quedan con `bloque = sin_clase`, `t_mano` lleno y `valido = 0`. Se probó detectar en el audio el golpe del premio en el plato, pero hay demasiados sonidos parecidos (uñas, placa del arnés) para decidir.
- **`t0` inferidos.** En Patricio (ensayos 2 a 6), `t0` es el momento en que el plato se acomoda en el banco: solo se ve su orilla. En Teo, el ensayo 4 se infirió porque el plato vuelve al banco y después no entra otra mano. Están anotados en `notas`. El error de cada tiempo es de ±0.5 s.
- **Teo** se movió mucho (sale de cuadro y se pone de lado): se perderán muchos cuadros al recortar. **Patricio** no hizo el preentrenamiento por escalones; Teo lo había reprobado en P01. Se registraron como `S01` y queda por decidir (pendiente 4).
- **Resultado.** `registro_a_eventos.py` dio 54 ventanas válidas (27 ensayos por 2 cámaras) en `data/eventos.csv`. `extraer_cuadros.py --fps 2 --hamming-min 0` dio **705 cuadros**: 511 de frustración y 194 de anticipación; por perro, Ines 20, Miguel 173, Moka 172, Patricio 174 y Teo 166.
- **Cambio en `extraer_cuadros.py`.** El nombre del cuadro y el manifiesto llevan ahora la cámara (`S01_moka_iphone_frustracion_03_0058.40.jpg` y la columna `video`), para que los cuadros del iPad no pisen a los del iPhone.
- **Filtro de repetidos.** Con los valores por defecto (3 cuadros por segundo, Hamming ≥ 6) solo quedaban 108 cuadros: el hash compara la escena completa, y con la cámara fija la escena casi no cambia aunque el perro mueva la cara (entre 85 y 95 % se marcaban como repetidos). Ningún cuadro se descartó por borroso. Se extrajo sin ese filtro y a 2 cuadros por segundo. Los cuadros del mismo ensayo se parecen entre sí, pero la partición por sesión impide que pasen de entrenamiento a prueba.
- **Lo que no se pudo hacer.** El recorte de la cara es manual por regla, y entrenar ahora no tendría sentido: falta la clase neutral y hay una sola fecha, así que no se puede armar la partición temporal.
- La hoja original con el orden sorteado se conservó en la tarjeta `data/hojas/2026-11-23.md`, como plan del día.

## 2026-11-23 (tarde)

**Grabación con dos cámaras.** Se grabaron los 5 perros, cada uno con el iPhone y el iPad a la vez y desde dos ángulos distintos. Los 10 videos ya están en `data/raw/videos/`. Las horas salen de los metadatos (CDMX) y las duraciones, de ffprobe:

| Perro | Inicio | iPhone | iPad | Hoja |
|---|---|---|---|---|
| Ines | 16:29 | `Ines_Iphone_23 Nov.MOV` (190.6 s) | `Ines_Ipad_23 Nov.MOV` (184.2 s) | `S01_ines` |
| Moka | 16:40 | `Moka_Iphone_23 Nov.MOV` (175.8 s) | `Moka_Ipad_23 Nov.MOV` (172.0 s) | `S01_moka` |
| Miguel | 16:57 | `Miguel_Iphone_23 Nov.MOV` (171.4 s) | `Miguel_Ipad_23 Nov.MOV` (171.2 s) | falta |
| Teo | 17:05 | `Teo_Iphone_23 Nov.MOV` (170.2 s) | `Teo_Ipad_23 Nov.MOV` (171.4 s) | falta |
| Patricio | 17:10 | `Patricio_Iphone_23 Nov.MOV` (171.5 s) | `Patricio_Ipad_23 Nov.MOV` (172.1 s) | falta |

- Montaje verificado en los archivos: los 10 videos son horizontales (1920 x 1080), SDR (bt709, sin HDR), HEVC a 29.97 cuadros por segundo y con audio, así que la palmada sirve para sincronizar. En P01 los videos eran verticales.
- Las dos cámaras no arrancaron a la vez: hay de 1 a 4 s de diferencia según los metadatos. Para el iPad no se puede copiar `t0` del iPhone; hay que medir el desfase con la palmada de cada video.
- La hoja del día se armó solo para Ines y Moka (`S01_ines`, `S01_moka`, con el iPhone como video principal y el iPad anotado como respaldo). A Ines y a Moka les tocó el mismo orden (N, A, A, F, A, F, A, A, F). No es un error: el sorteo usa la semilla de cada sesión, y con esas reglas solo hay 20 órdenes posibles, así que coincidir tiene una probabilidad de 1 en 20.
- Duración por revisar: cada video dura unos 3 minutos. Una sesión S completa (calentamiento, 60 s de neutral, 5 A y 3 F con sus pausas) debería durar unos 5 minutos. Hay que confirmar en el video qué ensayos se alcanzaron a hacer y marcar `valido = 0` en los que falten.
- **Decisión pendiente sobre el iPad.** El segundo ángulo muestra la misma reacción vista desde otro lado: da variedad de pose, pero no es una observación independiente. Si entra, (1) va en la misma sesión que el iPhone, para que la partición temporal no las separe; (2) el conteo de "ensayos" del reporte no se duplica; (3) el segundo etiquetador y el kappa se calculan con un solo ángulo. Además, `extraer_cuadros.py` nombra los cuadros sin el video (`sesion_bloque_ensayo_t.jpg`) y los del iPad podrían sobrescribir los del iPhone: hay que agregar el ángulo al nombre antes de usarlo.

## 2026-11-22 (noche)

- Primer commit (`4f66668`) y push a `edgarcoroneln/moka-project`. Se graba el 23 de noviembre.
- Correo a la Dra. Zamansky (Haifa) enviado el 22 de noviembre de 2026, solicitando acceso a los videos del artículo de 2022 para un experimento de generalización. Falta anotar la fecha de respuesta y enviar el correo al profesor por DM.

## 2026-11-22 (tarde)

- tectonic instalado (`brew install tectonic`); `reports/reporte/main.tex` compila y genera `main.pdf` (warning menor de página, sin bloqueo).
- Redactadas las secciones del reporte que no dependen de datos: caso y costo de cada error (falso negativo = 3, falso positivo = 1), decisiones y alternativas descartadas (recorte manual, CNN propia desde cero, MobileNet solo como comparación, temperatura contra isotónica), y bienestar animal/límites/cuándo no usar la app. Pendientes con datos: datos y etiquetado, evaluación, análisis de errores y fuera de dominio.
- Tabla de estado: reporte pasa de "esqueleto con comentarios" a "secciones escritas sin datos".
- **Prueba sintética de punta a punta: pasa.** 1,080 recortes de 30 sesiones; el notebook corre completo en 54 s (entrenamiento de 0.2 min con 2 épocas en MPS): partición, baselines, entrenamiento, temperatura e isotónica, ablaciones, sello y corrida única de prueba, 20 errores exportados y las 8 entradas fuera de dominio. Las métricas no significan nada con datos sintéticos.
- `scripts/muestra_sintetica.py` usaba "Inés"; se cambió a "Ines", como en `data/perros.csv`.
- Las filas de P01 sin tiempos no rompen `registro_a_eventos.py`: solo avisa "sin tiempos todavía".

## 2026-11-22

**Piloto P01.** Se grabaron Moka, Miguel, Teo e Inés (Inés en lugar de Patricio). Solo hubo preentrenamiento: ningún perro hizo los 8 ensayos ni el neutral, así que `t0` y `t_mano` quedaron vacíos en `data/hojas/2026-11-22.csv` y las filas de ensayos de P01 no corresponden a nada grabado. Moka, Miguel e Inés pasaron; Teo no (se distrajo, salió de cuadro, se echó a rodar). Observaciones útiles para el reporte:

- Miguel se lamió el hocico en las esperas largas. Bremhorst (2019) reporta el lamido de hocico entre las acciones más frecuentes en frustración.
- A Miguel y a Inés el pelo les tapa los ojos; Inés tiene la cara negra y con HDR casi no se le ven. Necesitan moño, igual en todas las sesiones.

**Montaje no válido en P01**: celular en la mano y vertical, cámara arriba (el perro miraba a la persona), sin correa, plato en el piso, HDR encendido, sin palmada. El usuario reporta que ya lo corrigió: plato en banco, cámara fija, tapete y arnés con correa corta.

**Decisiones.**

- Protocolo cerrado: premio a los 5 s (igual que el original), 10 s de frustración (de t0 + 5 a t0 + 15), persona detrás de un cartón y en silencio, orden sorteado sin dos frustraciones seguidas, preentrenamiento por escalones.
- La correa **no se suelta** durante la sesión. Su largo se ajusta una vez por perro: el plato baja en una marca de cinta dentro de su alcance y el banco queda de 30 a 40 cm fuera de él. Se anota el largo de cada perro.
- Se corrigió en `docs/contexto_investigacion.md` la tabla de ajustes, que aún decía 3 s y describía el montaje viejo.
- Datos externos: no se usan para entrenar el modelo entregado. Solo para entradas fuera de dominio y, si Haifa comparte sus videos a tiempo, para un experimento de generalización como comparación.

**Entradas fuera de dominio.** Se revisó la licencia de "Dog Emotions Prediction" (Kaggle): dice CC0, pero sus fotos vienen de Flickr con la licencia de cada autor, así que no se redistribuyen. En su lugar se tomaron 8 fotos de Wikimedia Commons con licencia verificada por archivo (CC0, dominio público, CC BY 4.0 y CC BY-SA 4.0), reducidas a 960 px y sin metadatos. `.gitignore` ahora deja subir `data/ood/ood_*.jpg`, `ood.csv` y `fuentes.md`. El repo de GitHub `moka-project` se creó privado.

**Material.** Guía animada para las sesiones (correa, una repetición, preentrenamiento, neutral, señales de alto): https://claude.ai/code/artifact/474a4d5a-aa85-4d56-a1d3-5e7f9f158dd6

## 2026-11-21

Se armó el repo: estructura con uv, scripts de extracción, recorte manual, partición temporal por sesión, segundo etiquetador, muestra sintética y generador del notebook; arquitectura `MokaCNN`; predicción compartida entre notebook y app; app Gradio; esqueleto del reporte con `anahuac.sty`; contexto de investigación.
