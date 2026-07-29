import os
import sys
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_header_footer(self, page_count):
        self.saveState()
        
        # Header
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#475569"))
        self.drawString(36, 11 * inch - 25, "PROPUESTA COMERCIAL Y COTIZACIÓN DE SERVICIOS CONTABLES — DECLARACIÓN DE RENTA AG 2025")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(36, 11 * inch - 30, 8.5 * inch - 36, 11 * inch - 30)

        # Footer
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        footer_text = f"Página {self._pageNumber} de {page_count}"
        self.drawRightString(8.5 * inch - 36, 20, footer_text)
        self.drawString(36, 20, "Documento de Cotización de Honorarios Profesionales | Válido por 30 Días")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(36, 32, 8.5 * inch - 36, 32)
        
        self.restoreState()

def format_cop(amount):
    try:
        val = int(amount)
        return f"${val:,.0f} COP".replace(',', '.')
    except Exception:
        return str(amount)

def generate_client_quote_pdf(client_name, year, fixed_price, total_pts, level_name, selected_details, output_path, client_id="", advisor_name="", advisor_phone=""):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=40,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    primary_color = colors.HexColor("#0F172A") # Slate 900
    secondary_color = colors.HexColor("#0D9488") # Teal 600
    accent_sky = colors.HexColor("#0284c7")
    dark_gray = colors.HexColor("#334155")
    light_bg = colors.HexColor("#F8FAFC")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=primary_color,
        spaceAfter=2
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=secondary_color,
        spaceAfter=8
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11.5,
        leading=15,
        textColor=primary_color,
        spaceBefore=8,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=dark_gray,
        spaceAfter=4
    )

    table_header = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white,
        alignment=0
    )

    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=dark_gray
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=table_cell,
        fontName='Helvetica-Bold',
        textColor=primary_color
    )

    story = []

    # Title & Subtitle Header Block
    story.append(Paragraph("PROPUESTA DE SERVICIOS CONTABLES Y TRIBUTARIOS", title_style))
    story.append(Paragraph(f"Preparación y Firma de Declaración de Renta Persona Natural — Año Gravable {year} (Presentación 2026)", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=secondary_color, spaceBefore=0, spaceAfter=8))

    # Client & Quote Metadata Box
    date_str = datetime.now().strftime("%d/%m/%Y")
    client_str = f"<b>CLIENTE:</b> {client_name}"
    if client_id:
        client_str += f" (C.C./NIT: {client_id})"
    
    advisor_str = f"<b>ASESOR/CONTADOR:</b> {advisor_name}" if advisor_name else f"<b>FECHA DE EMISIÓN:</b> {date_str}"
    if advisor_name and advisor_phone:
        advisor_str += f" | Tel: {advisor_phone}"

    meta_data = [
        [
            Paragraph(client_str, table_cell_bold),
            Paragraph(advisor_str, table_cell_bold)
        ],
        [
            Paragraph(f"<b>AÑO GRAVABLE:</b> {year} (UVT 2025: $49.799 COP)", table_cell),
            Paragraph(f"<b>DIAGNÓSTICO:</b> {level_name} ({total_pts} Puntos) | Fecha: {date_str}", table_cell)
        ]
    ]

    meta_table = Table(meta_data, colWidths=[270, 270])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), light_bg),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E1")),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # PRECIO FIJO FINAL HIGHLIGHT CARD
    try:
        price_num = int(str(fixed_price).replace('$', '').replace('.', '').replace(' ', '').replace('COP', ''))
        half_price = int(price_num / 2)
        price_formatted = format_cop(price_num)
        half_formatted = format_cop(half_price)
    except Exception:
        price_formatted = str(fixed_price)
        half_formatted = "50% del valor total"

    price_box_data = [
        [
            Paragraph("<b>VALOR TOTAL HONORARIOS (PRECIO FIJO ACORDADO)</b>", ParagraphStyle('PTitle', parent=table_cell, fontName='Helvetica-Bold', fontSize=9, textColor=colors.HexColor("#065F46"))),
            Paragraph("<b>ESQUEMA DE PAGO DE HONORARIOS</b>", ParagraphStyle('STitle', parent=table_cell, fontName='Helvetica-Bold', fontSize=9, textColor=colors.HexColor("#1E3A8A")))
        ],
        [
            Paragraph(f"<font size=16 color='#047857'><b>{price_formatted}</b></font><br/><font size=8 color='#374151'>Tarifa fija integral. Sin costos ni sorpresas adicionales.</font>", table_cell),
            Paragraph(f"• <b>50% Anticipo ({half_formatted}):</b> A la entrega de soportes.<br/>• <b>50% Saldo ({half_formatted}):</b> A la entrega del Formulario 210 / 490.", table_cell)
        ]
    ]

    price_table = Table(price_box_data, colWidths=[270, 270])
    price_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, 1), colors.HexColor("#ECFDF5")),
        ('BACKGROUND', (1, 0), (1, 1), colors.HexColor("#EFF6FF")),
        ('BOX', (0, 0), (0, 1), 1.5, colors.HexColor("#10B981")),
        ('BOX', (1, 0), (1, 1), 1.5, colors.HexColor("#3B82F6")),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(price_table)
    story.append(Spacer(1, 10))

    # Section: Resumen de Diagnóstico del Cliente (10 Criterios)
    story.append(Paragraph("1. Resumen de Diagnóstico Tributario Evaluado", h1_style))
    
    diag_headers = ["N°", "Criterio Evaluado", "Condición Diagnosticada", "Puntos"]
    diag_table_data = [[Paragraph(f"<b>{h}</b>", table_header) for h in diag_headers]]
    
    if selected_details and isinstance(selected_details, list):
        for item in selected_details:
            diag_table_data.append([
                Paragraph(f"<b>{item.get('id', '')}</b>", table_cell_bold),
                Paragraph(item.get('criterion', ''), table_cell_bold),
                Paragraph(item.get('option', ''), table_cell),
                Paragraph(f"+{item.get('pts', 0)} pts", ParagraphStyle('PtC', parent=table_cell_bold, alignment=1))
            ])
    else:
        # Default placeholder rows if detail not passed
        diag_table_data.append([
            Paragraph("1-10", table_cell_bold),
            Paragraph("Evaluación Integral de 10 Criterios Tributarios", table_cell_bold),
            Paragraph(f"Perfil clasificado en {level_name}", table_cell),
            Paragraph(f"{total_pts} pts", ParagraphStyle('PtC', parent=table_cell_bold, alignment=1))
        ])

    diag_table = Table(diag_table_data, colWidths=[25, 175, 275, 65])
    diag_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), primary_color),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, light_bg]),
        ('PADDING', (0, 0), (-1, -1), 4),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(diag_table)
    story.append(Spacer(1, 10))

    # Section: Alcance de los Servicios Incluidos
    story.append(Paragraph("2. Alcance de los Servicios Incluidos en el Honorario Fijo", h1_style))
    scope_text = "• <b>Análisis Documental:</b> Revisión exógena DIAN AG 2025 y verificación de soportes bancarios/fiscales.<br/>" \
                 "• <b>Depuración Cédular:</b> Clasificación técnica en Cédulas (Trabajo, Capital, No Laborales, Pensiones, Dividendos).<br/>" \
                 "• <b>Optimización Tributaria:</b> Aplicación de beneficios legales (dependientes, medicina prepagada, aportes AFC/FVP, vivienda).<br/>" \
                 "• <b>Elaboración Formulario 210:</b> Diligenciamiento del borrador oficial de declaración de renta.<br/>" \
                 "• <b>Presentación y Firma Muisca:</b> Firma digital y presentación en plataforma de la DIAN.<br/>" \
                 "• <b>Recibo de Pago Formulario 490:</b> Emisión del cupón oficial para pago bancario en caso de resultar impuesto a cargo."
    story.append(Paragraph(scope_text, body_style))
    story.append(Spacer(1, 10))

    # Signatures & Commitment Box
    advisor_signature_label = f"<b>CONTADOR PÚBLICO / ASESOR TRIBUTARIO</b><br/>{advisor_name}" if advisor_name else "<b>CONTADOR PÚBLICO / ASESOR TRIBUTARIO</b>"
    if advisor_phone:
        advisor_signature_label += f"<br/>Tel: {advisor_phone}"
    advisor_signature_label += "<br/><br/>__________________________________<br/>Firma / Tarjeta Profesional"

    client_signature_label = f"<b>ACEPTACIÓN DEL CLIENTE</b><br/>{client_name}"
    if client_id:
        client_signature_label += f" (C.C./NIT: {client_id})"
    client_signature_label += "<br/><br/>__________________________________<br/>Firma / C.C."

    sig_data = [
        [
            Paragraph(client_signature_label, table_cell),
            Paragraph(advisor_signature_label, table_cell)
        ]
    ]
    sig_table = Table(sig_data, colWidths=[270, 270])
    sig_table.setStyle(TableStyle([
        ('PADDING', (0, 0), (-1, -1), 10),
        ('VALIGN', (0, 0), (-1, -1), 'BOTTOM'),
    ]))
    story.append(sig_table)

    doc.build(story, canvasmaker=NumberedCanvas)
    return output_path
