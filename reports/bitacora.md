# Bitácora de Moka

Registro corto de avances y decisiones, para retomar sin revisar todo el repo. La entrada más reciente va arriba. Cada sesión de trabajo agrega una entrada: qué se hizo, qué se decidió y qué sigue. Sirve también como fuente para el reporte (`reports/reporte/main.tex`): quién etiquetó, cuánto tomó, qué cambió en el protocolo y por qué.

Entrega: **lunes 30 de noviembre de 2026, 23:59 (CDMX)**.

## Estado actual

| Parte | Estado |
|---|---|
| Código (scripts, modelo, predicción, app, generador del notebook) | Escrito y probado de punta a punta con datos sintéticos (22 de noviembre) |
| Protocolo (`docs/protocolo.md`) | Cerrado el 22 de noviembre |
| Montaje | Bien desde S02 (24 de noviembre): las dos cámaras a ras de piso y a la altura de los ojos, el plato a la vista en las dos, sin personas en cuadro (solo la mano), 1920 x 1080, SDR, 29.97 cuadros por segundo. Falta seguir el orden de la tarjeta (ver entrada del 24) |
| Datos reales (`data/eventos.csv`, `data/processed/recortes.csv`) | **Dos fechas, 1610 recortes de cara.** S01 (23 de noviembre): 33 ensayos, 66 ventanas, 808 cuadros y **554 recortes** (117 de anticipación y 437 de frustración), sin neutral. S02 (24 de noviembre): 40 ensayos y 5 neutros, 90 ventanas, 2306 cuadros y **1056 recortes** (279 de anticipación, 449 de frustración y 328 neutrales). Total: 396 A, 886 F y 328 N. Faltan **al menos dos fechas más** (S03 y S04) para poder hacer la partición |
| Piloto P01 (22 de noviembre) | Solo preentrenamiento, montaje no válido; no entra a los datos |
| Segundo etiquetador y kappa | Pendiente |
| Entrenamiento, calibración, prueba única | Pendiente |
| Entradas fuera de dominio (10) | **10 de 10** en `data/ood/` y en `data/ood/ood.csv`: 8 de Wikimedia Commons, `ood_04` (foto de un Shih Tzu en la pantalla de un iPad, tomada por el autor el 24) y `ood_07` (Teo de espaldas, de un video de S01). Créditos en `data/ood/fuentes.md` |
| Reporte PDF | Secciones escritas que no dependen de datos (caso/costo, decisiones, bienestar/límites). Pendientes con datos: etiquetado, evaluación, errores, fuera de dominio. Compila con tectonic. |
| Correos a Haifa (Zamansky) y al profesor | Correo a Zamansky enviado el 22 de noviembre de 2026, sin respuesta registrada. Correo al profesor enviado: respondió que se puede usar la información para un caso de uso adicional, si da tiempo. |
| Git | `edgarcoroneln/moka-project` (privado), primer commit `4f66668` |

## Pendientes, en orden

1. **S03 y S04, en dos días distintos (el autor confirmó el 24 que faltan al menos dos días más de sesiones).** Con 4 fechas la partición queda: S01 y S02 entrenamiento, S03 validación y S04 prueba. Cambios para S03: el ayudante lee el orden de la tarjeta en voz alta antes de cada ensayo y lo va tachando (que sea intercalado); calentamiento grabado; las dos cámaras no se tocan en todo el perro; la mano sale del cuadro después de poner el premio; el neutral de 60 s completos y con el plato tapado o fuera de la vista; los premios de reserva fuera del cuadro. Para Ines, que pasa las esperas con la cabeza abajo o de perfil, el plato un poco más arriba y más cerca de la cámara.
2. Después de cada sesión: tiempos, `sincronizar.py`, `registro_a_eventos.py`, `extraer_cuadros.py`, cajas en `data/recorte_claves.json` (con `"perdida": 0.35`) y `recortar_seguimiento.py`, como en la entrada del 24.
3. `hacer_particion.py` cuando haya 3 fechas o más.
4. Segundo etiquetador (150 recortes a ciegas), entrenamiento, corrida única de prueba y reporte. En el reporte, declarar cómo se hizo el recorte (entrada del 23, recorte), que en S02 el orden no fue intercalado y el corte de las ventanas a 5 s y 15 s (entrada del 24).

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
