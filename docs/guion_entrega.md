# Guion del video y pasos del reporte

Entrega: lunes 30 de noviembre de 2026, 23:59 (CDMX). Dos entregables: **video de 3 a 5 minutos** y **PDF de 6 a 8 páginas**. Este documento sigue la rúbrica de la Práctica 1 punto por punto.

## Cómo se graba: una sola toma en la Mac, con el iPhone en una ventana

Se graba la pantalla de la Mac de principio a fin. El tramo del celular se ve **en vivo dentro de una ventana de la Mac**, así que no hay cortes ni hay que unir dos videos.

- **Con cable (recomendado, el más estable).** Conecta el iPhone por USB, desbloquéalo y acepta «Confiar en esta computadora». En la Mac abre QuickTime Player → Archivo → Nueva grabación de película → en la flecha junto al botón rojo elige tu **iPhone** como cámara. La ventana muestra la pantalla del iPhone en tiempo real (no presiones el botón rojo de QuickTime; solo es el espejo).
- **Sin cable.** En el iPhone: Centro de control → Duplicar pantalla → tu Mac (la Mac debe tener activado el receptor AirPlay en Ajustes del Sistema → General → AirDrop y Handoff). Puede tener algo de retraso.
- **No uses «Duplicación del iPhone» (iPhone Mirroring)** de macOS: bloquea el iPhone y no deja usar su cámara (aparece el aviso «iPhone camera is not available from Mac»). Ciérrala antes de abrir QuickTime.
- **Elige la pantalla, no la cámara.** Con cable, el iPhone sale dos veces en la lista de QuickTime: con su nombre solo (por ejemplo «iPhone de Edgar»), que es **la pantalla**, y con la palabra «Cámara» o «Camera», que es la cámara usada como webcam (Continuity Camera). Si la ventana muestra lo que ve la cámara, en horizontal, elegiste la cámara: cambia a la opción con el nombre solo. Debe verse la pantalla de inicio del iPhone, en vertical. Para que no se confunda, en el iPhone apaga Ajustes → General → AirPlay y Continuidad → Cámara de Continuidad.
- **Si el iPhone no aparece en la lista de QuickTime:** cierra la Duplicación del iPhone, desbloquea el teléfono, acepta «Confiar en esta computadora», usa un cable que transmita datos (no solo de carga) y vuelve a abrir QuickTime.
- **Acomodo de pantalla:** Safari con la app a la izquierda y la ventana de QuickTime (el iPhone) a la derecha, del tamaño de la ventana de la Duplicación. El iPhone lo tienes en la mano, desbloqueado, con Safari en `http://<IP de la Mac>:7860` (no en `localhost`, que en el celular apunta al propio teléfono).

La grabación de la Mac: `Cmd + Shift + 5` → «Grabar pantalla completa» → Opciones → Micrófono: el de la Mac (o el del iPhone si lo usas como micrófono). Pon la ventana del iPhone a un lado del navegador para que se vean las dos.

**Plan B, si el espejo falla:** dos grabaciones (la de la Mac y la del iPhone con Centro de control → Grabación de pantalla, manteniendo presionado para encender el micrófono) unidas en orden, sin quitar nada. Di en voz alta «ahora cambio al celular» y «regreso a la computadora», para que se note que no hay cortes que oculten un fallo.

## Antes de grabar (20 minutos)

1. **Arranca la app** en la Mac:
   ```bash
   GRADIO_SERVER_NAME=0.0.0.0 uv run python app/app.py
   ```
   La copia https (puerto 7861) ya no hace falta: el iPhone usa su cámara nativa por http.
2. **Mismo Wi-Fi** en la Mac y el iPhone. Revisa la dirección de la Mac (hoy es `192.168.1.174`; puede cambiar si reinicias el módem):
   ```bash
   ipconfig getifaddr en0
   ```
3. **En la Mac:** abre `http://localhost:7860` en Safari o Chrome, en la pestaña «Analizador», con la página arriba. La foto de dos perros ya está entre los ejemplos de la app.
4. **En el iPhone:** abre Safari en `http://<dirección>:7860` (por ejemplo `http://192.168.1.174:7860`). Ponlo **vertical**, con el brillo alto, en No molestar y con el bloqueo automático en «Nunca» (Ajustes → Pantalla y brillo) para que no se apague a la mitad.
5. **Prueba el flujo del iPhone una vez completo:** «Usar cámara» → se abre la cámara del iPhone → foto → «Usar foto» → la foto aparece en el editor → toca la cara → «Analizar» → la tarjeta aparece. Si sale «Seleccionar foto» en lugar de la cámara, elige «Tomar foto».
6. **Prepara el espejo** (QuickTime o AirPlay) y acomoda las dos ventanas. Haz una grabación de prueba de 10 segundos y revisa que se oiga tu voz y se lea la tarjeta.
7. **Prepara el caso nuevo:** un perro tranquilo, buena luz de frente, el iPhone a la altura de su cara. Ayuda tener a otra persona que sostenga al perro o el premio. Prueba también la foto oscura: iPhone boca abajo sobre la mesa y botón de subir volumen; debe salir «Rechazada». Opcional y más fuerte: un premio en la mano fuera de su alcance unos segundos (contexto de anticipación) y **luego dáselo**, como en el protocolo.
8. **Privacidad:** que no salgan personas ni datos de la casa más allá del fondo; notificaciones apagadas en los dos equipos.

## Lo que la rúbrica pide ver en el video

| Pide | Dónde se ve en el video |
|---|---|
| Un caso **que no se usó durante el desarrollo** | 1:35 · Una foto nueva tomada en ese momento con la cámara del iPhone. Los ejemplos de la app son de validación: **no cuentan como caso nuevo**. |
| Clase, probabilidad y umbral **en pantalla** | 0:30 (ejemplo precargado) y 1:35 (caso nuevo): la tarjeta muestra la clase más probable, P(frustración) con la marca del umbral 0.23, la confianza y los ms. |
| Responde **en segundos** | Se lee el tiempo en ms en la tarjeta (unos 15 ms). |
| Un caso **fuera de dominio** sin caerse | 2:40 · Ejemplo «Dos perros»: «Rechazada». |
| Un caso difícil donde **se equivoque o rechace** | 2:25 · Foto oscura: «Rechazada». Y el ejemplo precargado: contexto de frustración, pero la clase más probable es neutral. |
| Métricas, comparación y análisis de errores | 3:05 · Pestaña «Resultados del modelo»: Prueba única, Aprendizaje en 3D y Qué mira la red. |
| **Sin cortes** que oculten el fallo | Una sola toma; si algo falla, se comenta y se sigue. |
| La app **es usable por otra persona** | El iPhone usa la app por la red, como lo haría cualquier persona con el enlace. |

## Qué va a aparecer en cada ejemplo

Para que nada te tome por sorpresa (calculado con el modelo entregado):

| Ejemplo de la app (botón «Cargar ejemplo») | Tarjeta que aparece |
|---|---|
| **Moka**, contexto: frustración | Clase más probable **Neutral**, insignia **Atender**, P(frustración) **23 %** (justo en el umbral), confianza 0.42 |
| Miguel, contexto: anticipación | Neutral, Atender, 31 % |
| Inés, contexto: neutral | Neutral, Atender, 29 % |
| **Dos perros**, fuera de dominio | **Rechazada**: «No reconozco con confianza la cara de un perro». Motivo: confianza 0.37 menor al umbral de rechazo 0.39 |
| Foto con la lente tapada (iPhone) | **Rechazada**: «Entrada rechazada». Motivo: la imagen es demasiado oscura |

Los tres ejemplos de perros dicen neutral: es el mismo comportamiento de la prueba, y conviene decirlo.

## Cómo leer el guion

Cada tramo es una lista de pasos. En cada paso, **Haz** es lo que mueves o señalas, **Se ve** es lo que debe quedar en pantalla y **Di** es lo que dices mientras tanto (con tus palabras). Señala con el puntero del mouse lo que nombras: el video se entiende sin sonido si el puntero acompaña a la voz.

**Las pausas (⏸) van en las partes prácticas:** bajar la página, cargar un ejemplo, mostrar el recorte, cambiar de pestaña o usar el iPhone. El ritmo es siempre el mismo:

1. Lee el **Haz** en el guion.
2. Mira la pantalla, haz el movimiento y **espera en silencio** los segundos marcados, hasta que la pantalla quede quieta con lo que dice «Espera a que se vea».
3. Regresa al guion y di el **Di**, señalando con el puntero.

Un silencio de 1 a 2 segundos se ve natural en un video; lo que se nota es hablar mientras buscas un botón. En los pasos donde solo explicas no hay pausa. Los tiempos de cada tramo ya incluyen las pausas.

**Dónde tener el guion:** en el iPad o impreso, a un lado de la pantalla, para que no salga en la grabación. La [infografía](https://claude.ai/artifact/6Gnnpv4kaJtpNPp4fC3gDV) en el iPad sirve de apuntador: con «Ensayar» resalta el paso que toca.

**Lo que va entre corchetes no se dice tal cual.** Es un hueco que llenas con lo que muestra la tarjeta en ese momento. Por ejemplo, «La emoción más probable es [la que aparece en grande]» se dice «La emoción más probable es neutral».

### Palabras que verás en la app

| En la app | Quiere decir |
|---|---|
| Clase más probable | La emoción a la que el modelo le da más probabilidad. |
| Umbral (0.23) | El límite: si la probabilidad de frustración llega a 23 %, la app dice «Atender». |
| Confianza | La probabilidad de la emoción más probable; si es muy baja, la app no responde. |
| Rechazada | La app no da emoción porque la foto no sirve (muy oscura, muy chica o el modelo no está seguro). |
| ms | Milésimas de segundo: lo que tardó en responder. |
| Validación (S03) | Fotos de un día que se usaron para ajustar el modelo, no para enseñarle. Los ejemplos de la app salen de ahí. |
| Red convolucional propia | Una red neuronal para imágenes diseñada y entrenada por mí desde cero, sin partir de un modelo ya entrenado por otros. |
| Prueba (S04) | El examen final: fotos de otro día que el modelo nunca vio, evaluadas una sola vez. |
| Regla tonta de brillo | Una comparación a propósito simple: decide solo por qué tan clara u oscura es la foto. Sirve para ver si el modelo aprendió algo más que la luz. |
| Fuera de dominio | Algo que no es la cara de uno de mis perros (un gato, dos perros, un dibujo). |
| Haifa y Lincoln | Las universidades (Israel e Inglaterra) que publicaron el experimento del premio a los 5 o 15 segundos. No hace falta nombrarlas en el video. |

**Antes de presionar Grabar:** en la Mac, recarga la página (`Cmd + R`) para que no haya foto cargada, deja abierta la pestaña «Analizador» con la página hasta arriba, y en el iPhone deja Safari en la app, también arriba.

## Guion (meta: 4:30, con las pausas incluidas)

### 0:00 a 0:30 · Qué es y qué responde · Mac


1. **Haz:** Empieza con la página arriba, sin tocar nada.  
   **Se ve:** El título «¿Cómo se siente tu Shih Tzu?».  
   **Di:** «Esta app se llama Moka: una red convolucional propia, que programé y entrené desde cero con fotos de mis cinco Shih Tzu.»

2. **Haz:** Pasa el puntero por las tres etiquetas de color: anticipación, frustración, neutral.  
   **⏸ Pausa de 1 s, en silencio.** Deja el puntero quieto sobre lo que señalas.  
   **Di:** «Mira la cara del perro y estima si muestra anticipación, frustración o neutral.»

3. **Haz:** Baja hasta «Probar con ejemplos reales».  
   **⏸ Pausa de 2 s, en silencio.** Espera a que se vea: las cuatro tarjetas: Miguel, Moka, Inés y Dos perros.  
   **Di:** «Responde una pregunta: ¿mi perro está frustrado y conviene atenderlo? Estos cuatro ejemplos no los usó para aprender.»
### 0:30 a 1:15 · Ejemplo precargado · Mac


1. **Haz:** Clic en «Cargar ejemplo» debajo de Moka (contexto: frustración). La página baja sola.  
   **⏸ Pausa de 2 s, en silencio.** Espera a que se vea: la foto de Moka, el recuadro y la tarjeta de resultado.  
   **Di:** «Cargo a Moka esperando un premio que tardaba en llegar: frustración.»

2. **Haz:** Señala «Recorte que ve el modelo».  
   **⏸ Pausa de 1 s, en silencio.** Deja el puntero quieto sobre lo que señalas.  
   **Di:** «Este recorte de la cara es lo único que ve el modelo.»

3. **Haz:** Señala «Clase más probable: Neutral» y luego la insignia «Atender».  
   **⏸ Pausa de 1 s, en silencio.** Deja el puntero quieto sobre lo que señalas.  
   **Di:** «La emoción más probable es neutral, y aun así la app dice «Atender». ¿Por qué?»

4. **Haz:** Señala la barra de «Probabilidad de frustración», el 23 % y la marca negra del umbral.  
   **⏸ Pausa de 1 s, en silencio.** Deja el puntero quieto sobre lo que señalas.  
   **Di:** «Porque no atender a un perro frustrado es tres veces peor que una falsa alarma. Por eso avisa en cuanto la probabilidad de frustración llega a 23 por ciento: esta marca es el umbral. Aquí está justo en 23.»

5. **Haz:** Señala «confianza 0.42 · 14 ms» y las tres barras por clase.  
   **⏸ Pausa de 1 s, en silencio.** Deja el puntero quieto sobre lo que señalas.  
   **Di:** «Respondió en 15 milésimas de segundo, y las tres barras se parecen: no está seguro.»
### 1:15 a 1:35 · Los datos · Mac


1. **Haz:** Baja hasta la franja de tres tarjetas y señala «01 · Datos propios».  
   **⏸ Pausa de 2 s, en silencio.** Espera a que se vea: la franja: 01 · Datos propios, 02 · CNN desde cero, 03 · Uso orientativo.  
   **Di:** «¿Cómo sé qué emoción tiene cada foto? Repetí un experimento publicado: le doy al perro un premio a los 5 segundos, anticipación, o a los 15, frustración. Junté 4198 fotos en cuatro días; el último lo guardé como prueba, y la prueba la corrí una sola vez.»
### 1:35 a 2:25 · Caso nuevo en el iPhone · iPhone


1. **Haz:** Suelta el mouse y toma el iPhone.  
   **⏸ Pausa de 1 s, en silencio.** Espera a que se vea: la pantalla del iPhone en la ventana de QuickTime.  
   **Di:** «Ahora la uso como cualquier persona: desde el celular. La app corre en mi computadora y el iPhone la abre por la red.»

2. **Haz:** Toca «Usar cámara», apunta al perro de frente, toma la foto y toca «Usar foto». Hazlo en silencio, sin prisa.  
   **⏸ Pausa de 5 s, en silencio.** Espera a que se vea: la foto en «Fotografía analizada».  
   **Di:** «Esta foto la acabo de tomar; el modelo nunca la vio.»

3. **Haz:** Toca la cara del perro; si hace falta, baja «Tamaño del recuadro».  
   **⏸ Pausa de 2 s, en silencio.** Espera a que se vea: el recuadro sobre la cara y el «Recorte que ve el modelo».  
   **Di:** «Toco la cara para centrar el recuadro.»

4. **Haz:** Baja y toca «Analizar».  
   **⏸ Pausa de 2 s, en silencio.** Espera a que se vea: la tarjeta de resultado, debajo de la foto.  
   **Di:** «La emoción más probable es [la que aparece en grande]. La probabilidad de frustración es [el porcentaje grande] por ciento. Como está [arriba o abajo] de la marca de 23, la app dice [«Atender» o «Sin alerta»]. Respondió en [el número antes de «ms»] milésimas de segundo.»

Si no coincide con lo que esperabas, di: «Aquí se equivoca: esperaba [esta emoción] porque [lo que estaba pasando]». No cortes.
### 2:25 a 2:40 · Foto oscura · iPhone


1. **Haz:** Sube a la foto, toca «Usar cámara», pon el iPhone boca abajo sobre la mesa, toma la foto con el botón de subir volumen, toca «Usar foto» y «Analizar». En silencio.  
   **⏸ Pausa de 6 s, en silencio.** Espera a que se vea: tarjeta gris «Rechazada»: «Entrada rechazada», motivo: la imagen es demasiado oscura.  
   **Di:** «Si la foto está oscura, la app no inventa una respuesta: la rechaza y dice por qué.»

Con el dedo sobre la lente a veces pasa luz rojiza y no sale tan oscura. Si da una emoción, dilo y sigue.
### 2:40 a 3:05 · Dos perros · Mac


1. **Haz:** Deja el iPhone y toma el mouse. Sube a los ejemplos y clic en «Cargar ejemplo» debajo de «Dos perros».  
   **⏸ Pausa de 2 s, en silencio.** Espera a que se vea: la foto de dos perros y la tarjeta gris «Rechazada»: «No reconozco con confianza la cara de un perro».  
   **Di:** «Regreso a la computadora. Una foto con dos perros: el modelo no está lo bastante seguro, así que no responde.»

2. **Haz:** Señala el motivo: confianza 0.37 menor al umbral de rechazo 0.39.  
   **⏸ Pausa de 1 s, en silencio.** Deja el puntero quieto sobre lo que señalas.  
   **Di:** «Pero no todo lo raro se rechaza: de 10 fotos que no son la cara de mis perros solo rechazó 2. Una app real tendría que revisar primero que hay una cara de perro.»
### 3:05 a 4:05 · Qué tan bien funciona · Mac


1. **Haz:** Sube y clic en la pestaña «Resultados del modelo», y luego en la subpestaña «Prueba única».  
   **⏸ Pausa de 2 s, en silencio.** Espera a que se vea: las tarjetas: 1467 recortes, exactitud 0.53, costo 718.  
   **Di:** «En la prueba, 1467 fotos de un día que nunca vio, acierta el 53 por ciento: lo mismo que decir siempre neutral.»

2. **Haz:** Baja a «Costo por cada 1000 casos» y señala las cuatro barras.  
   **⏸ Pausa de 2 s, en silencio.** Espera a que se vea: las barras: Modelo Moka 718, Siempre atender 747, Nunca atender 759, Regla de brillo 511.  
   **Di:** «Su costo es 718 por cada 1000 fotos, apenas mejor que atender siempre, 747. Y una regla tonta de brillo, que solo mira qué tan clara es la foto, le gana con 511.»

3. **Haz:** Subpestaña «Aprendizaje en 3D». En «Colorear por» elige «Perro» y clic en «↻ Girar».  
   **⏸ Pausa de 2 s, en silencio.** Espera a que se vea: la nube girando, con grupos de colores por perro.  
   **Di:** «¿Por qué falla? Así acomoda la red todas las fotos. Por perro se forman grupos: reconoce qué perro es el 71 por ciento de las veces.»

4. **Haz:** En «Colorear por» elige «Emoción (contexto)».  
   **⏸ Pausa de 2 s, en silencio.** Espera a que se vea: los colores mezclados.  
   **Di:** «Por emoción todo se mezcla: solo el 29 por ciento. Aprendió quién es el perro y qué día fue, no cómo se siente.»

5. **Haz:** Subpestaña «Qué mira la red» y baja a la tabla de los seis grupos.  
   **⏸ Pausa de 2 s, en silencio.** Espera a que se vea: la tabla de seis grupos de errores.  
   **Di:** «Revisé 20 errores y los agrupé en seis tipos, como pelo negro, foto movida o cara mal centrada.»
### 4:05 a 4:30 · Cuándo no usarla · Mac


1. **Haz:** Clic en la pestaña «Sobre el proyecto» y baja a «¿Cuándo no usarla?».  
   **⏸ Pausa de 2 s, en silencio.** Espera a que se vea: el apartado «¿Cuándo no usarla?».  
   **Di:** «Con estos resultados, la app no debe usarse para decidir si atender a un perro: lo más seguro sigue siendo atenderlo. No sirve con otros perros, otra cámara u otra luz.»

2. **Haz:** Vuelve a la pestaña «Analizador», arriba.  
   **⏸ Pausa de 1 s, en silencio.** Deja el puntero quieto sobre lo que señalas.  
   **Di:** «Lo que faltaría son más sesiones en días y luces distintas. Gracias.»


## Después de grabar

1. Mira el video completo: que se lean la probabilidad, el umbral y los ms (también en la ventana del iPhone); que dure de 3 a 5 minutos; que no se oiga ni vea a nadie más.
2. Si pesa mucho, en QuickTime: Archivo → Exportar como → 1080p. Déjalo en `.mov` (lo que da la Mac) con el nombre `moka_video.mov`: el README apunta a ese nombre.
3. **Publica la entrega en GitHub** (video y PDF en un release del repositorio):
   ```bash
   scripts/publicar_entrega.sh ~/Movies/moka_video.mov reports/reporte/Moka_reporte.pdf
   ```
   El enlace fijo es `https://github.com/edgarcoroneln/moka-project/releases/tag/entrega-practica-1`: ya está en el reporte y en el README. GitHub no reproduce un video dentro de un release (el profesor lo descarga); si quieres que se vea en el navegador, súbelo también a YouTube como «no listado» y pon ese enlace en el README.
4. El repositorio es **privado**: el profesor solo lo ve si lo haces público o lo agregas como colaborador.

## El reporte

`reports/reporte/Moka_reporte.docx` (8 páginas con la portada) ya tiene todo lo de la rúbrica, las horas de etiquetado y el enlace fijo de la entrega. Se regenera con `reporte_word.js` y `poner_portada.py` (ver AGENTS.md). Antes de exportar:

1. Confirma en la portada el nombre del profesor.
2. Léelo completo una vez.
3. En Word: Archivo → Guardar como → PDF, con el nombre `Moka_reporte.pdf`.

## Al final

Commit en la rama `app-textos-2026-11-28`, unir el PR 5, correr `scripts/publicar_entrega.sh` con el video y el PDF, y entregar el enlace antes del lunes 30, 23:59.
