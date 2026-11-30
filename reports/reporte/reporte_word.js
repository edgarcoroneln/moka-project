// Requiere: npm install docx@9.5.1   (en cualquier carpeta fuera del repo, luego NODE_PATH=<carpeta>/node_modules)
// Reporte de la Práctica 1 en Word, con el contenido de reports/reporte/main.tex.
// Uso: node reporte.js <repo>   ->  <repo>/reports/reporte/Moka_reporte.docx
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, Footer,
  AlignmentType, LevelFormat, BorderStyle, WidthType, ShadingType, PageNumber, TableLayoutType,
  VerticalAlign, ExternalHyperlink,
} = require("docx");

const REPO = process.argv[2] || "/Users/ecoronel/Documents/GitHub/moka";
const FIG = (f) => fs.readFileSync(path.join(REPO, "figures", f));

const C = { naranja: "FF5900", naranjaOsc: "C84600", pizarra: "262C34", gris: "5F6670", grisClaro: "F5F6F8",
  naranjaBg: "FFF3EA", regla: "9AA0A8", rojo: "D00000" };
const FUENTE = "Calibri";
const ANCHO = 9360; // 6.5 in de texto en carta con márgenes de 1 in

// Texto con marcas mínimas: **negrita**, *cursiva*, `código`, [[pendiente en rojo]].
function runs(texto, base = {}) {
  const partes = texto.split(/(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[\[[^\]]+\]\])/g).filter(Boolean);
  return partes.map((s) => {
    if (s.startsWith("**")) return new TextRun({ ...base, text: s.slice(2, -2), bold: true });
    if (s.startsWith("[[")) return new TextRun({ ...base, text: `[${s.slice(2, -2)}]`, bold: true, color: C.rojo });
    if (s.startsWith("`")) return new TextRun({ ...base, text: s.slice(1, -1), font: "Consolas", size: (base.size || 22) - 2 });
    if (s.startsWith("*")) return new TextRun({ ...base, text: s.slice(1, -1), italics: true });
    return new TextRun({ ...base, text: s });
  });
}
const p = (t, o = {}) => new Paragraph({ children: runs(t, o.run), spacing: { after: 120, line: 264 },
  alignment: AlignmentType.JUSTIFIED, ...o.par });
// Enlace fijo de la entrega (release de GitHub con el video, este PDF y el modelo).
const URL_ENTREGA = "https://github.com/edgarcoroneln/moka-project/releases/tag/entrega-practica-1";
const enlaceEntrega = () => new Paragraph({ spacing: { after: 120, line: 264 }, children: [
  new TextRun({ text: "Video, PDF y modelo: " }),
  new ExternalHyperlink({ link: URL_ENTREGA, children: [new TextRun({ text: URL_ENTREGA.replace("https://", ""), color: C.naranjaOsc, underline: {}, size: 20 })] }),
] });
const h1 = (t) => new Paragraph({ style: "Heading1", children: [new TextRun(t)] });
const h2 = (t) => new Paragraph({ style: "Heading2", children: [new TextRun(t)] });
const vineta = (t) => new Paragraph({ numbering: { reference: "vinetas", level: 0 }, children: runs(t),
  spacing: { after: 60, line: 252 }, alignment: AlignmentType.JUSTIFIED });
const pie = (t) => new Paragraph({ children: runs(t, { size: 18, color: C.gris, italics: true }),
  alignment: AlignmentType.CENTER, spacing: { before: 60, after: 180 } });

function imagen(archivo, ancho, alto) {
  return new ImageRun({ type: archivo.endsWith(".gif") ? "gif" : "png", data: FIG(archivo), transformation: { width: ancho, height: alto },
    altText: { title: archivo, description: archivo, name: archivo } });
}
const figura = (archivo, ancho, alto) => new Paragraph({ children: [imagen(archivo, ancho, alto)],
  alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 60, after: 0 } });

// Tablas al estilo booktabs: reglas arriba, bajo el encabezado y abajo; sin líneas verticales.
const SIN = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const regla = (sz) => ({ style: BorderStyle.SINGLE, size: sz, color: C.pizarra });
function tabla(filas, anchos, o = {}) {
  const total = anchos.reduce((a, b) => a + b, 0);
  const alinear = o.alinear || anchos.map((_, i) => (i === 0 ? "l" : "c"));
  const n = filas.length;
  const rows = filas.map((fila, i) => new TableRow({
    tableHeader: i === 0, cantSplit: true,
    children: fila.map((celda, j) => {
      const esCab = i === 0;
      const sep = (o.separar || []).includes(i);
      return new TableCell({
        width: { size: anchos[j], type: WidthType.DXA },
        verticalAlign: VerticalAlign.CENTER,
        shading: esCab ? { type: ShadingType.CLEAR, color: "auto", fill: C.grisClaro } : undefined,
        margins: { top: 50, bottom: 50, left: 90, right: 90 },
        borders: {
          top: i === 0 ? regla(12) : sep ? regla(4) : SIN,
          bottom: i === 0 ? regla(6) : i === n - 1 ? regla(12) : SIN,
          left: SIN, right: SIN,
        },
        children: [new Paragraph({
          keepNext: !o.partir && i < n - 1, // la tabla no se parte entre páginas (salvo o.partir)
          alignment: alinear[j] === "c" ? AlignmentType.CENTER : alinear[j] === "r" ? AlignmentType.RIGHT : AlignmentType.LEFT,
          children: runs(String(celda), { size: o.tam || 20, bold: esCab || undefined }),
        })],
      });
    }),
  }));
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: anchos, rows,
    alignment: AlignmentType.CENTER, layout: TableLayoutType.FIXED });
}
const titTabla = (t) => new Paragraph({ children: runs(t, { size: 18, color: C.gris, italics: true }),
  alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 } });
const tras = () => new Paragraph({ children: [], spacing: { after: 60 } });

// Texto a la izquierda y una figura con su pie a la derecha, en una tabla sin bordes.
function textoConFigura(parrafos, img, cap, anchos) {
  const borde = { top: SIN, bottom: SIN, left: SIN, right: SIN };
  return new Table({ width: { size: ANCHO, type: WidthType.DXA }, columnWidths: anchos, layout: TableLayoutType.FIXED,
    rows: [new TableRow({ cantSplit: true, children: [
      new TableCell({ width: { size: anchos[0], type: WidthType.DXA }, borders: borde,
        margins: { left: 0, right: 240 }, children: parrafos }),
      new TableCell({ width: { size: anchos[1], type: WidthType.DXA }, borders: borde, verticalAlign: VerticalAlign.TOP,
        margins: { left: 0, right: 0 }, children: [
          new Paragraph({ alignment: AlignmentType.CENTER, children: [img] }),
          new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 40 },
            children: runs(cap, { size: 18, color: C.gris, italics: true }) })] }),
    ] })] });
}

// Dos figuras lado a lado en una tabla sin bordes.
function parFiguras(a, b, anchos = [ANCHO / 2, ANCHO / 2]) {
  let col = 0;
  const celda = (img, cap) => new TableCell({
    width: { size: anchos[col++], type: WidthType.DXA }, verticalAlign: VerticalAlign.BOTTOM,
    borders: { top: SIN, bottom: SIN, left: SIN, right: SIN },
    children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [img] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 40 },
        children: runs(cap, { size: 18, color: C.gris, italics: true }) })],
  });
  return new Table({ width: { size: ANCHO, type: WidthType.DXA }, columnWidths: anchos,
    layout: TableLayoutType.FIXED,
    rows: [new TableRow({ cantSplit: true, children: [celda(a[0], a[1]), celda(b[0], b[1])] })] });
}

const nota = (titulo, texto) => new Paragraph({
  children: [new TextRun({ text: titulo + ". ", bold: true, color: C.naranjaOsc }), ...runs(texto)],
  shading: { type: ShadingType.CLEAR, color: "auto", fill: C.naranjaBg },
  border: { left: { style: BorderStyle.SINGLE, size: 24, color: C.naranja, space: 8 } },
  indent: { left: 160, right: 160 }, spacing: { before: 120, after: 200, line: 264 }, alignment: AlignmentType.JUSTIFIED,
});

// ---------------------------------------------------------------- contenido
// Las gráficas son capturas de la pestaña «Resultados del modelo» de la app (scripts/capturas_app.py),
// para que el reporte, la app y el video muestren lo mismo.
const cuerpo = [];
const add = (...xs) => cuerpo.push(...xs);
const pieApp = (t) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 40, after: 140 },
  children: runs(t, { size: 18, color: C.gris, italics: true }) });
const imgCentro = (archivo, ancho, alto, o = {}) => new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true,
  spacing: { before: o.antes ?? 60, after: 0 }, children: [imagen(archivo, ancho, alto)] });

// Varias figuras lado a lado, cada una con su pie, en una tabla sin bordes.
function filaFiguras(items, anchos) {
  const borde = { top: SIN, bottom: SIN, left: SIN, right: SIN };
  return new Table({ width: { size: ANCHO, type: WidthType.DXA }, columnWidths: anchos, layout: TableLayoutType.FIXED,
    rows: [new TableRow({ cantSplit: true, children: items.map(([img, cap], i) => new TableCell({
      width: { size: anchos[i], type: WidthType.DXA }, borders: borde, verticalAlign: VerticalAlign.BOTTOM,
      margins: { left: 40, right: 40 }, children: [
        new Paragraph({ alignment: AlignmentType.CENTER, children: [img] }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 40 },
          children: runs(cap, { size: 18, color: C.gris, italics: true }) })] })) })] });
}

// Una tabla (con su título) a la izquierda y una figura con su pie a la derecha.
function tablaConFigura(titulo, tablaObj, img, cap, anchos) {
  const borde = { top: SIN, bottom: SIN, left: SIN, right: SIN };
  return new Table({ width: { size: ANCHO, type: WidthType.DXA }, columnWidths: anchos, layout: TableLayoutType.FIXED,
    rows: [new TableRow({ cantSplit: true, children: [
      new TableCell({ width: { size: anchos[0], type: WidthType.DXA }, borders: borde, verticalAlign: VerticalAlign.CENTER,
        margins: { left: 0, right: 200 }, children: [titulo, tablaObj, new Paragraph({ children: [] })] }),
      new TableCell({ width: { size: anchos[1], type: WidthType.DXA }, borders: borde, verticalAlign: VerticalAlign.CENTER,
        margins: { left: 0, right: 0 }, children: [
          new Paragraph({ alignment: AlignmentType.CENTER, children: [img] }),
          new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 40 },
            children: runs(cap, { size: 18, color: C.gris, italics: true }) })] }),
    ] })] });
}

add(
  h1("Introducción"),
  p("En el contexto de la Práctica 1 de Inteligencia Artificial, el presente reporte documenta el desarrollo de Moka, una aplicación de visión que, a partir de la foto de la cara de uno de mis cinco Shih Tzu, estima si muestra anticipación positiva, frustración o un estado neutral. Tal como se revisó en las sesiones 02 y 04, el modelo es una red convolucional propia, entrenada desde cero con imágenes de mi entorno. El objetivo no fue únicamente obtener una exactitud, sino medir, con un costo explícito, si la aplicación ayuda a decidir una pregunta de uso concreta."),
  nota("Resultado en una línea", "La red propia no generaliza de una fecha a otra. En la prueba (S04, corrida una sola vez) acierta 0.53, lo mismo que decir siempre *neutral* (F1 macro 0.24), y su costo de 718 por cada 1000 casos apenas mejora el de *siempre atender* (747). El límite está en los datos y no en la arquitectura: con cuadros de la misma sesión a los dos lados la red llega a 0.85, entre fechas una ResNet-18 preentrenada se queda en 0.37 y una persona sin contexto coincide con la etiqueta con kappa de 0.05."),
  imgCentro("app_prueba_tarjetas.png", 550, 78, { antes: 0 }),
  imgCentro("app_prueba_costos.png", 550, 96),
  pieApp("Resumen de la prueba única, tal como aparece en la app («Resultados del modelo», pestaña «Prueba única»)."),
);

add(
  h1("1. El caso y el costo de cada error"),
  p("La decisión de uso que busca apoyar la aplicación es la siguiente: *¿está frustrado el perro y conviene atenderlo?* Desde el punto de vista del bienestar animal, lo más importante es detectar la frustración a tiempo para intervenir y no dejar al perro esperando un premio que no llega. Por esta razón, los dos errores posibles no cuestan lo mismo:"),
  vineta("**Falso negativo (costo 3):** la aplicación dice que no hay frustración cuando sí la hay. El perro se queda sin atención y la espera se alarga, por lo que es el error más grave."),
  vineta("**Falso positivo (costo 1):** la aplicación avisa de frustración cuando no la hay. Se atiende al perro sin necesidad, lo cual representa una molestia menor."),
  p("En otras palabras, considero preferible atender al perro de más que dejarlo frustrado; por ello, *siempre atender* es el baseline más difícil de vencer, y el umbral sobre P(frustración) se eligió en validación para minimizar el costo esperado.", { par: { spacing: { before: 60, after: 120, line: 264 } } }),
);

add(
  h1("2. Datos y etiquetado"),
  h2("Protocolo"),
  p("Para obtener etiquetas que no dependieran de mi interpretación de la cara, decidí replicar el protocolo de Haifa y Lincoln (Scientific Reports, 2022), adaptado del experimento de Bremhorst y colaboradores (2019); el detalle está en `docs/protocolo.md`. El perro, con correa, ve un plato fuera de su alcance; se coloca un premio en el plato y este baja a los 5 s (anticipación) o a los 15 s (frustración), y cada ensayo termina con el premio. El neutral corresponde a 60 s sin plato a la vista."),
  p("Con base en esta estructura, se etiqueta anticipación de t0 a min(t_mano, t0 + 5), frustración de t0 + 5 a min(t_mano, t0 + 15) y neutral en los 60 s. La frustración empieza en t0 + 5 porque antes de ese momento las dos condiciones son idénticas para el perro. Cabe mencionar que el estudio original usa hasta 55 s de frustración; en mi caso fueron 10 s por bienestar animal."),
  h2("Sesiones, recortes y partición"),
  p("Se grabaron cuatro fechas con dos cámaras por perro (iPhone e iPad, 1920 x 1080 a 29.97 cuadros por segundo), colocadas a la altura de los ojos del perro. Posteriormente, se extrajeron 2 cuadros por segundo y se recortó la cara; de 7590 cuadros dentro de las ventanas se descartaron 3392 por perfil, cabeza agachada, movimiento o caja fuera de la cara."),
  titTabla("Tabla 1. Recortes de cara por sesión y clase (A = anticipación, F = frustración, N = neutral)."),
  tabla([
    ["Sesión", "Fecha", "Uso", "A", "F", "N", "Total"],
    ["S01", "23 de noviembre", "entrenamiento", "117", "437", "0", "554"],
    ["S02", "24 de noviembre", "entrenamiento", "279", "449", "328", "1056"],
    ["S03", "26 de noviembre", "validación", "231", "360", "530", "1121"],
    ["S04", "27 de noviembre", "prueba", "316", "371", "780", "1467"],
    ["**Total**", "", "", "**943**", "**1617**", "**1638**", "**4198**"],
  ], [900, 1800, 1600, 800, 800, 800, 1000], { alinear: ["l", "l", "l", "r", "r", "r", "r"], separar: [5] }),
  tras(),
  p("Un punto importante es que los cuadros de un mismo video son casi idénticos; por ello, la partición se hizo **por fecha y nunca por cuadro**. La lista de prueba se congeló el 27 de noviembre a las 18:32, antes de entrenar, con un sello SHA-256 (`75735b6c…ef788`), y el análisis de un perro fuera usa únicamente entrenamiento y validación."),
  h2("Quién etiquetó y cuánto tiempo tomó"),
  p("La clase no la decide nadie mirando la cara, ya que sale del reloj del protocolo. Aun así, el etiquetado tuvo tres etapas, y es importante declarar quién realizó cada una:"),
  vineta("**Sesiones:** las conduje yo, con apoyo de un ayudante; incluyeron los ensayos, la grabación con dos cámaras y la anotación del orden. Cada sesión duró 50 minutos como máximo, unas 3 horas en las cuatro."),
  vineta("**Tiempos de cada ensayo (t0 y t_mano), que definen las ventanas:** los leyó Claude, un modelo de lenguaje con visión, sobre hojas de contacto y señales de movimiento del video, y yo los revisé; en S04 se verificaron cuadro a cuadro 14 ensayos, con diferencias de 0.25 s o menos."),
  vineta("**Recorte y descartes:** las cajas de referencia de la cara y los descartes también los hizo Claude con mi revisión; entre cajas, el recorte sigue la cara por correlación de plantillas, sin aprendizaje ni detector preentrenado. Con la subida de videos, el procesamiento y la revisión, cada sesión llevó de 3 a 4 horas (de 12 a 16 en total)."),
  p("Ninguna etiqueta la puso una red entrenada, y el modelo entregado no depende de Claude. Para medir qué tan visible es la clase, una segunda persona, sin conocer el contexto, clasificó 150 recortes al azar: el acuerdo fue de 0.33 y el **kappa de Cohen de 0.05**, prácticamente azar. Este es el límite principal del montaje, ya que la etiqueta proviene del contexto y no de una persona que mira la cara.", { par: { spacing: { before: 60, after: 120, line: 264 } } }),
  h2("Lo que se declara de las grabaciones"),
  vineta("**Orden:** en S01 no fue intercalado (primero las anticipaciones) y no hubo neutral, por lo que la frustración queda confundida con el final de la sesión. De S02 a S04 el orden no siempre siguió la tarjeta sorteada; sin embargo, la clase sale de la espera medida en el video."),
  vineta("**Ajustes:** en S03 se descartaron tres ensayos (el plato bajó a los 2 s o el perro salió del cuadro) y el plato vacío quedó a la vista durante el neutral; en S04 las esperas fueron unos 2 s más largas, pero las ventanas se cortan igual. Inés no tiene frustración en validación, aunque en prueba sí (46 recortes)."),
);

add(
  h1("3. Decisiones y alternativas descartadas"),
  p("Todas las cifras de esta sección son de validación; la prueba no participó en ninguna decisión."),
  h2("Red propia desde cero contra ResNet-18 preentrenada (solo comparación)"),
  p("El modelo entregado es `MokaCNN` (`comun/modelo.py`): 4 bloques de dos convoluciones 3x3 (32, 64, 128 y 256 filtros) con normalización por lotes, promedio global, dropout y una capa lineal, con 1.17 millones de parámetros, entrenada desde cero con pesos por clase y paro temprano. Como comparación, y nunca como modelo entregado, se extrajeron rasgos de una ResNet-18 preentrenada en ImageNet, congelada, con una regresión logística encima. Esta alcanza un F1 macro de 0.37 en S03 y 0.35 en S02: algo mejor que la red propia, pero lejos de ser útil."),
  h2("Configuración del entrenamiento"),
  p("La primera versión (tasa 1e-3, decaimiento 1e-4, dropout 0.3 y aumentos suaves) quedó por debajo del azar en S03 (exactitud 0.23) con una temperatura de calibración de 110 716, una señal clara de sobreajuste extremo. A partir de ese diagnóstico se probaron variantes validando por fecha en dos pliegues (S03 con S01 y S02 de entrenamiento y, rotando, S02 con S01 y S03), y elegí la de menor pérdida de validación promedio."),
  titTabla("Tabla 2. Configuraciones probadas contra validación (F1 macro; azar = 0.33). Scripts en scripts/diagnostico/."),
  tabla([
    ["Configuración", "Val. S03", "Val. S02"],
    ["Regresión logística sobre píxeles 24x24", "0.28", "0.34"],
    ["Primera versión", "0.21", "0.37"],
    ["Regularizada (tasa 3e-4, decaimiento 1e-2, dropout 0.5)", "0.33", "0.25"],
    ["**Regularizada + aumentos fuertes de color (final)**", "**0.36**", "**0.27**"],
    ["Regularizada + aumentos fuertes, en gris", "0.21", "0.20"],
    ["Cara centrada (65 % del recorte)", "0.27", "0.24"],
    ["Normalización por sesión y cámara (por canal / imagen media)", "0.24 / 0.21", "0.24 / 0.25"],
    ["ResNet-18 congelada (solo comparación)", "0.37", "0.35"],
    ["ResNet-18, rasgos centrados por sesión (solo comparación)", "0.35", "0.45"],
    ["*Control con fuga: al azar por cuadro en S02 y S03 (propia / ResNet-18)*", "*0.85 / 0.82*", ""],
  ], [6060, 1650, 1650], { separar: [10], tam: 19, partir: true }),
  tras(),
  p("La configuración final usa dropout 0.5, AdamW con tasa 3e-4 y decaimiento 1e-2, y aumentos fuertes: recorte aleatorio de 60 a 100 %, volteo horizontal, rotación de 15°, brillo y contraste 0.5, saturación 0.4 y tono 0.05. Es importante declarar que estas configuraciones se probaron contra la misma validación, lo que hace optimista su cifra. Por otro lado, una versión binaria (frustración contra el resto) llegó a F1 de 0.48 y 0.51, pero con una pérdida peor que predecir las proporciones de clase."),
  h2("Pesos por clase, aumentos y calibración"),
  p("Posteriormente, se reentrenó la red final quitando un elemento a la vez. Sin pesos por clase, la exactitud baja de 0.48 a 0.32 y el costo sube de 662 a 669 por cada 1000 casos. Sin aumentos, la exactitud sube a 0.51 y el costo baja a 578 en S03; aun así, conservé los aumentos porque el criterio, fijado antes, era la pérdida promedio en las dos fechas, y declaro que en S03 por sí sola la versión sin aumentos salía mejor."),
  p("En cuanto a la calibración, con validación cruzada de 5 pliegues agrupados por sesión las tres opciones dan el mismo costo (805), y el ECE de P(frustración) es de 0.035 sin calibrar, 0.029 con temperatura y 0.154 con isotónica. Por ello, elegí **temperatura**, que no empeora nada y tiene un solo parámetro."),
);

add(
  h1("4. Evaluación"),
  h2("Validación (S03)"),
  p("El modelo final se entrenó en **3.0 minutos** en la GPU de Apple, dentro de la regla de menos de 20; en CPU tarda de 5 a 7 (46 s por época) y el notebook completo, con alternativas y un perro fuera, 22.4. Su mejor época fue la primera (pérdida 1.059); después, la de validación sube aunque la de entrenamiento siga bajando. En S03 acierta 0.48 con F1 macro de 0.24, ya que casi todo lo manda a neutral (recall de neutral 1.00 y de frustración 0.00)."),
  p("La calibración es buena: temperatura de 1.02 y error de calibración de 0.045 en las tres clases y 0.033 en P(frustración), como muestra la figura 1. Sin embargo, **la probabilidad sirve para ordenar, no para decidir**: casi no cambia entre imágenes (las tres se juntan cerca de 0.26, 0.29 y 0.45), así que con el umbral de 0.5 la aplicación nunca avisa y cuesta 963 por cada 1000 casos. El barrido de la figura 2 da un umbral de **0.23**, con un costo de 662 contra 679 de *siempre atender*; como se eligió en la misma validación, esa cifra es optimista."),
  h2("Un perro fuera"),
  p("Al entrenar sin un perro y evaluar solo con él (sin la prueba), la exactitud va de 0.25 (Patricio) a 0.38 (Teo): Inés 0.34, Miguel 0.33 y Moka 0.26, mientras que la ResNet-18 congelada da de 0.32 a 0.42. Ningún perro sale bien, lo que indica que el problema no es un perro en particular."),
  parFiguras(
    [imagen("fiabilidad_validacion.png", 300, 131), "Figura 1. Diagrama de fiabilidad en validación (app, «Cómo aprendió»)."],
    [imagen("app_barrido.png", 199, 132), "Figura 2. Costo en validación según el umbral (app, «Cómo aprendió»)."],
    [5400, 3960],
  ),
  tras(),
  h2("Prueba (S04, corrida única)"),
  p("La prueba se corrió **una sola vez**, el 27 de noviembre a las 22:20, con la configuración y el umbral fijados en validación. El resumen de la primera página compara su costo con los baselines, y la figura 3 muestra que de 1467 recortes manda a neutral 1445."),
  filaFiguras([
    [imagen("app_matriz_prueba.png", 236, 149), "Figura 3. Matriz de confusión de la prueba."],
    [imagen("app_pca_perro.png", 158, 149), "Figura 4a. Rasgos en 3D por perro: se forman grupos."],
    [imagen("app_pca_emocion.png", 158, 149), "Figura 4b. Por emoción: los colores se mezclan."],
  ], [3900, 2730, 2730]),
  pieApp("Figuras 3 y 4 tomadas de la app («Resultados del modelo», pestañas «Prueba única» y «Aprendizaje en 3D»)."),
  p("La exactitud de 0.533 equivale exactamente a decir siempre neutral (780 de 1467). Además, la calibración empeora fuera de validación (ECE 0.087 y 0.057, contra 0.045 y 0.033) y sin calibrar el costo sale un poco menor (701).", { par: { spacing: { before: 120, after: 120, line: 264 } } }),
  p("Un hallazgo relevante es que **la regla de brillo le gana a todo en prueba** (costo 511 y exactitud 0.54), aunque en validación fue la peor (839, contra 679 de *siempre atender*). Esto no representa una señal de la emoción: el brillo del recorte depende de la luz, la cámara y el perro de cada sesión, y en S04 coincidió con las clases. Es la misma lección que deja el control con fuga."),
  h2("¿Por qué no funciona?"),
  vineta("**La red sí aprende cuando hay fuga.** Con los cuadros de S02 y S03 repartidos al azar alcanza un F1 de 0.85 (0.82 con ResNet-18); entre fechas, de 0.20 a 0.37. Es decir, lo que aprende es la sesión (luz, encuadre y postura del momento), no la expresión."),
  vineta("**Reconoce al perro y al día, no la emoción** (figura 4). En una PCA de 3 componentes de sus 256 rasgos, 15 vecinos adivinan el perro el 71 % de las veces (azar 29 %) y la sesión el 56 % (mayoritaria 41 %), pero la emoción solo el 29 %, menos que decir siempre la más común (46 %)."),
  vineta("**Ni una red preentrenada ni una persona encuentran la señal.** La ResNet-18 congelada se queda en 0.35 a 0.37 entre fechas, y el segundo etiquetador da un kappa de 0.05."),
  vineta("**La raza no ayuda.** La cara chata y el pelo largo tapan los ojos y las orejas, que son las señales que reportan Bremhorst y colaboradores."),
);

add(
  h1("5. La aplicación"),
  textoConFigura([
    p("La aplicación corre con Gradio en mi computadora (`app/app.py`) y también se abre desde el celular en la misma red, como se ve en el video. Quien la usa toma la foto con la cámara o la sube, toca la cara del perro para centrar el recuadro y pulsa «Analizar». Como resultado recibe la clase más probable, P(frustración) con el umbral de 0.23 marcado, la decisión (atender o sin alerta) y el tiempo de respuesta: **de 15 a 30 ms por caso** (la primera, al arrancar, unos 150 ms)."),
    p("Además, usa la misma función de predicción que el notebook y rechaza, sin dar clase, las imágenes de menos de 48 px, las muy oscuras (brillo medio menor a 25) y las de confianza menor a 0.39. Con 10 entradas atípicas (de 1 x 1 a 6000 x 4000 px, e incluso un archivo que no es imagen) no se cae, y la más lenta tardó 0.28 s."),
  ], imagen("app_resultado.png", 150, 187),
  "Figura 5. Ejemplo de validación (Moka, contexto de frustración): la clase más probable es neutral, pero P(frustración) alcanza el umbral y la decisión es **atender**.", [6660, 2700]),
  enlaceEntrega(),
);

add(
  h1("6. Análisis de errores"),
  textoConFigura([
    p("Al revisar los 20 errores más confiados de la prueba identifiqué que eran cuadros seguidos de solo seis ensayos (17 de Teo). Por esta razón, decidí tomar el error más confiado de **cada ensayo** y elegir 20 que cubrieran los cinco perros, las dos cámaras y los tres tipos de confusión, con un script que solo lee las predicciones guardadas."),
    p("Posteriormente, al revisar cada recorte, se agruparon en seis tipos (figura 6 y tabla 3). En su mayoría son caras que ni una persona leería con facilidad: pelo negro sin contraste, imagen movida o un perro quieto cuya etiqueta sale del reloj y no de un cambio visible."),
  ], imagen("errores_prueba_20.png", 165, 160),
  "Figura 6. Los 20 errores, ordenados por grupo (A a F); la confianza va de 0.40 a 0.51.", [6460, 2900]),
  titTabla("Tabla 3. Los 20 errores por tipo de falla (12 anticipación → neutral, 7 frustración → neutral, 1 frustración → anticipación)."),
  tabla([
    ["Tipo de falla", "Casos", "Hipótesis de la causa y siguiente medición"],
    ["A. Pelo negro: ojos y boca no se distinguen (Inés, Patricio)", "7", "A 112 px la cara es una mancha oscura sin contraste. Medir la exactitud por perro con recortes de 224 px."],
    ["B. Imagen movida o cabeza girada", "4", "El perro se mueve al bajar el plato y los aumentos no simulan desenfoque. Medir el error según la nitidez."],
    ["C. Recorte descentrado (Miguel)", "2", "El seguimiento se corrió y el fondo ocupa medio recorte. Rehacerlos a mano y comparar."],
    ["D. Cara quieta, igual que en neutral: etiqueta ambigua (Teo)", "4", "Teo espera quieto: la etiqueta sale del reloj, no de un cambio visible. Etiquetarlos a ciegas."],
    ["E. Señal visible pero sutil (Moka)", "2", "Se ven la mirada al plato y la boca entreabierta, pero son pocos píxeles. Grad-CAM de estos casos."],
    ["F. Frustración tomada por anticipación (Moka)", "1", "Cerca de t0 + 5 las dos condiciones se parecen; el corte es una convención. Exactitud por segundo."],
  ], [2900, 760, 5700], { alinear: ["l", "c", "l"], tam: 19, partir: true }),
  tras(),
);

add(
  h1("7. Fuera de dominio"),
  p("Se probaron 10 entradas que no corresponden a la cara de uno de los cinco perros, utilizando la misma función de predicción de la aplicación. El umbral de rechazo (confianza menor a 0.39, el percentil 5 de validación) **solo rechaza 2**, como se observa en la tabla 4."),
  titTabla("Tabla 4. Entradas fuera de dominio (8 de Wikimedia Commons con licencia libre y 2 del autor; créditos en data/ood/fuentes.md)."),
  tabla([
    ["Entrada", "Debería", "Responde", "Confianza"],
    ["Un gato", "rechazar", "anticipación", "0.48"],
    ["Peluche de perro", "rechazar", "neutral", "0.45"],
    ["Perro de otra raza (Labrador)", "rechazar o baja confianza", "neutral", "0.48"],
    ["Foto de un Shih Tzu en una pantalla", "rechazar", "neutral", "0.47"],
    ["Una persona", "rechazar", "neutral", "0.50"],
    ["Perro dormido", "neutral o baja confianza", "neutral", "0.43"],
    ["Teo de espaldas", "rechazar", "neutral", "0.44"],
    ["Foto muy oscura", "rechazar", "neutral", "0.45"],
    ["Dos perros juntos", "rechazar", "**rechaza**", "0.37"],
    ["Dibujo de un perro", "rechazar", "**rechaza**", "0.39"],
  ], [3500, 2500, 1900, 1460], { alinear: ["l", "l", "l", "c"], tam: 19, partir: true }),
  tras(),
  p("La confianza casi no varía (0.37 a 0.50 en estas entradas y cerca de 0.5 en caras reales); por ello, considero que haría falta un filtro previo que verifique que hay una cara de perro de frente."),
);

add(
  h1("8. Bienestar animal, límites y qué invalidaría la aplicación en producción"),
  p("El protocolo cuidó el bienestar animal en todo momento: frustración leve (10 s), correa puesta y premio al final de cada ensayo. Con base en los resultados, **la aplicación no debe usarse para decidir si atender a un perro.** En prueba no supera de forma útil a *siempre atender*, y la decisión más segura para el bienestar sigue siendo atender. Tampoco sirve con otros perros, otra cámara, luz o cuarto (depende de la sesión), con caras de perfil o tapadas, ni fuera del protocolo, ya que el contexto provocado hace más probable la emoción, pero no la garantiza."),
  p("**¿Qué haría falta?** Más sesiones en días y luces distintas, para que la red no pueda apoyarse en la sesión; esperas de frustración más largas, si el bienestar lo permite; y quizá una raza de cara menos tapada, ya que no se mide cuánto se pierde por la cara chata."),
  h1("Conclusión"),
  p("En conclusión, Moka cumple como aplicación: recibe un caso nuevo, responde en milisegundos con la clase, la probabilidad y el umbral, y rechaza algunas entradas que no reconoce; sin embargo, el modelo no distingue la emoción entre días. Desde mi experiencia en implementaciones de sistemas de ejecución de manufactura (MES), cuando el dato no refleja lo que ocurre en la operación, cualquier sistema nuevo solo automatiza el error; aquí la etiqueta refleja el contexto y no la cara, y la red aprendió justo eso. Como reflexión final, esta práctica me permitió entender que un buen resultado en validación no garantiza que el modelo haya aprendido lo que se buscaba, y que son los controles (partición por fecha, fuga deliberada, segundo etiquetador y baselines) los que explican por qué decide lo que decide."),
);

// ---------------------------------------------------------------- documento
const doc = new Document({
  creator: "Edgar Coronel",
  title: "Moka: emociones en la cara de mis perros",
  description: "Práctica 1, ITI5513 Inteligencia Artificial",
  styles: {
    default: { document: { run: { font: FUENTE, size: 22, color: "1F242B" } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", next: "Normal",
        run: { font: FUENTE, size: 40, bold: true, color: C.pizarra },
        paragraph: { spacing: { before: 0, after: 80 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FUENTE, size: 28, bold: true, color: C.naranjaOsc },
        paragraph: { spacing: { before: 280, after: 100 }, keepNext: true, keepLines: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FUENTE, size: 23, bold: true, color: C.pizarra },
        paragraph: { spacing: { before: 180, after: 60 }, keepNext: true, keepLines: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: "vinetas", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•",
    alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 260 } } } }] }] },
  sections: [{
    properties: { page: { pageNumbers: { start: 1 }, size: { width: 12240, height: 15840 },
      margin: { top: 1440, right: 1440, bottom: 1300, left: 1440, footer: 600 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [new TextRun({ text: "Moka · Práctica 1 · ", size: 17, color: C.gris }),
        new TextRun({ children: [PageNumber.CURRENT], size: 17, color: C.gris })] })] }) },
    children: cuerpo,
  }],
});

const salida = path.join(REPO, "reports", "reporte", "Moka_reporte.docx");
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(salida, b); console.log("->", salida); });
