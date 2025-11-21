import os
import csv
from typing import List, Sequence
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from datetime import date
from io import BytesIO
from flask import abort  
from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm


from mi_modelo import obtener_todos

RUTA_REPORTES = "static"
os.makedirs(RUTA_REPORTES, exist_ok=True)



_STYLES = getSampleStyleSheet()
_BODY = ParagraphStyle(
    "BodySmall",
    parent=_STYLES["BodyText"],
    fontName="Helvetica",
    fontSize=9,
    leading=11,
)
_TITLE = _STYLES["Title"]

_WEIGHT_HINTS = {
    "Nombre": 2.0,
    "Usuario": 2.0,
    "Descripción": 2.2,
    "Equipo": 1.6,
    "Empresa": 1.2,
    "Modelo": 1.3,
    "MAC": 1.3,
    "IP": 1.1,
    "Fecha registro": 1.1,
    "Compra": 1.1,
    "Vence": 1.1,
    "Marca": 1.0,
    "Serie": 1.0,
    "Área": 1.0,
    "Estado": 1.0,
    "Dominio": 0.9,
    "Symantec": 0.9,
    "BitLocker": 0.9,
    "Internet": 0.9,
}


def _p(text) -> Paragraph:
    if text is None:
        text = ""
    return Paragraph(str(text), _BODY)


def _col_widths(titulos: Sequence[str], page_width: float) -> List[float]:
    weights = [_WEIGHT_HINTS.get(t, 1.0) for t in titulos]
    total = sum(weights) if sum(weights) > 0 else len(titulos)
    return [page_width * (w / total) for w in weights]


def _crear_tabla_pdf(nombre: str, titulos: Sequence[str], filas: Sequence[Sequence]) -> SimpleDocTemplate:
    pdf_path = os.path.join(RUTA_REPORTES, f"reporte_{nombre}.pdf")
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=18,
        rightMargin=18,
        topMargin=24,
        bottomMargin=24,
    )

    elementos = [Paragraph(f"Reporte de {nombre.capitalize()}", _TITLE), Spacer(1, 8)]
    data = [list(titulos)] + [[_p(c) for c in fila] for fila in filas]

    page_w, _ = letter
    content_w = page_w - (doc.leftMargin + doc.rightMargin)
    col_widths = _col_widths(titulos, content_w)

    tabla = Table(data, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.gray),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey]),
    ]
    left_titles = {"Nombre", "Usuario", "Descripción", "Equipo", "Modelo"}
    for idx, t in enumerate(titulos):
        if t in left_titles:
            style_cmds.append(("ALIGN", (idx, 1), (idx, -1), "LEFT"))

    tabla.setStyle(TableStyle(style_cmds))
    elementos.append(tabla)
    doc.build(elementos)
    return doc


# ---------- util CSV ----------

def _crear_csv(nombre: str, titulos: Sequence[str], filas: Sequence[Sequence]) -> None:
    csv_path = os.path.join(RUTA_REPORTES, f"reporte_{nombre}.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(titulos)
        for fila in filas:
            w.writerow(["" if c is None else c for c in fila])


# ===== EQUIPOS =====
def generar_reporte_pdf_equipos():
    equipos = obtener_todos("equipos")
    titulos = ["Empresa","Nombre","Marca","Modelo","Usuario","Dominio","Symantec","BitLocker","Internet","Fecha registro"]
    filas = [
        [e[17] or "N/A", e[1] or "", e[5] or "", e[6] or "", e[9] or "",
         e[11] or "No", e[12] or "No", e[13] or "No", e[14] or "No", (e[16] or "")[:10]]
        for e in equipos
    ]
    _crear_tabla_pdf("equipos", titulos, filas)


def generar_reporte_csv_equipos():
    equipos = obtener_todos("equipos")
    titulos = ["Empresa","Nombre","Marca","Modelo","Usuario","Dominio","Symantec","BitLocker","Internet","Fecha registro"]
    filas = [
        [e[17] or "N/A", e[1] or "", e[5] or "", e[6] or "", e[9] or "",
         e[11] or "No", e[12] or "No", e[13] or "No", e[14] or "No", (e[16] or "")[:10]]
        for e in equipos
    ]
    _crear_csv("equipos", titulos, filas)


# ===== IMPRESORAS =====
def generar_reporte_pdf_impresoras():
    datos = obtener_todos("impresoras")
    titulos = ["Marca","Modelo","MAC","IP","Serie","Área"]
    filas = [[d[1] or "", d[2] or "", d[3] or "", d[4] or "", d[5] or "", d[6] or ""] for d in datos]
    _crear_tabla_pdf("impresoras", titulos, filas)


def generar_reporte_csv_impresoras():
    datos = obtener_todos("impresoras")
    titulos = ["Marca","Modelo","MAC","IP","Serie","Área"]
    filas = [[d[1] or "", d[2] or "", d[3] or "", d[4] or "", d[5] or "", d[6] or ""] for d in datos]
    _crear_csv("impresoras", titulos, filas)


# ===== CÁMARAS =====
def generar_reporte_pdf_camaras():
    datos = obtener_todos("camaras")
    titulos = ["Marca","Modelo","MAC","IP","Serie","Ubicación","Estado"]
    filas = [[d[1] or "", d[2] or "", d[3] or "", d[4] or "", d[5] or "", d[6] or "", d[7] or ""] for d in datos]
    _crear_tabla_pdf("camaras", titulos, filas)


def generar_reporte_csv_camaras():
    datos = obtener_todos("camaras")
    titulos = ["Marca","Modelo","MAC","IP","Serie","Ubicación","Estado"]
    filas = [[d[1] or "", d[2] or "", d[3] or "", d[4] or "", d[5] or "", d[6] or "", d[7] or ""] for d in datos]
    _crear_csv("camaras", titulos, filas)


# ===== OTROS =====
def generar_reporte_pdf_otros():
    datos = obtener_todos("otros")
    titulos = ["Nombre","Área","IP","Marca","Modelo","Serie","Descripción"]
    filas = [[d[7] or (d[2] or ""), d[6] or "", d[4] or "", d[1] or "", d[2] or "", d[5] or "", d[8] or ""] for d in datos]
    _crear_tabla_pdf("otros", titulos, filas)


def generar_reporte_csv_otros():
    datos = obtener_todos("otros")
    titulos = ["Nombre","Área","IP","Marca","Modelo","Serie","Descripción"]
    filas = [[d[7] or (d[2] or ""), d[6] or "", d[4] or "", d[1] or "", d[2] or "", d[5] or "", d[8] or ""] for d in datos]
    _crear_csv("otros", titulos, filas)


def _wrap_text(text, max_chars=95):
    """
    Envuelve texto largo en líneas de máximo `max_chars` caracteres
    para dibujarlo con drawString.
    """
    if not text:
        return []

    words = text.split()
    lines = []
    current = []

    for w in words:
        # +1 por el espacio
        if sum(len(x) for x in current) + len(current) + len(w) > max_chars:
            lines.append(" ".join(current))
            current = [w]
        else:
            current.append(w)

    if current:
        lines.append(" ".join(current))
    return lines


# pdfs.py — generación de reportes PDF/CSV y Acuerdo de Responsabilidad "premium"

import os
import csv
from typing import List, Sequence
from datetime import date
from io import BytesIO

from reportlab.lib.pagesizes import letter, LETTER
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
)
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY

from mi_modelo import obtener_todos

RUTA_REPORTES = "static"
os.makedirs(RUTA_REPORTES, exist_ok=True)

# ---------- util PDF para reportes de tablas ----------

_STYLES = getSampleStyleSheet()
_BODY = ParagraphStyle(
    "BodySmall",
    parent=_STYLES["BodyText"],
    fontName="Helvetica",
    fontSize=9,
    leading=11,
)
_TITLE = _STYLES["Title"]

_WEIGHT_HINTS = {
    "Nombre": 2.0,
    "Usuario": 2.0,
    "Descripción": 2.2,
    "Equipo": 1.6,
    "Empresa": 1.2,
    "Modelo": 1.3,
    "MAC": 1.3,
    "IP": 1.1,
    "Fecha registro": 1.1,
    "Compra": 1.1,
    "Vence": 1.1,
    "Marca": 1.0,
    "Serie": 1.0,
    "Área": 1.0,
    "Estado": 1.0,
    "Dominio": 0.9,
    "Symantec": 0.9,
    "BitLocker": 0.9,
    "Internet": 0.9,
}


def _p(text) -> Paragraph:
    if text is None:
        text = ""
    return Paragraph(str(text), _BODY)


def _col_widths(titulos: Sequence[str], page_width: float) -> List[float]:
    weights = [_WEIGHT_HINTS.get(t, 1.0) for t in titulos]
    total = sum(weights) if sum(weights) > 0 else len(titulos)
    return [page_width * (w / total) for w in weights]


def _crear_tabla_pdf(
    nombre: str, titulos: Sequence[str], filas: Sequence[Sequence]
) -> SimpleDocTemplate:
    pdf_path = os.path.join(RUTA_REPORTES, f"reporte_{nombre}.pdf")
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=18,
        rightMargin=18,
        topMargin=24,
        bottomMargin=24,
    )

    elementos = [Paragraph(f"Reporte de {nombre.capitalize()}", _TITLE), Spacer(1, 8)]
    data = [list(titulos)] + [[_p(c) for c in fila] for fila in filas]

    page_w, _ = letter
    content_w = page_w - (doc.leftMargin + doc.rightMargin)
    col_widths = _col_widths(titulos, content_w)

    tabla = Table(data, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.gray),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey]),
    ]
    left_titles = {"Nombre", "Usuario", "Descripción", "Equipo", "Modelo"}
    for idx, t in enumerate(titulos):
        if t in left_titles:
            style_cmds.append(("ALIGN", (idx, 1), (idx, -1), "LEFT"))

    tabla.setStyle(TableStyle(style_cmds))
    elementos.append(tabla)
    doc.build(elementos)
    return doc


# ---------- util CSV ----------

def _crear_csv(nombre: str, titulos: Sequence[str], filas: Sequence[Sequence]) -> None:
    csv_path = os.path.join(RUTA_REPORTES, f"reporte_{nombre}.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(titulos)
        for fila in filas:
            w.writerow(["" if c is None else c for c in fila])


# ===== EQUIPOS =====

def generar_reporte_pdf_equipos():
    equipos = obtener_todos("equipos")
    titulos = [
        "Empresa",
        "Nombre",
        "Marca",
        "Modelo",
        "Usuario",
        "Dominio",
        "Symantec",
        "BitLocker",
        "Internet",
        "Fecha registro",
    ]
    filas = [
        [
            e[17] or "N/A",
            e[1] or "",
            e[5] or "",
            e[6] or "",
            e[9] or "",
            e[11] or "No",
            e[12] or "No",
            e[13] or "No",
            e[14] or "No",
            (e[16] or "")[:10],
        ]
        for e in equipos
    ]
    _crear_tabla_pdf("equipos", titulos, filas)


def generar_reporte_csv_equipos():
    equipos = obtener_todos("equipos")
    titulos = [
        "Empresa",
        "Nombre",
        "Marca",
        "Modelo",
        "Usuario",
        "Dominio",
        "Symantec",
        "BitLocker",
        "Internet",
        "Fecha registro",
    ]
    filas = [
        [
            e[17] or "N/A",
            e[1] or "",
            e[5] or "",
            e[6] or "",
            e[9] or "",
            e[11] or "No",
            e[12] or "No",
            e[13] or "No",
            e[14] or "No",
            (e[16] or "")[:10],
        ]
        for e in equipos
    ]
    _crear_csv("equipos", titulos, filas)


# ===== IMPRESORAS =====

def generar_reporte_pdf_impresoras():
    datos = obtener_todos("impresoras")
    titulos = ["Marca", "Modelo", "MAC", "IP", "Serie", "Área"]
    filas = [
        [d[1] or "", d[2] or "", d[3] or "", d[4] or "", d[5] or "", d[6] or ""]
        for d in datos
    ]
    _crear_tabla_pdf("impresoras", titulos, filas)


def generar_reporte_csv_impresoras():
    datos = obtener_todos("impresoras")
    titulos = ["Marca", "Modelo", "MAC", "IP", "Serie", "Área"]
    filas = [
        [d[1] or "", d[2] or "", d[3] or "", d[4] or "", d[5] or "", d[6] or ""]
        for d in datos
    ]
    _crear_csv("impresoras", titulos, filas)


# ===== CÁMARAS =====

def generar_reporte_pdf_camaras():
    datos = obtener_todos("camaras")
    titulos = ["Marca", "Modelo", "MAC", "IP", "Serie", "Ubicación", "Estado"]
    filas = [
        [
            d[1] or "",
            d[2] or "",
            d[3] or "",
            d[4] or "",
            d[5] or "",
            d[6] or "",
            d[7] or "",
        ]
        for d in datos
    ]
    _crear_tabla_pdf("camaras", titulos, filas)


def generar_reporte_csv_camaras():
    datos = obtener_todos("camaras")
    titulos = ["Marca", "Modelo", "MAC", "IP", "Serie", "Ubicación", "Estado"]
    filas = [
        [
            d[1] or "",
            d[2] or "",
            d[3] or "",
            d[4] or "",
            d[5] or "",
            d[6] or "",
            d[7] or "",
        ]
        for d in datos
    ]
    _crear_csv("camaras", titulos, filas)


# ===== OTROS =====

def generar_reporte_pdf_otros():
    datos = obtener_todos("otros")
    titulos = ["Nombre", "Área", "IP", "Marca", "Modelo", "Serie", "Descripción"]
    filas = [
        [
            d[7] or (d[2] or ""),
            d[6] or "",
            d[4] or "",
            d[1] or "",
            d[2] or "",
            d[5] or "",
            d[8] or "",
        ]
        for d in datos
    ]
    _crear_tabla_pdf("otros", titulos, filas)


def generar_reporte_csv_otros():
    datos = obtener_todos("otros")
    titulos = ["Nombre", "Área", "IP", "Marca", "Modelo", "Serie", "Descripción"]
    filas = [
        [
            d[7] or (d[2] or ""),
            d[6] or "",
            d[4] or "",
            d[1] or "",
            d[2] or "",
            d[5] or "",
            d[8] or "",
        ]
        for d in datos
    ]
    _crear_csv("otros", titulos, filas)


# ==========================
# ACUERDO DE RESPONSABILIDAD 
# ==========================

def _wrap_text(text, max_chars=95):
    """
    Envuelve texto largo en líneas de máximo `max_chars` caracteres
    para dibujarlo con drawString.
    """
    if not text:
        return []

    words = text.split()
    lines = []
    current = []

    for w in words:
        # +1 por el espacio
        if sum(len(x) for x in current) + len(current) + len(w) > max_chars:
            lines.append(" ".join(current))
            current = [w]
        else:
            current.append(w)

    if current:
        lines.append(" ".join(current))
    return lines


def _draw_paragraph(c, text, x, y, max_chars=95, leading=13, font="Helvetica", size=9):
    """
    Dibuja un párrafo con salto de línea automático.
    Regresa la coordenada Y final (por si quieres seguir escribiendo debajo).
    """
    c.setFont(font, size)
    for line in _wrap_text(text, max_chars=max_chars):
        c.drawString(x, y, line)
        y -= leading
    return y


def generar_acuerdo_responsabilidad(equipo_row):
    """
    Genera el PDF de ACUERDO DE RESPONSABILIDAD para un equipo/usuario.

    Mapea columnas de 'equipos':
      0  -> id
      1  -> nombre del equipo
      4  -> IP
      5  -> marca
      6  -> modelo
      7  -> número de serie
      9  -> usuario asignado (nombre completo)
      10 -> puesto/área
    Ajusta los índices si tu tabla tiene otro orden.
    """

    nombre_empleado = (equipo_row[9] or "").strip() if len(equipo_row) > 9 else ""
    puesto_area     = (equipo_row[10] or "").strip() if len(equipo_row) > 10 else ""
    nombre_equipo   = (equipo_row[1] or "").strip() if len(equipo_row) > 1 else ""
    marca           = (equipo_row[5] or "").strip() if len(equipo_row) > 5 else ""
    modelo          = (equipo_row[6] or "").strip() if len(equipo_row) > 6 else ""
    serie           = (equipo_row[7] or "").strip() if len(equipo_row) > 7 else ""
    ip_equipo       = (equipo_row[4] or "").strip() if len(equipo_row) > 4 else ""

    tipo_marca_modelo = f"{nombre_equipo} / {marca} {modelo}".strip()
    hoy_str = date.today().strftime("%Y-%m-%d")

    accesorios_entregados = ""
    software_instalado = ""

    # === 2. Crear canvas 
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=LETTER)
    width, height = LETTER

    margin_x = 2 * cm
    y = height - 2 * cm

    # Banda superior 
    header_height = 2.2 * cm
    c.setFillColorRGB(0.05, 0.08, 0.16)  #color del encabezado
    c.rect(0, height - header_height, width, header_height, fill=1, stroke=0)

    c.setFillColor(colors.whitesmoke)
    c.setFont("Helvetica-Bold", 13)
    c.drawCentredString(
        width / 2,
        height - header_height / 2 + 4,
        "ACUERDO DE RESPONSABILIDAD Y REGLAMENTO DE USO DE EQUIPOS"
    )
    c.setFont("Helvetica", 9)
    c.drawCentredString(
        width / 2,
        height - header_height / 2 - 8,
        "Área de Sistemas · Silicatos Especiales S.A. de C.V."
    )

    c.setFillColor(colors.black)
    y = height - header_height - 18

    # Línea debajo del encabezado
    c.setStrokeColorRGB(0.6, 0.6, 0.6)
    c.setLineWidth(0.5)
    c.line(margin_x, y, width - margin_x, y)
    y -= 18

    # === 3. Datos del empleado
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin_x, y, "1. Datos del empleado")
    y -= 16

    c.setFont("Helvetica", 9)
    c.drawString(
        margin_x,
        y,
        f"Nombre completo: {nombre_empleado or '____________________________'}"
    )
    y -= 13
    c.drawString(
        margin_x,
        y,
        f"Puesto/Área: {puesto_area or '____________________________'}"
    )
    y -= 13
    c.drawString(margin_x, y, f"Fecha de firma: {hoy_str}")
    y -= 20

    c.setLineWidth(0.4)
    c.line(margin_x, y, width - margin_x, y)
    y -= 16

    # === 4. Objeto del acuerdo
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin_x, y, "2. Objeto del acuerdo")
    y -= 14

    texto_objeto = (
        "Este documento establece los lineamientos, obligaciones y responsabilidades del empleado "
        "respecto al uso, resguardo y devolución del equipo de cómputo, dispositivos periféricos, "
        "software, accesos a sistemas informáticos y a la red interna e Internet propiedad de "
        "Silicatos Especiales S.A. de C.V. El monitoreo del uso de los equipos, accesos y red se "
        "realiza exclusivamente con fines de seguridad, mantenimiento, control operativo y "
        "cumplimiento normativo, conforme a la legislación aplicable sobre protección de datos "
        "personales."
    )
    y = _draw_paragraph(c, texto_objeto, margin_x, y, max_chars=100, leading=12, size=9)
    y -= 12

    c.line(margin_x, y, width - margin_x, y)
    y -= 16

    # === 5. Definiciones ===
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin_x, y, "3. Definiciones")
    y -= 14

    definiciones = [
        "Equipo: Cualquier dispositivo de cómputo, accesorio, periférico o software asignado por la empresa.",
        "Red interna: Infraestructura tecnológica de la empresa que permite la comunicación, "
        "operación y acceso a sistemas internos.",
        "Información confidencial: Todo dato, archivo, documento o conocimiento generado o "
        "administrado por la empresa que no es público y cuyo uso indebido pueda afectar sus operaciones.",
    ]
    c.setFont("Helvetica", 9)
    for defin in definiciones:
        y = _draw_paragraph(c, f"• {defin}", margin_x, y, max_chars=100, leading=11, size=9)
        y -= 3

    y -= 6
    c.line(margin_x, y, width - margin_x, y)
    y -= 16

    # === 6. Equipo asignado ===
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin_x, y, "4. Equipo asignado")
    y -= 14

    c.setFont("Helvetica", 9)
    c.drawString(
        margin_x,
        y,
        f"• Tipo / Marca / Modelo: {tipo_marca_modelo or '____________________________'}"
    )
    y -= 12
    c.drawString(
        margin_x,
        y,
        f"• Número de serie: {serie or '____________________________'}"
    )
    y -= 12
    c.drawString(
        margin_x,
        y,
        f"• IP asignada: {ip_equipo or '____________________________'}"
    )
    y -= 12
    c.drawString(
        margin_x,
        y,
        f"• Accesorios entregados: {accesorios_entregados or '____________________________'}"
    )
    y -= 12
    c.drawString(
        margin_x,
        y,
        f"• Software instalado: {software_instalado or '____________________________'}"
    )
    y -= 20

    # Helper para saltos de página
    def check_page_space(actual_y, needed=80):
        if actual_y < needed:
            c.showPage()
            # Redibujo encabezado “ligero” en siguientes páginas
            header_h = 1.5 * cm
            c.setFillColorRGB(0.05, 0.08, 0.16)
            c.rect(0, height - header_h, width, header_h, fill=1, stroke=0)
            c.setFillColor(colors.whitesmoke)
            c.setFont("Helvetica-Bold", 10)
            c.drawCentredString(
                width / 2,
                height - header_h / 2 + 2,
                "Acuerdo de responsabilidad - Continuación"
            )
            c.setFillColor(colors.black)
            new_y = height - header_h - 18
            return new_y
        return actual_y

    # === 7. Obligaciones y responsabilidades ===
    y = check_page_space(y, needed=160)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin_x, y, "5. Obligaciones y responsabilidades del empleado")
    y -= 14

    bloques = [
        (
            "Uso y resguardo del equipo",
            [
                "1. Hacer uso del equipo únicamente para fines laborales relacionados con su puesto.",
                "2. Mantener el equipo en buen estado físico y de funcionamiento.",
                "3. Reportar de inmediato cualquier anomalía, pérdida o daño al Departamento de Sistemas.",
                "4. Informar al área de Sistemas si el equipo es reubicado.",
            ],
        ),
        (
            "Seguridad informática y red interna",
            [
                "5. Solo se accederá a sistemas e información autorizada.",
                "6. No instalar software no autorizado ni modificar configuraciones de seguridad.",
                "7. Reportar de inmediato incidentes de seguridad (virus, intrusiones, accesos indebidos).",
                "8. Mantener en secreto las claves de acceso y ser responsable de los accesos realizados con ellas.",
                "9. Cerrar sesión al ausentarse y apagar la computadora al término de la jornada, fines de semana o vacaciones.",
                "10. Mantener protegidas las computadoras contra virus con las herramientas proporcionadas por la empresa.",
                "11. No conectar módems u otros equipos ajenos a la empresa sin autorización escrita.",
                "12. En caso de robo, reportar inmediatamente al área correspondiente.",
            ],
        ),
        (
            "Internet y correo electrónico",
            [
                "13. La empresa puede bloquear o limitar el acceso a sitios no relacionados con la actividad laboral.",
                "14. No acceder, descargar o compartir material ofensivo, ilegal o que viole derechos de autor.",
                "15. Usar únicamente el correo electrónico institucional para fines comerciales de la empresa.",
                "16. No utilizar correos personales (Hotmail, Yahoo, Gmail, etc.) en los equipos de la empresa.",
                "17. No enviar cadenas, rumores, publicidad no solicitada, felicitaciones, avisos de virus u otros mensajes sin valor laboral.",
                "18. No ejecutar programas o archivos de personas externas por riesgo de virus o malware.",
            ],
        ),
        (
            "Redes sociales y nuevas tecnologías",
            [
                "19. Se reconoce el uso de redes sociales, pero sin afectar las responsabilidades laborales.",
                "20. No utilizarlas para actividades que distraigan o interrumpan el trabajo.",
                "21. Pensar en la privacidad antes de publicar información propia, familiar o de la empresa.",
                "22. No compartir información privilegiada, documentos internos ni fotografías de empleados, clientes, áreas de trabajo o proveedores sin autorización.",
                "23. Notificar a la Dirección si medios de comunicación solicitan información relacionada con la empresa.",
                "24. Está prohibido usar servicios de almacenamiento en la nube no autorizados por el área de Sistemas; los sistemas autorizados son Bitrix, Asana y Canva. "
                "El uso de cualquier otra plataforma o servicio deberá contar con autorización expresa del responsable del área, del Departamento de Sistemas y de la Dirección General.",
            ],
        ),
        (
            "Confidencialidad y propiedad de la información",
            [
                "25. Transmitir información de manera veraz y completa.",
                "26. Verificar que la información ingresada en los sistemas de la empresa sea real y confiable.",
                "27. Guardar estricta confidencialidad de toda información reservada.",
                "28. Considerar confidencial cualquier información en caso de duda.",
                "29. Toda la información y conocimiento generado en la empresa es propiedad de Silicatos Especiales S.A. de C.V.",
                "30. Hacer uso responsable y profesional de la información de otros empleados.",
            ],
        ),
    ]

    for titulo, lineas in bloques:
        y = check_page_space(y, needed=120)
        c.setFont("Helvetica-Bold", 9.5)
        y = _draw_paragraph(c, titulo, margin_x, y, max_chars=100, leading=11, size=9.5)
        y -= 4
        c.setFont("Helvetica", 9)
        for linea in lineas:
            y = _draw_paragraph(c, linea, margin_x + 12, y, max_chars=100, leading=11, size=9)
        y -= 6

    # === 8. Alcances y sanciones ===
    y = check_page_space(y, needed=80)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin_x, y, "6. Alcances y sanciones")
    y -= 14

    texto_sanciones = (
        "El incumplimiento de este acuerdo y reglamento puede implicar:\n"
        "• Cancelación temporal o definitiva del acceso a la red.\n"
        "• Responsabilidad administrativa según el reglamento interno de la empresa.\n"
        "• Responsabilidad económica por pérdida, negligencia o daños ocasionados por mal uso.\n\n"
        "La empresa se reserva el derecho de monitorear el tráfico en la red, así como el contenido "
        "de los mensajes enviados y recibidos desde sus sistemas."
    )
    c.setFont("Helvetica", 9)
    for linea in texto_sanciones.split("\n"):
        y = _draw_paragraph(c, linea, margin_x, y, max_chars=100, leading=11, size=9)
    y -= 10

    # === 9. Vigencia ===
    y = check_page_space(y, needed=60)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin_x, y, "7. Vigencia")
    y -= 14

    texto_vigencia = (
        "Este acuerdo tendrá vigencia desde la fecha de firma y se mantendrá válido hasta la devolución "
        "del equipo asignado o la terminación de la relación laboral."
    )
    y = _draw_paragraph(c, texto_vigencia, margin_x, y, max_chars=100, leading=11, size=9)
    y -= 18

    # === 10. Reconocimiento de recepción y firmas ===
    y = check_page_space(y, needed=140)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin_x, y, "Reconocimiento de recepción:")
    y -= 14

    c.setFont("Helvetica", 9)
    texto_recon = (
        "Declaro haber recibido el equipo arriba descrito en buen estado y me comprometo a devolverlo "
        "en las mismas condiciones, salvo desgaste natural por uso laboral."
    )
    y = _draw_paragraph(c, texto_recon, margin_x, y, max_chars=100, leading=11, size=9)
    y -= 16

    c.drawString(margin_x, y, "Fecha de entrega del equipo: _______________________________")
    y -= 13
    c.drawString(margin_x, y, "Firma del empleado (recepción): _____________________________")
    y -= 18
    c.drawString(margin_x, y, "Fecha de devolución del equipo: _____________________________")
    y -= 13
    c.drawString(margin_x, y, "Firma del empleado (devolución): ____________________________")
    y -= 25

    c.drawString(margin_x, y, "Por parte del empleado")
    y -= 16
    c.drawString(
        margin_x,
        y,
        f"Nombre y firma: {nombre_empleado or '__________________________'}"
    )
    y -= 26

    c.drawString(margin_x, y, "Por parte de la empresa")
    y -= 16
    c.drawString(margin_x, y, "Encargado de Sistemas: ______________________________")
    y -= 16
    c.drawString(margin_x, y, "Firma y sello: ________________________________________")

    # === 11. Cerrar PDF ===
    c.showPage()
    c.save()
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes

