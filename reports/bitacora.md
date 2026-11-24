# Bitácora de Moka

Registro corto de avances y decisiones, para retomar sin revisar todo el repo. La entrada más reciente va arriba. Cada sesión de trabajo agrega una entrada: qué se hizo, qué se decidió y qué sigue. Sirve también como fuente para el reporte (`reports/reporte/main.tex`): quién etiquetó, cuánto tomó, qué cambió en el protocolo y por qué.

Entrega: **lunes 30 de noviembre de 2026, 23:59 (CDMX)**.

## Estado actual

| Parte | Estado |
|---|---|
| Código (scripts, modelo, predicción, app, generador del notebook) | Escrito y probado de punta a punta con datos sintéticos (22 de noviembre) |
| Protocolo (`docs/protocolo.md`) | Cerrado el 22 de noviembre |
| Montaje | Corregido el 22 de noviembre y probado grabando el 23: los 10 videos son horizontales (1920 x 1080), SDR (sin HDR) y a 29.97 cuadros por segundo |
| Datos reales (`data/eventos.csv`) | S01 (23 de noviembre, 5 perros, iPhone e iPad): 33 ensayos, que dan 66 ventanas (una por cámara), 821 cuadros y **563 recortes de cara** en `data/processed/recortes.csv` (120 de anticipación y 443 de frustración). **Sin neutral** y una sola fecha. S02 se graba el 24 con la hoja `data/hojas/2026-11-24.md` |
| Piloto P01 (22 de noviembre) | Solo preentrenamiento, montaje no válido; no entra a los datos |
| Segundo etiquetador y kappa | Pendiente |
| Entrenamiento, calibración, prueba única | Pendiente |
| Entradas fuera de dominio (10) | 9 de 10 en `data/ood/` y en `data/ood/ood.csv`: 8 de Wikimedia Commons y `ood_07` (Teo de espaldas, de un video de S01). Créditos en `data/ood/fuentes.md`. Falta `ood_04` (foto de una pantalla que muestra un perro): la toma el autor |
| Reporte PDF | Secciones escritas que no dependen de datos (caso/costo, decisiones, bienestar/límites). Pendientes con datos: etiquetado, evaluación, errores, fuera de dominio. Compila con tectonic. |
| Correos a Haifa (Zamansky) y al profesor | Correo a Zamansky enviado el 22 de noviembre de 2026, sin respuesta registrada. Correo al profesor enviado: respondió que se puede usar la información para un caso de uso adicional, si da tiempo. |
| Git | `edgarcoroneln/moka-project` (privado), primer commit `4f66668` |

## Pendientes, en orden

1. **S02 el 24 de noviembre** con `data/hojas/2026-11-24.md`: el neutral de 60 s (al inicio o al final según el sorteo de cada perro), esperas de 5 s y de 15 s con cronómetro (no de 10 s), el plato levantado dentro del cuadro de al menos una cámara, y la palmada con las dos cámaras ya grabando. Después: llenar los tiempos de una cámara, `sincronizar.py`, `registro_a_eventos.py`, `extraer_cuadros.py`, poner las cajas en `data/recorte_claves.json` y correr `recortar_seguimiento.py`.
2. Sesiones S03 en adelante, en fechas distintas. La partición temporal necesita al menos 3 fechas para tener entrenamiento, validación y prueba.
3. Tomar `ood_04`: con el celular, una foto de la pantalla de la computadora o la tele mientras muestra la foto de un perro (que se note que es una pantalla). Guardarla como `data/ood/ood_04.jpg` y agregarla a `data/ood/ood.csv`.
4. Segundo etiquetador (150 recortes a ciegas), entrenamiento, corrida única de prueba y reporte. En el reporte, declarar cómo se hizo el recorte (entrada del 23, recorte).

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
