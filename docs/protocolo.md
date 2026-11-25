# Protocolo de grabación y etiquetado

Adaptado del experimento de Bremhorst y colaboradores (Universidades de Lincoln y Berna, *Scientific Reports*, 2019), cuyos videos usó después el modelo automático de Boneh-Shitrit y colaboradores (Universidades de Haifa y Lincoln, *Scientific Reports*, 2022). La etiqueta es el **contexto provocado**, no lo que parece ver quien etiqueta.

Los cinco perros son Shih Tzu (cara chata). Como en el original, es una sola raza.

## Cambios respecto al original (decididos el 22 de noviembre de 2026)

| Original (Bremhorst, 2019) | Moka | Por qué |
|---|---|---|
| El premio llega a los **5 s** | **5 s** | Igual que el original. Además equilibra las clases: 5 × 5 s de anticipación contra 3 × 10 s de frustración |
| Frustración de hasta **55 s** | **10 s** | Bienestar animal. Se declara en el PDF |
| Panel transparente de acrílico | Plato pequeño a la vista y fuera de su alcance | Equivalente: el perro ve el premio y no lo alcanza |
| Contexto **no social**: un aparato entrega el premio | Persona fuera de cuadro, en silencio y sin mirar al perro; sin señal verbal | Que el perro no use gestos aprendidos para pedir atención |
| Ensayos de frustración intercalados al azar entre los de anticipación | Igual, con el orden sorteado por sesión: siempre empieza con anticipación y nunca hay dos frustraciones seguidas | Que el perro no pueda predecir cuándo baja el plato, sin apagar su expectativa |
| Preentrenamiento: el perro aprende que el premio llega a los 5 s | Preentrenamiento por fases en la sesión piloto y calentamiento en cada sesión | Sin esa expectativa no hay anticipación ni frustración que provocar |

## Montaje

- iPhone **en horizontal y fijo** (tripié o apoyado en una caja o libros, nunca en la mano), a la altura de la cabeza del perro, a 1 o 1.5 m. Si la cámara queda arriba, el perro te mira a ti y el contexto deja de ser no social.
- 1080p a 30 o 60 cuadros por segundo (la extracción toma 3 por segundo) y **Video HDR apagado** (Ajustes > Cámara > Grabar video). El HDR se ve lavado al extraer cuadros.
- Antes de grabar, mantén el dedo sobre la cara del perro en la pantalla para fijar exposición y enfoque (AE/AF bloqueado).
- Luz de día pareja. Nada de contraluz. **Cuarto fresco**: los Shih Tzu se acaloran rápido.
- El perro en un tapete, con **arnés (nunca collar, por ser de cara chata)** y una correa corta atada a un punto fijo detrás de él. La correa evita que se acerque al plato y mantiene la cara en cuadro. **No se suelta durante la sesión** (ni entre ensayos ni en el neutral), solo al terminar o ante una señal de alto. El largo se ajusta una vez por perro: se marca con cinta, de 5 a 10 cm antes de donde llega su hocico, el punto del piso donde se baja el plato, y el banco debe quedar de 30 a 40 cm fuera de su alcance. Se anota el largo de cada perro para repetirlo igual.
- El **plato pequeño** va sobre un banco o una caja **junto al tripié**, a la vista del perro y fuera de su alcance. Así el perro mira hacia la cámara y su cara sale de frente. El plato debe verse en una esquina del cuadro, para poder anotar los tiempos en el video.
- **El lente y el plato a la altura de los ojos del perro** (unos 25 a 30 cm en un Shih Tzu), el plato a un lado del celular. Así, cuando el perro mira el plato, mira hacia la cámara y no hacia arriba. Lo que impide que alcance el plato es la correa, no la altura.
- **Sin personas en cuadro ni a la vista.** Quien da el premio se sienta en el piso detrás de un cartón o una caja grande junto al celular, como si fuera el "aparato" del estudio original: el perro solo ve el plato y la mano. No habla y no se asoma. Si alguien más aparece, ese tramo se descarta.
- **Dos personas, dos papeles:**
  - *Quien da el premio* (detrás del cartón): pone el premio, baja el plato cuando le avisan y lo regresa. Nunca mira el reloj ni al perro.
  - *Ayudante* (detrás de quien da el premio, fuera de la vista del perro): inicia la grabación y da la palmada, lleva el cronómetro sin sonido y avisa con un toque en el hombro a los 5 o 15 s, sigue el orden de la tarjeta y anota si el perro pasó el preentrenamiento y cualquier cosa rara.
- **Los otros perros, fuera del cuarto.**
- Premios de alto valor en trozos del tamaño de media lenteja. Ese día se reduce un poco su comida normal.
- Pelo de la cara arreglado para que se vean los ojos (un moño, si lo usa), **igual en todas las sesiones**. Nada de cortes de pelo hasta terminar de grabar.
- Nada de pitidos ni alarmas: quien da el premio cuenta los segundos en silencio o mira un cronómetro sin sonido.

## Ensayo de premio (igual para las dos clases)

1. Con el perro en el tapete, la mano pone un premio en el plato, que está fuera de su alcance, y sale de cuadro. Ese instante es **t0**.
2. Según la hoja de la sesión:
   - **Anticipación:** a los 5 s la mano toma el plato y lo pone en el piso frente al perro, que come.
   - **Frustración:** el plato se queda arriba. A los 15 s la mano lo baja y el perro come.
3. La mano retira el plato vacío y lo regresa al banco. Unos 15 s de pausa antes del siguiente ensayo.

En los primeros 5 s las dos clases son idénticas para el perro: espera el premio. La frustración empieza cuando el premio no llega en el momento esperado, así que su ventana va de t0 + 5 a t0 + 15. Son **10 s de frustración**, y el ensayo siempre termina con el premio.

## Sesión (unos 5 minutos por perro, más el preentrenamiento)

| Bloque | Qué se hace | Ventana que se etiqueta |
|---|---|---|
| Neutral | El perro descansa en su lugar; nadie le habla y el plato no está a la vista | 60 s completos |
| Premio × 8 | 5 ensayos de anticipación y 3 de frustración, intercalados en el orden de la hoja | Anticipación: de t0 a t0 + 5. Frustración: de t0 + 5 a t0 + 15 |

- El registro del día sale de `uv run python scripts/hoja_sesion.py --sesion P01 --perro Moka Miguel Teo Patricio`. Escribe `data/hojas/<fecha>.csv`, con una fila por ensayo ya en el orden sorteado (semilla fija por sesión), y `data/hojas/<fecha>.md`, una tarjeta con el procedimiento y el orden de cada perro.
- **1 o 2 sesiones por perro al día**, en horarios y cuartos distintos. El preentrenamiento cuenta como una sesión.
- Al empezar el video, una palmada sirve como marca de tiempo.

## Preentrenamiento y sesión piloto

- Objetivo: que el perro aprenda que **cuando cae un premio en el plato, a los 5 s el plato baja y come**. Es para el perro, no para el modelo: sin esa expectativa, la ventana de "frustración" sería solo espera y la etiqueta no valdría.
- **Versión rápida (unos 4 minutos):** 2 esperas de 1 s, 2 de 3 s y 4 de 5 s, con unos 10 s entre repeticiones. Se pasa con **3 de las 4 esperas de 5 s** bien hechas: mira el plato y espera sin jalar la correa.
- Si falla, se repite el escalón anterior. Tope: **12 repeticiones u 8 minutos**. Si no pasa, se termina con una espera fácil de 1 s y se repite otro día; **ese día no hay ensayos de frustración**.
- La **sesión piloto** (`P01_<perro>`) es el preentrenamiento más, si lo pasa, una primera vuelta de los 8 ensayos para probar encuadre, luz y tiempos. **No entra al conjunto de datos**: el perro apenas está aprendiendo y el protocolo se puede ajustar ese día. Sus ensayos van en `data/eventos_piloto.csv` y se extraen aparte (ver abajo).
- En las sesiones grabadas (`S..`), 3 esperas de 5 s como calentamiento antes de empezar la hoja.

## Bienestar animal

- La frustración dura como máximo 10 s, y **cada ensayo termina con el premio**.
- La sesión se detiene si el perro muestra estrés: jadeo fuerte (un Shih Tzu jadea un poco más de lo normal, pero el jadeo fuerte con la lengua muy afuera es señal de alto), ronquido o respiración ruidosa, se aleja, jala la correa sin parar o gime de forma sostenida.
- Nunca se le regaña. Si se desespera, se baja el plato, se le da el premio y se sigue con una espera más corta.
- No más de 2 sesiones al día por perro.

## Registro en `data/eventos.csv`

No se escribe a mano. En `data/hojas/<fecha>.csv` solo se llenan **t0** (la mano sale de cuadro después de poner el premio) y **t_mano** (la mano vuelve a entrar para bajar el plato), en segundos del video. Lo más cómodo es llenarlos después, con el video abierto en QuickTime. `valido` vacío cuenta como 1; se pone 0 solo para descartar. Luego:

```bash
uv run python scripts/registro_a_eventos.py data/hojas/2026-11-22.csv
```

Las sesiones `P` van a `data/eventos_piloto.csv` y las `S` a `data/eventos.csv`. Los tiempos aceptan segundos (`83.4`) o minutos:segundos (`1:23.4`).

El script calcula la ventana de cada ensayo así:

| Clase | `inicio_s` | `fin_s` |
|---|---|---|
| `neutral` | inicio del minuto de descanso | 60 s después |
| `anticipacion` | t0 | t_mano (unos t0 + 5) |
| `frustracion` | t0 + 5 | t_mano (unos t0 + 15) |

Si el plato bajó tarde, `fin_s` se corta en t0 + 5 (anticipación), t0 + 15 (frustración) o t0 + 60 (neutral): todas las ventanas miden lo que dice el protocolo aunque la espera real haya sido más larga.

| Columna | Ejemplo | Nota |
|---|---|---|
| `sesion` | `S03_moka` | Identificador único |
| `fecha` | `2026-11-23` | Se usa para la partición temporal |
| `perro` | `Moka` | Tal como aparece en `data/perros.csv` (por ejemplo, `Ines` sin acento) |
| `video` | `S03_moka.mov` | Archivo dentro de `data/raw/videos/` |
| `bloque` | `anticipacion` | `neutral`, `anticipacion` o `frustracion` |
| `ensayo` | `2` | Número dentro de su clase, en el orden de la sesión |
| `inicio_s`, `fin_s` | `41.0`, `46.0` | Segundos dentro del video |
| `valido` | `1` | `0` si el perro no reaccionó, alguien entró a cuadro o hubo una interrupción |
| `notas` | `se distrajo con un ruido` | Opcional |

La piloto se extrae sin mezclarse con los datos reales:

```bash
uv run python scripts/extraer_cuadros.py --eventos data/eventos_piloto.csv --salida data/interim/piloto/cuadros
```

## Criterio de etiquetado

1. La clase es la del ensayo según la hoja. No se corrige "a ojo".
2. Se descarta un ensayo (`valido = 0`) si el perro no miró el plato, se fue del tapete o hubo una interrupción.
3. Al recortar, se descarta un cuadro si la cara no se ve (de espaldas, fuera de cuadro o tapada por el pelo) o si la mano aparece dentro de la ventana.
4. **Segundo etiquetador**: sin conocer el contexto, otra persona clasifica 150 recortes al azar. Se reporta el acuerdo con el índice kappa de Cohen.
5. En el PDF se declara quién etiquetó, cuánto tiempo tomó y el límite principal: el contexto busca provocar la emoción, pero no la garantiza.
