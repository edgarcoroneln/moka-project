# Contexto de investigación de Moka

Este documento resume la investigación en la que se basa la práctica, de dónde salen los datos de esos estudios y si se pueden usar aquí. Fuentes revisadas el 22 de noviembre de 2026.

## 1. El proyecto en una frase

Una red convolucional **propia** recibe el recorte de la cara de uno de mis perros (Moka, Inés, Patricio, Teo y Miguel) y decide si muestra **anticipación positiva**, **frustración** o **calma (neutral)**. La decisión de uso es: *¿está frustrado y conviene atenderlo?* (falso negativo = 3, falso positivo = 1).

**Pregunta de investigación.** Un modelo publicado distingue anticipación de frustración en Labradores, de hocico normal. Los perros de cara chata mueven menos la cara (Martvel y colaboradores, 2025). Mis cinco perros son Shih Tzu. ¿Se distinguen la anticipación y la frustración en la cara de perros de cara chata, con una CNN propia y pocos datos?

**Hipótesis para el análisis.** En el Shih Tzu las orejas son largas, caídas y cubiertas de pelo, así que la señal principal de anticipación en Bremhorst (orejas hacia adelante y juntas) debería verse poco. Si la red funciona, se espera que se apoye más en ojos y boca (parpadeo, labios separados, mandíbula abierta, lamerse la nariz). Los mapas de calor de la sección 6 del notebook lo ponen a prueba.

**Lo que este diseño no responde.** Sin perros de hocico normal en los datos, no se puede medir dentro de la práctica cuánto se pierde por la cara chata. La comparación con perros de hocico normal se hace contra lo publicado, y se declara como límite en el PDF.

## 2. Los estudios de referencia

### 2.1 Bremhorst y colaboradores (2019): el experimento original

- **Dónde:** Universidad de Lincoln (Reino Unido) y Universidad de Berna (Suiza). Aprobado por el comité de ética de la Universidad de Lincoln.
- **Publicación:** *Differences in facial expressions during positive anticipation and frustration in dogs awaiting a reward*. Scientific Reports 9, 19312. DOI 10.1038/s41598-019-55714-6.
- **Perros:** 29 Labrador Retriever (19 hembras y 10 machos, de 2 a 9.5 años). Una sola raza, sin rasgos faciales extremos, para reducir la variación de forma de la cara.
- **Cómo se provocaron las emociones:**
  - *Anticipación positiva:* en un preentrenamiento, el perro aprendió que un aparato le entrega comida a los 5 segundos. Se repitió en 15 ensayos.
  - *Frustración:* en 5 ensayos intercalados al azar, el perro **ve la comida detrás de un panel transparente de acrílico pero no la alcanza**, hasta por 55 segundos.
  - Contexto **no social**: el premio sale de un aparato, no de una persona, para que el perro no use gestos aprendidos para llamar la atención.
- **Medición:** un codificador certificado y ciego al contexto codificó los videos con DogFACS (sistema de codificación de acciones faciales del perro).
- **Hallazgos:**
  - Más frecuente en anticipación: *orejas hacia adelante y juntas* (ears adductor).
  - Más frecuentes en frustración: *parpadeo*, *labios separados*, *mandíbula abierta*, *lamerse la nariz* y *orejas aplanadas*.
- **Datos:** "disponibles con el autor de correspondencia bajo solicitud razonable". No son públicos.

### 2.2 Boneh-Shitrit, Feighelstein, Bremhorst y colaboradores (2022): el modelo automático

- **Dónde:** Universidad de Haifa (Israel), Technion (Israel) y Universidad de Lincoln (Reino Unido). Autora de correspondencia: Anna Zamansky, del laboratorio Tech4Animals de Haifa.
- **Publicación:** *Explainable automated recognition of emotional states from canine facial expressions: the case of positive anticipation and frustration*. Scientific Reports, 2022. PMC9803655.
- **Datos que usaron:** los videos de Bremhorst (2019): **248 clips de 3 segundos**, 25 cuadros por segundo, 1920×1080. Por perro, 3 ensayos positivos y 6 negativos, así que dos terceras partes son de frustración.
- **Dos enfoques:**
  1. Detectar acciones DogFACS y clasificar con un árbol de decisión: **más de 71%** de exactitud.
  2. Aprendizaje profundo directo sobre la cara recortada (ResNet50 y Vision Transformer con DINO, **ambos preentrenados**), con voto mayoritario por video: **más de 89%**.
- **Validación:** dejando fuera un perro a la vez (*leave-one-subject-out*), sin perros compartidos entre entrenamiento y prueba.
- **Explicabilidad:** mapas de calor sobre las partes de la cara.
- **Datos:** "disponibles bajo solicitud a la autora de correspondencia". No son públicos.

**Diferencias con Moka que hay que declarar en el PDF:**

| Aspecto | Haifa y Lincoln | Moka |
|---|---|---|
| Clases | 2 (anticipación y frustración) | 3 (se agrega neutral) |
| Modelo | Redes **preentrenadas** (ResNet50, ViT) | CNN **propia desde cero**, como exige la rúbrica |
| Perros | 29 Labradores (hocico normal) | 5 Shih Tzu propios (cara chata) |
| Contexto | Aparato no social, frustración de hasta 55 s | Frustración de 10 s por bienestar animal |
| Validación | Un perro fuera | Partición temporal por sesión, más el análisis de un perro fuera en validación |

Por eso **no hay que esperar 89%**: ellos usaron redes preentrenadas y una raza de hocico normal, con caras que se mueven más. Tu resultado se compara contra el baseline, no contra su cifra.

### 2.3 Martvel, Eretová y colaboradores (2025): perros de cara chata

- **Dónde:** Universidad de Haifa (Israel), Universidad Checa de Ciencias de la Vida de Praga (República Checa) y la Universidad Eötvös Loránd (Hungría).
- **Publicación:** *Continuous automated analysis of facial dynamics of brachycephalic and normocephalic dogs in different contexts*. BMC Veterinary Research, 2025. PMC12102829.
- **Perros:** 7 Boston Terrier (cara chata) contra 7 Jack Russell Terrier (hocico normal).
- **Contextos:** juego y llamado por su nombre (positivos); separación del dueño y un extraño amenazante (negativos).
- **Método:** seguimiento de 46 puntos de la cara en video, basados en DogFACS.
- **Hallazgo:** los perros de cara chata mostraron **menos movimiento facial en los cuatro contextos y en ojos, boca y orejas**.
- **Datos:** las series de puntos y el código **sí son públicos** en GitHub (`martvelge/dog_dynamics`). Los videos, bajo solicitud.

### 2.4 Otros trabajos relacionados

- **DogFLW (2024, Haifa):** 3,274 fotos de la base Stanford Dogs con 46 puntos faciales marcados. Disponible bajo solicitud. arXiv 2405.11501.
- **Universidad de Michigan e INAOE de Puebla (2024):** clasificación de ladridos de 74 perros mexicanos (chihuahua, poodle y schnauzer) con un modelo de voz preentrenado. Es audio y usa un modelo preentrenado, así que no aplica a esta práctica, pero es investigación con perros mexicanos.

## 3. ¿Podemos usar sus datos?

### 3.1 Disponibilidad real

| Conjunto | ¿Es público? | ¿Sirve para una CNN de imágenes? |
|---|---|---|
| Videos de Labradores (Bremhorst; Haifa y Lincoln) | **No.** Bajo solicitud a los autores | Sí, si los comparten |
| Puntos faciales de Boston Terrier y Jack Russell | **Sí** (GitHub) | No: son coordenadas en el tiempo, no imágenes |
| DogFLW | No. Bajo solicitud | Sus fotos no tienen etiqueta de emoción |
| "Dog Emotions Prediction" en Kaggle (unas 15,900 fotos; feliz, triste, enojado, relajado) | Sí | Con reservas: las clases no son las nuestras, las etiquetas se reportan inconsistentes y hay que revisar la licencia |
| Videos de la Universidad Nitte (India), Mendeley Data | Sí, licencia CC BY-NC-ND 4.0 | Con reservas: 127 videos etiquetados por agrupamiento automático, no por contexto |

### 3.2 Qué permite la rúbrica

- El modelo debe entrenarse con **imágenes de tu entorno**: "el valor está en sus propios datos". Tus 500 o más ejemplos tienen que ser de tus perros.
- Una red preentrenada **solo como comparación**, nunca como modelo entregado. Preentrenar tu CNN con datos ajenos se acerca a esa regla. Si se hace, conviene presentarlo como comparación y confirmarlo con el profesor.

### 3.3 Usos válidos de datos externos

1. **Experimento de generalización:** si Haifa comparte los videos, entrenas tu CNN con los Labradores y la pruebas con tus perros, o al revés. Responde directamente si la señal se transfiere entre una raza de hocico normal y una de cara chata. Sería la mejor sección del PDF.
2. **Entradas fuera de dominio:** fotos de otros perros (por ejemplo, de Kaggle, revisando la licencia) para las 10 entradas que pide la rúbrica.
3. **Contraste de hallazgos:** comparar tus mapas de calor con las acciones que Bremhorst encontró (orejas, parpadeo, boca).

### 3.4 Recomendación

- **No depender de los datos externos.** La entrega es el 30 de noviembre y una solicitud a los autores puede tardar semanas.
- **Mandar la solicitud hoy mismo** como apuesta: si llega a tiempo, se agrega el experimento de generalización.
- **Preguntarle al profesor** si acepta datos externos como comparación.

## 4. Borrador de correo a los autores (para que lo envíes tú)

Para: Prof. Anna Zamansky, autora de correspondencia del artículo de 2022 (Departamento de Sistemas de Información, Universidad de Haifa), `annazam@is.haifa.ac.il` (es la que da en su artículo de PLOS ONE de 2024; su página del departamento da también `annazam@gmail.com`).

```text
Subject: Data request: anticipation/frustration dog face videos (Sci Rep 2022), student project

Dear Dr. Zamansky,

I am a graduate student at Universidad Anáhuac (Mexico), taking a course
in Artificial Intelligence. For my course project I am training a small convolutional
network from scratch to tell positive anticipation from frustration in my own five dogs,
all Shih Tzus (a brachycephalic breed). I record them with a protocol adapted from Bremhorst et al.
(2019), and your paper "Explainable automated recognition of emotional states from
canine facial expressions: the case of positive anticipation and frustration"
(Scientific Reports, 2022) is my main reference.

The data availability statement says the dataset is available upon request. Would it be
possible to access the face crops or the 3-second clips, for non-commercial academic use
within this course only? I would use them to test whether a model trained on my dogs
generalizes to the Labrador Retrievers, and the reverse. I would cite both papers, would
not redistribute the data, and am happy to sign a data use agreement.

My project is due on November 30, so even a small subset would be very helpful. If the
request should go to Dr. Bremhorst instead, I would be grateful for a pointer.

Thank you very much for your time.

Kind regards,
Edgar Coronel
Graduate Program in Information Technology, Universidad Anáhuac, Mexico
```

Cambios respecto al primer borrador (revisión del 22 de noviembre):

- **"graduate student"**: el estilo del curso (`anahuac.sty`) es del Posgrado en Tecnologías de la Información.
- **"replicating" se cambió por "main reference"**: Moka no replica el estudio (3 clases, CNN desde cero, otra raza, protocolo adaptado), y decir "replicar" invita a que te pidan seguir su protocolo al pie de la letra.
- **Se menciona que los cinco son Shih Tzu, de cara chata**: es la pregunta de investigación y conecta con el trabajo de su laboratorio (Martvel y colaboradores, 2025), así que hace la solicitud más interesante para ellos.
- **Se ofrece firmar un acuerdo de uso de datos**: suele ser lo que piden para videos de animales con dueños.
- **Se menciona a Bremhorst**: los videos son de su experimento de 2019 (Lincoln y Berna), y puede que Haifa necesite su permiso para compartirlos.
- **"and the reverse"**: el experimento de generalización funciona en las dos direcciones.
- **Envíalo desde tu correo institucional** y, si puedes, con copia al profesor de la materia: las solicitudes de estudiantes se atienden más cuando se ve quién las respalda.

### 4.1 Correo al profesor

```text
Asunto: Práctica 1 (Moka): ¿puedo usar datos externos como comparación?

Profesor:

Le escribo sobre mi Práctica 1. Mi proyecto, Moka, entrena una red convolucional
propia, desde cero, para distinguir anticipación positiva, frustración y estado neutral
en la cara de mis cinco perros (Shih Tzu), con un protocolo adaptado de Bremhorst y
colaboradores (2019). El entrenamiento y la evaluación del modelo entregado usan solo
mis propios videos.

Tengo dos preguntas:

1. Pedí a la Universidad de Haifa los datos de su estudio con Labradores (Scientific
   Reports, 2022). Si llegan a tiempo, ¿puedo usarlos solo como experimento de
   comparación, para ver si lo que aprende el modelo con mis perros se transfiere a otra
   raza? No entrarían al entrenamiento del modelo entregado.

2. Para las 10 entradas fuera de dominio uso 8 fotos de Wikimedia Commons con licencia
   libre (CC0, dominio público, CC BY y CC BY-SA), con sus créditos, y 2 fotos tomadas
   por mí. ¿Le parece adecuado?

Gracias de antemano.

Saludos,
Edgar Coronel
```

## 5. Ajustes al protocolo que sugiere el estudio original

| Original (Bremhorst, 2019) | Moka (adoptado el 22 de noviembre) | Motivo |
|---|---|---|
| El premio llega a los **5 s** | **5 s** | Igual que el original |
| Frustración hasta **55 s** | 10 s (de t0 + 5 a t0 + 15) | Bienestar animal; se justifica en el PDF |
| Panel transparente de acrílico | Plato pequeño a la vista sobre un banco, fuera de su alcance por la correa | Equivalente: ve el premio y no lo alcanza |
| Contexto **no social**: el premio sale de un aparato | Persona detrás de un cartón, en silencio, sin mirar al perro; solo se ve la mano | Evitar gestos aprendidos de pedir atención |
| Codificador ciego y certificado | Segundo etiquetador sin conocer el contexto | Se puede agregar una revisión de las acciones DogFACS en los errores |

**Decisión (22 de noviembre de 2026):** se adoptaron los 5 s, se mantuvieron los 10 s de frustración, la persona queda fuera de cuadro y en silencio, los ensayos de frustración se intercalan al azar con los de anticipación (igual que el original) y se agrega un preentrenamiento. Detalle en `docs/protocolo.md`.

## 6. Referencias

- Bremhorst, A., Sutter, N. A., Würbel, H., Mills, D. S. y Riemer, S. (2019). Differences in facial expressions during positive anticipation and frustration in dogs awaiting a reward. *Scientific Reports*, 9, 19312. https://pmc.ncbi.nlm.nih.gov/articles/PMC6917793
- Boneh-Shitrit, T., Feighelstein, M., Bremhorst, A. y colaboradores (2022). Explainable automated recognition of emotional states from canine facial expressions: the case of positive anticipation and frustration. *Scientific Reports*. https://pmc.ncbi.nlm.nih.gov/articles/PMC9803655
- Martvel, G., Eretová, P. y colaboradores (2025). Continuous automated analysis of facial dynamics of brachycephalic and normocephalic dogs in different contexts. *BMC Veterinary Research*. https://pmc.ncbi.nlm.nih.gov/articles/PMC12102829
- Martvel, G. y colaboradores (2024). DogFLW: Dog Facial Landmarks in the Wild Dataset. https://arxiv.org/abs/2405.11501
- Universidad de Michigan (2024). Using AI to decode dog vocalizations. https://cse.engin.umich.edu/stories/using-ai-to-decode-dog-vocalizations
- Rao, S., Sanil, K. y K, A. (2026). A Real World Dataset of Canine Emotions Using Video and Audio. Mendeley Data. https://data.mendeley.com/datasets/5g5hg9hrkv/2
- Dog Emotions CNN (descripción del conjunto de Kaggle). https://github.com/dougrandrade/Dog_Emotions_CNN_Repo
