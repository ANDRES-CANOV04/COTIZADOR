import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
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
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(colors.HexColor("#475569"))
            self.drawString(36, 11 * inch - 25, "GUÍA DE TARIFAS Y HONORARIOS CONTABLES 2026 — DECLARACIÓN DE RENTA AG 2025")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(36, 11 * inch - 30, 8.5 * inch - 36, 11 * inch - 30)

        # Footer (all pages)
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        footer_text = f"Página {self._pageNumber} de {page_count}"
        self.drawRightString(8.5 * inch - 36, 20, footer_text)
        self.drawString(36, 20, "Documento Técnico Orientativo de Tarifas y Honorarios 2026 | Renta Persona Natural AG 2025")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(36, 32, 8.5 * inch - 36, 32)
        
        self.restoreState()

def create_pdf(filename="Tabla_de_Tarifas_Declaracion_Renta_Persona_Natural_AG2025.pdf"):
    downloads_path = r"C:\Users\andre\Downloads\Tabla_de_Tarifas_Declaracion_Renta_Persona_Natural_AG2025.pdf"
    
    # We build for both targets or primary downloads target
    targets = [filename, downloads_path]

    for target in targets:
        doc = SimpleDocTemplate(
            target,
            pagesize=letter,
            leftMargin=36,
            rightMargin=36,
            topMargin=40,
            bottomMargin=45
        )

        styles = getSampleStyleSheet()

        # Custom styles
        primary_color = colors.HexColor("#0F172A") # Slate 900
        secondary_color = colors.HexColor("#0D9488") # Teal 600
        dark_gray = colors.HexColor("#334155")
        light_bg = colors.HexColor("#F8FAFC")

        title_style = ParagraphStyle(
            'DocTitle',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=19,
            leading=23,
            textColor=primary_color,
            spaceAfter=3
        )

        subtitle_style = ParagraphStyle(
            'DocSubtitle',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=10.5,
            leading=14,
            textColor=secondary_color,
            spaceAfter=10
        )

        h1_style = ParagraphStyle(
            'Heading1_Custom',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=12.5,
            leading=16,
            textColor=primary_color,
            spaceBefore=10,
            spaceAfter=6
        )

        body_style = ParagraphStyle(
            'Body_Custom',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=8.5,
            leading=12.5,
            textColor=dark_gray,
            spaceAfter=5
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

        callout_text = ParagraphStyle(
            'CalloutText',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#1E293B")
        )

        story = []

        # Title & Subtitle Header Block
        story.append(Paragraph("TABLA DE TARIFAS Y CALCULADORA DE HONORARIOS 2026", title_style))
        story.append(Paragraph("Declaración de Renta Persona Natural — Año Gravable 2025 (UVT 2025: $49.799 COP)", subtitle_style))
        story.append(HRFlowable(width="100%", thickness=2, color=secondary_color, spaceBefore=0, spaceAfter=8))

        # Executive Summary Card / Rango de Mercado 2026
        summary_data = [
            [
                Paragraph("<b>VALOR MÍNIMO RECOMENDADO (2026)</b>", ParagraphStyle('MinTitle', parent=table_cell, fontName='Helvetica-Bold', fontSize=9.5, textColor=colors.HexColor("#065F46"))),
                Paragraph("<b>VALOR MÁXIMO DE MERCADO (2026)</b>", ParagraphStyle('MaxTitle', parent=table_cell, fontName='Helvetica-Bold', fontSize=9.5, textColor=colors.HexColor("#991B1B")))
            ],
            [
                Paragraph("<font size=13 color='#047857'><b>$350.000 COP</b></font><br/><font size=8 color='#374151'><i>(~7.0 UVT / Mínimo Ético Profesional 2026)</i><br/>Aplica para asalariados o pensionados sin contabilidad, 1 sola cédula, bajo patrimonio (&lt; $300M) y hasta 5 certificados.</font>", table_cell),
                Paragraph("<font size=13 color='#B91C1C'><b>$6.000.000 COP +</b></font><br/><font size=8 color='#374151'><i>(Grandes Patrimonios y Alta Complejidad)</i><br/>Aplica para patrimonios &gt; $1.500M, activos en el exterior (Formulario 160), extemporaneidad o múltiples cédulas.</font>", table_cell)
            ]
        ]

        summary_table = Table(summary_data, colWidths=[270, 270])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, 1), colors.HexColor("#ECFDF5")),
            ('BACKGROUND', (1, 0), (1, 1), colors.HexColor("#FEF2F2")),
            ('BOX', (0, 0), (0, 1), 1, colors.HexColor("#A7F3D0")),
            ('BOX', (1, 0), (1, 1), 1, colors.HexColor("#FCA5A5")),
            ('PADDING', (0, 0), (-1, -1), 7),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 10))

        # Section 1: Justificación Técnica
        story.append(Paragraph("1. Criterios Técnicos para la Presentación en el Año 2026 (AG 2025)", h1_style))
        intro_p = ("Para el proceso de declaración de renta del **Año Gravable 2025** a presentarse en el calendario tributario **2026**, "
                   "la UVT de referencia oficial fijada por la DIAN es de **$49.799 COP**. La fijación de honorarios contempla el riesgo legal, "
                   "el volumen documental y la complejidad de las cédulas tributarias aplicables.")
        story.append(Paragraph(intro_p, body_style))
        story.append(Spacer(1, 4))

        # Section 2: Calculadora de Honorarios en 10 Criterios
        story.append(Paragraph("2. Calculadora de Honorarios AG 2025 (10 Criterios de Evaluación)", h1_style))
        calc_intro = ("Asigne el puntaje correspondiente a cada uno de los 10 criterios según el perfil del contribuyente para el Año Gravable 2025.")
        story.append(Paragraph(calc_intro, body_style))

        criteria_headers = ["N°", "Criterio de Evaluación AG 2025", "Opciones / Respuestas", "Pts"]
        criteria_rows = [
            ["1", "Perfil Principal del Contribuyente", "• Asalariado / Pensionado único (0 pts)\n• Rentista de Capital / Independiente / Servicios (15 pts)\n• Comerciante / Agricultor / Obligado a llevar Contabilidad (30 pts)", "0 / 15 / 30"],
            ["2", "Patrimonio Bruto a 31 de Diciembre de 2025", "• Hasta $300 Millones COP (0 pts)\n• Entre $300 M y $1.000 Millones COP (15 pts)\n• Superior a $1.000 Millones COP (30 pts)", "0 / 15 / 30"],
            ["3", "Ingresos Brutos Anuales (UVT 2025: $49.799)", "• Hasta 1.400 UVT (&lt; ~$69,7 Millones COP) (0 pts)\n• Entre 1.400 y 4.500 UVT (~$69,7M - $224M COP) (15 pts)\n• Superior a 4.500 UVT (&gt; $224 Millones COP) (30 pts)", "0 / 15 / 30"],
            ["4", "Activos en el Exterior (Formulario 160 AG 2025)", "• No posee activos en el exterior (0 pts)\n• Sí posee activos fuera del país (requiere F160) (25 pts)", "0 / 25"],
            ["5", "Ganancias Ocasionales en el año 2025", "• Sin ventas de activos fijos en 2025 (0 pts)\n• Venta de 1 Inmueble o Vehículo (15 pts)\n• Múltiples ventas de inmuebles, herencias o adjudicaciones (30 pts)", "0 / 15 / 30"],
            ["6", "Dividendos, Criptoactivos o Inversiones", "• Sin ingresos por dividendos ni criptomonedas (0 pts)\n• Posee dividendos, acciones o criptoactivos (20 pts)", "0 / 20"],
            ["7", "Volumen de Soportes y Certificados 2025", "• Entre 1 y 5 certificados bancarios/retenciones (0 pts)\n• Entre 6 y 15 certificados (10 pts)\n• Más de 15 certificados o extractos detallados (20 pts)", "0 / 10 / 20"],
            ["8", "Deducciones y Beneficios Especiales AG 2025", "• Deducciones estándar / Dependientes básicos (0 pts)\n• Deducciones avanzadas (AFC, FVP, Prepagada, Intereses, Costos Reales) (15 pts)", "0 / 15"],
            ["9", "Estado de Presentación (Sanciones/Corrección)", "• Declaración a tiempo en calendario 2026 (0 pts)\n• Extemporánea (requiere cálculo de sanción e intereses) (20 pts)\n• Corrección de año anterior / Respuesta a emplazamiento DIAN (35 pts)", "0 / 20 / 35"],
            ["10", "Número de Cédulas Afectadas en F210", "• 1 Cédula (Trabajo o Pensiones) (0 pts)\n• 2 Cédulas (Trabajo + Capital o No Laborales) (10 pts)\n• 3 o más Cédulas + Dividendos + Ganancia Ocasional (25 pts)", "0 / 10 / 25"]
        ]

        calc_table_data = [[Paragraph(f"<b>{h}</b>", table_header) for h in criteria_headers]]
        for row in criteria_rows:
            calc_table_data.append([
                Paragraph(f"<b>{row[0]}</b>", table_cell_bold),
                Paragraph(f"<b>{row[1]}</b>", table_cell_bold),
                Paragraph(row[2].replace('\n', '<br/>'), table_cell),
                Paragraph(f"<b>{row[3]}</b>", ParagraphStyle('PtsCell', parent=table_cell_bold, alignment=1))
            ])

        calc_table = Table(calc_table_data, colWidths=[25, 140, 310, 65])
        calc_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), primary_color),
            ('ALIGN', (0, 0), (-1, 0), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, light_bg]),
            ('PADDING', (0, 0), (-1, -1), 3.5),
        ]))
        story.append(calc_table)
        story.append(Spacer(1, 10))

        # Page Break
        story.append(PageBreak())

        # Section 3: Escala de Tarifas 2026
        story.append(Paragraph("3. Matriz de Tarifas Sugeridas 2026 (Año Gravable 2025)", h1_style))
        story.append(Paragraph("Sume el puntaje obtenido en los 10 criterios anteriores para determinar la tarifa ética sugerida en el año 2026:", body_style))

        matrix_headers = ["Puntaje Total", "Nivel de Complejidad", "Rango Honorarios 2026 (COP)", "Perfil Típico del Cliente AG 2025"]
        matrix_rows = [
            ["0 - 35 pts", "Nivel I: Básico", "$350.000 – $520.000 COP", "Asalariado/Pensionado estándar con 1 sola cédula, patrimonio &lt; $300M y pocos certificados."],
            ["40 - 80 pts", "Nivel II: Intermedio", "$550.000 – $920.000 COP", "Asalariado o independiente con ingresos medios, patrimonio entre $300M y $700M, varias deducciones."],
            ["85 - 130 pts", "Nivel III: Avanzado", "$950.000 – $1.800.000 COP", "Independiente/Rentista con amplio volumen de ingresos, patrimonio &gt; $1.000M, venta de inmueble o deducciones complejas."],
            ["135 - 185 pts", "Nivel IV: Complejo", "$1.900.000 – $3.200.000 COP", "Persona natural comerciante o con activos en el exterior (F160), criptoactivos, múltiples cédulas e inversiones."],
            ["> 190 pts", "Nivel V: VIP / Especializado", "$3.300.000 – $6.000.000+ COP", "Empresarios con grandes patrimonios, extemporaneidad con cálculo de sanciones, correcciones complejas o litigio DIAN."]
        ]

        matrix_table_data = [[Paragraph(f"<b>{h}</b>", table_header) for h in matrix_headers]]
        for row in matrix_rows:
            matrix_table_data.append([
                Paragraph(f"<b>{row[0]}</b>", table_cell_bold),
                Paragraph(f"<b>{row[1]}</b>", table_cell_bold),
                Paragraph(f"<b>{row[2]}</b>", ParagraphStyle('PriceCell', parent=table_cell_bold, textColor=secondary_color)),
                Paragraph(row[3], table_cell)
            ])

        matrix_table = Table(matrix_table_data, colWidths=[65, 110, 145, 220])
        matrix_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), primary_color),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, light_bg]),
            ('PADDING', (0, 0), (-1, -1), 5.5),
        ]))
        story.append(matrix_table)
        story.append(Spacer(1, 10))

        # Section 4: Servicios Incluidos 2026
        story.append(Paragraph("4. Servicios Incluidos en la Declaración Renta AG 2025", h1_style))
        inc_p1 = "• <b>Revisión y diagnóstico tributario 2026:</b> Análisis de la información exógena DIAN AG 2025 y soportes entregados.<br/>" \
                 "• <b>Depuración de Rentas Cédulares:</b> Clasificación en Cédula General, Pensiones y Dividendos (Ley de Inversión Social).<br/>" \
                 "• <b>Optimización Legal de Deducciones:</b> Aplicación de límites legales UVT 2025 ($49.799) para maximizar saldos a favor.<br/>" \
                 "• <b>Diligenciamiento Formulario 210:</b> Elaboración completa del borrador oficial.<br/>" \
                 "• <b>Firma y Presentación Muisca:</b> Acompañamiento en la firma digital y presentación en la plataforma DIAN.<br/>" \
                 "• <b>Formulario 490:</b> Emisión del recibo oficial de pago de impuestos si resulta saldo a cargo."
        story.append(Paragraph(inc_p1, body_style))
        story.append(Spacer(1, 8))

        story.append(Paragraph("5. Recargos y Servicios Adicionales (No Incluidos)", h1_style))
        inc_p2 = "• <b>Declaración de Activos en el Exterior (Formulario 160 AG 2025):</b> Recargo adicional de $220.000 a $500.000 COP.<br/>" \
                 "• <b>Cálculo de Sanción por Extemporaneidad e Intereses:</b> Recargo adicional de $180.000 a $350.000 COP.<br/>" \
                 "• <b>Reconstrucción o Rastreo de Información Exógena / Bancaria:</b> $60.000 COP por hora contable.<br/>" \
                 "• <b>Respuesta a Requerimientos DIAN:</b> Cotización independiente según complejidad jurídica."
        story.append(Paragraph(inc_p2, body_style))
        story.append(Spacer(1, 10))

        # Recommendations Box
        recom_box_data = [
            [Paragraph("<b>RECOMENDACIONES PROFESIONALES 2026</b>", ParagraphStyle('RecBoxHeader', parent=table_cell_bold, fontSize=9.5, textColor=colors.HexColor("#78350F")))],
            [Paragraph("1. <b>Cobro de Anticipo:</b> Se solicita el 50% de anticipo al recibir la documentación y el 50% restante contra la entrega del borrador y formulario 490.<br/>"
                       "2. <b>Mínimo Ético Profesional 2026:</b> El honorario mínimo de $350.000 COP respalda la responsabilidad penal/disciplinaria y la actualización permanente del contador público.<br/>"
                       "3. <b>Propuesta de Servicios:</b> Emitir siempre contrato u hoja de encargo formal especificando que el cliente responde por la veracidad de los soportes.", callout_text)]
        ]
        recom_table = Table(recom_box_data, colWidths=[540])
        recom_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FEF3C7")),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#F59E0B")),
            ('PADDING', (0, 0), (-1, -1), 7),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        story.append(recom_table)

        # Build PDF
        doc.build(story, canvasmaker=NumberedCanvas)
        print(f"PDF generado exitosamente en: {target}")

if __name__ == "__main__":
    create_pdf()
