"""Pone la portada del template de la Anáhuac (primera página) delante del reporte generado por reporte_word.js.

Toma del template el bloque de la primera página (imágenes, figuras y la tabla de datos, que termina en su
propio salto de sección), cambia los textos, quita su encabezado y pie, y lo inserta al inicio del reporte con
sus imágenes, relaciones y estilos. Al cuerpo le pone el encabezado (materia y trabajo, con la línea naranja) y el
pie (fecha, título y el número de página en el cuadro naranja) del template, con sus textos cambiados y ajustados a
los márgenes de 1 in del reporte (el template usa 0.5 in). El template no va al repo (es un archivo de otra materia).

Uso:
    uv run python reports/reporte/poner_portada.py <template.docx> reports/reporte/Moka_reporte.docx
"""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

TEXTOS = [
    ("Neural Networks and SVM", "Inteligencia Artificial"),
    ("Students:", "Alumno:"),
    ("Marina García del Buey · Edgar E. Coronel Navarrete", "Edgar E. Coronel Navarrete"),
    ("IDs:", "ID:"),
    ("00260734 · 00629123", "00629123"),
    ("Parviz Foroughian", "Dr. José Gustavo Fuentes Cabrera"),
    ("Assignment:", "Trabajo:"),
    ("Mid-Term Report – Dream Team", "Práctica 1 – Moka: emociones en la cara de mis perros"),
]
ENCABEZADO = [
    ("<w:t>Class</w:t>", "<w:t>Materia</w:t>"),
    (": 10133_REDES NEURONALES Y MÁQUINAS DE SOPORTE.", ": ITI5513 INTELIGENCIA ARTIFICIAL."),
    ("MID-TERM", "PRÁCTICA 1"),
]
PIE = [
    ("NN &amp; SVM Midterm", "Moka: emociones en la cara de mis perros"),
    ("November 16, 2026", "30 de noviembre de 2026"),
]
# El template mide 7.5 in de ancho útil (márgenes de 0.5 in); el reporte, 6.5 in. Se acortan la línea del
# encabezado, su tabulador derecho y los cuadros de texto del pie en 1 in (914400 EMU, 1440 twips).
ANCHOS = {"6858000": "5943600", 'w:pos="10800"': 'w:pos="9360"',
          "6007735": str(6007735 - 914400), "6008034": str(6008034 - 914400)}
TIPOS = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif"}


def leer(z: zipfile.ZipFile, nombre: str) -> str:
    return z.read(nombre).decode("utf-8")


def main(template: Path, reporte: Path) -> None:
    with zipfile.ZipFile(template) as t:
        doc_t = leer(t, "word/document.xml")
        rels_t = leer(t, "word/_rels/document.xml.rels")
        estilos_t = leer(t, "word/styles.xml")
        cuerpo = doc_t.index("<w:body>") + len("<w:body>")
        fin = doc_t.rfind("<w:p ", 0, doc_t.index("NN vs. "))
        portada = doc_t[cuerpo:fin]
        raiz_t = re.search(r"<w:document\b[^>]*>", doc_t).group(0)
        encabezado = leer(t, "word/header2.xml")
        pie = leer(t, "word/footer2.xml")
        medios = {}
        for rid in sorted(set(re.findall(r'r:embed="([^"]+)"', portada))):
            destino = re.search(rf'Id="{rid}"[^>]*Target="([^"]+)"', rels_t) or \
                re.search(rf'Target="([^"]+)"[^>]*Id="{rid}"', rels_t)
            medios[rid] = (destino.group(1), t.read("word/" + destino.group(1)))

    # Textos de la portada
    for viejo, nuevo in TEXTOS:
        assert viejo in portada, viejo
        portada = portada.replace(viejo, nuevo)
    portada = re.sub(r"<w:t>Profes</w:t>(.*?)<w:t>s</w:t>(.*?)<w:t>or:</w:t>",
                     r"<w:t>Profesor:</w:t>\1<w:t></w:t>\2<w:t></w:t>", portada, count=1, flags=re.S)
    # Sin encabezado ni pie en la portada (el template los tenía de otra materia)
    portada = re.sub(r"<w:(header|footer)Reference [^>]*/>", "", portada)

    with zipfile.ZipFile(reporte) as r:
        archivos = {n: r.read(n) for n in r.namelist() if not n.endswith("/")}

    # Encabezado y pie del template en el cuerpo
    for viejo, nuevo in ENCABEZADO:
        assert viejo in encabezado, viejo
        encabezado = encabezado.replace(viejo, nuevo)
    for viejo, nuevo in PIE:
        assert viejo in pie, viejo
        pie = pie.replace(viejo, nuevo)
    # La fecha del pie estaba ligada a una propiedad de portada que el reporte no tiene (Word la dejaba vacía):
    # se quita el enlace y queda como fecha fija en español.
    pie = re.sub(r"<w:dataBinding [^>]*/>", "", pie)
    pie = re.sub(r'<w:date w:fullDate="[^"]*">.*?</w:date>',
                 '<w:date w:fullDate="2026-11-30T00:00:00Z"><w:dateFormat w:val="d \'de\' MMMM \'de\' yyyy"/>'
                 '<w:lid w:val="es-MX"/><w:storeMappedDataAs w:val="dateTime"/><w:calendar w:val="gregorian"/></w:date>',
                 pie, flags=re.S)
    # Los colores venían del tema del template (accent6 al 75 % = #E36C0A); el reporte usa otro tema, así que
    # se fijan en RGB para que la línea y el cuadro del número sigan naranjas.
    naranja = '<a:schemeClr val="accent6"><a:lumMod val="75000"/></a:schemeClr>'
    encabezado = encabezado.replace(naranja, '<a:srgbClr val="E36C0A"/>')
    pie = pie.replace(naranja, '<a:srgbClr val="E36C0A"/>')
    # Con los estilos del reporte la línea del encabezado queda pegada al texto: se baja 0.05 in.
    encabezado = encabezado.replace("<wp:posOffset>152400</wp:posOffset>", "<wp:posOffset>198120</wp:posOffset>")
    for viejo, nuevo in ANCHOS.items():
        encabezado, pie = encabezado.replace(viejo, nuevo), pie.replace(viejo, nuevo)
    archivos["word/headerAnahuac.xml"] = encabezado.encode()
    archivos["word/footerAnahuac.xml"] = pie.encode()

    # Imágenes con nombres e Id nuevos
    rels = archivos["word/_rels/document.xml.rels"].decode()
    for k, (rid, (ruta, datos)) in enumerate(medios.items(), 1):
        ext = ruta.rsplit(".", 1)[1].lower()
        nuevo_id, nombre = f"rIdPortada{k}", f"media/portada{k}.{ext}"
        archivos["word/" + nombre] = datos
        rels = rels.replace("</Relationships>",
                            f'<Relationship Id="{nuevo_id}" Type="http://schemas.openxmlformats.org/officeDocument/'
                            f'2006/relationships/image" Target="{nombre}"/></Relationships>')
        portada = portada.replace(f'r:embed="{rid}"', f'r:embed="{nuevo_id}"')
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
    rels = rels.replace("</Relationships>",
                        f'<Relationship Id="rIdEncAnahuac" Type="{rel}header" Target="headerAnahuac.xml"/>'
                        f'<Relationship Id="rIdPieAnahuac" Type="{rel}footer" Target="footerAnahuac.xml"/></Relationships>')
    archivos["word/_rels/document.xml.rels"] = rels.encode()

    # Documento: la raíz del template declara todos los espacios de nombres que usa la portada
    doc = archivos["word/document.xml"].decode()
    raiz_r = re.search(r"<w:document\b[^>]*>", doc).group(0)
    atributos = dict(re.findall(r'(\S+?)="([^"]*)"', raiz_r))
    atributos.update(dict(re.findall(r'(\S+?)="([^"]*)"', raiz_t)))  # unión: los del template y los propios
    raiz = "<w:document " + " ".join(f'{k}="{v}"' for k, v in atributos.items()) + ">"
    doc = doc.replace(raiz_r, raiz, 1)
    doc = doc.replace("<w:body>", "<w:body>" + portada, 1)
    # La última sección (el cuerpo) usa el encabezado y pie de la Anáhuac en lugar del pie de docx-js
    ultima = doc.rindex("<w:sectPr")
    cola = re.sub(r"<w:(header|footer)Reference [^>]*/>", "", doc[ultima:])
    cola = re.sub(r"(<w:sectPr\b[^>]*>)", r'\1<w:headerReference w:type="default" r:id="rIdEncAnahuac"/>'
                  r'<w:footerReference w:type="default" r:id="rIdPieAnahuac"/>', cola, count=1)
    doc = doc[:ultima] + cola
    archivos["word/document.xml"] = doc.encode()

    # Estilos que usa la portada
    estilos = archivos["word/styles.xml"].decode()
    for sid in ("BodyText", "TableGrid", "TableNormal"):
        if f'w:styleId="{sid}"' not in estilos:
            m = re.search(rf'<w:style [^>]*w:styleId="{sid}".*?</w:style>', estilos_t, re.S)
            estilos = estilos.replace("</w:styles>", m.group(0) + "</w:styles>")
    archivos["word/styles.xml"] = estilos.encode()

    # Tipos de contenido
    tipos = archivos["[Content_Types].xml"].decode()
    for ext, mime in TIPOS.items():
        if f'Extension="{ext}"' not in tipos:
            tipos = tipos.replace("<Types ", "<Types ", 1).replace(
                "</Types>", f'<Default Extension="{ext}" ContentType="{mime}"/></Types>')
    ct = "application/vnd.openxmlformats-officedocument.wordprocessingml."
    tipos = tipos.replace("</Types>",
                          f'<Override PartName="/word/headerAnahuac.xml" ContentType="{ct}header+xml"/>'
                          f'<Override PartName="/word/footerAnahuac.xml" ContentType="{ct}footer+xml"/></Types>')
    archivos["[Content_Types].xml"] = tipos.encode()

    with zipfile.ZipFile(reporte, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre in ["[Content_Types].xml"] + [n for n in archivos if n != "[Content_Types].xml"]:
            z.writestr(nombre, archivos[nombre])
    print(f"-> {reporte} con portada ({len(medios)} imágenes del template)")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
