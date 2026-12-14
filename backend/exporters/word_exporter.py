from __future__ import annotations

from datetime import datetime, timezone
from io import BytesIO

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

from schemas.diagnostic import (
    BusinessModelCanvas,
    DecisionEngineResult,
    FactorItem,
    StrategyItem,
)

NAVY_HEX = "1E293B"
WHITE = "FFFFFF"
LIGHT_BG_HEX = "F8FAFC"
GOLD_BG_HEX = "FEF3C7"
BORDER_HEX = "CBD5E1"

FODA_BG_HEX: dict[str, str] = {
    "F": "DBEAFE",
    "O": "DCFCE7",
    "D": "FEF3C7",
    "A": "FEE2E2",
}

CANVAS_BLOCKS_WORD: list[tuple[str, str]] = [
    ("segmentos_clientes", "1. Segmentos de Clientes"),
    ("propuesta_valor", "2. Propuesta de Valor"),
    ("canales", "3. Canales"),
    ("relacion_clientes", "4. Relación con Clientes"),
    ("fuentes_ingresos", "5. Fuentes de Ingresos"),
    ("recursos_clave", "6. Recursos Clave"),
    ("actividades_clave", "7. Actividades Clave"),
    ("socios_clave", "8. Socios Clave"),
    ("estructura_costos", "9. Estructura de Costos"),
]


def _set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table, color: str = BORDER_HEX) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def _add_section_heading(doc: Document, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(title)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(13)
    run.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)


def _format_header_row(row, headers: list[str]) -> None:
    for idx, text in enumerate(headers):
        cell = row.cells[idx]
        _set_cell_shading(cell, NAVY_HEX)
        _set_cell_margins(cell, top=100, bottom=100, left=100, right=100)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(text)
        run.bold = True
        run.font.name = "Calibri"
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)


def generate_word_report(
    tema_negocio: str,
    contexto_adicional: str,
    factores: list[FactorItem],
    decision: DecisionEngineResult | None,
    estrategias: list[StrategyItem],
    canvas: BusinessModelCanvas | None,
) -> bytes:
    """
    Genera un documento ejecutivo Word (.docx) con portada/encabezado, resumen metodológico,
    tabla de los 14 factores, explicación del cuadrante ganador, detalle de estrategias
    y tabla final del Business Model Canvas de 9 bloques.
    """
    doc = Document()

    # Márgenes ejecutivos limpios
    for section in doc.sections:
        section.top_margin = Cm(1.8)
        section.bottom_margin = Cm(1.8)
        section.left_margin = Cm(1.8)
        section.right_margin = Cm(1.8)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10)
    normal_style.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    timestamp = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")

    # =========================================================================
    # PORTADA / ENCABEZADO EJECUTIVO
    # =========================================================================
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    banner_cell = banner.cell(0, 0)
    _set_cell_shading(banner_cell, NAVY_HEX)
    _set_cell_margins(banner_cell, top=220, bottom=220, left=220, right=220)

    p_brand = banner_cell.paragraphs[0]
    p_brand.paragraph_format.space_after = Pt(4)
    r_brand = p_brand.add_run("STRATCANVAS AI  •  INFORME EJECUTIVO DE PLANIFICACIÓN ESTRATÉGICA")
    r_brand.bold = True
    r_brand.font.size = Pt(9)
    r_brand.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)

    p_title = banner_cell.add_paragraph()
    p_title.paragraph_format.space_after = Pt(6)
    r_title = p_title.add_run(tema_negocio)
    r_title.bold = True
    r_title.font.size = Pt(18)
    r_title.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    quad_summary = (
        f"Cuadrante Prioritario: {decision.cuadrante_ganador} ({decision.etiqueta_ganadora}) — {decision.puntaje_ganador} puntos"
        if decision
        else "Diagnóstico preliminar en curso"
    )
    p_meta = banner_cell.add_paragraph()
    p_meta.paragraph_format.space_after = Pt(0)
    r_meta = p_meta.add_run(f"Fecha de emisión: {timestamp}   |   {quad_summary}")
    r_meta.font.size = Pt(9.5)
    r_meta.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    if contexto_adicional.strip():
        _add_section_heading(doc, "Contexto del Proyecto")
        p_ctx = doc.add_paragraph(contexto_adicional.strip())
        p_ctx.paragraph_format.space_after = Pt(6)

    # =========================================================================
    # 1. RESUMEN METODOLÓGICO
    # =========================================================================
    _add_section_heading(doc, "1. Resumen Metodológico")
    p_meth = doc.add_paragraph(
        "Este informe replica con rigurosidad matemática el flujo de planificación estratégica de cuatro fases: "
        "(1) diagnóstico estructurado de 14 factores mediante PESTA (ítems 1–3, Externo), 5 Fuerzas de Porter "
        "(ítems 4–7, Externo) y Cadena de Valor (ítems 8–14, Interno); "
        "(2) cálculo determinista de puntajes por cuadrante FODA (FO, FA, DO, DA) contabilizando exclusivamente "
        "factores de impacto Alto y aplicando desempate prioritario FA > FO > DO > DA; "
        "(3) filtrado estricto que descarta factores de impacto Medio y Bajo para el cruce estratégico; y "
        "(4) formulación de estrategias cruzadas traducidas con trazabilidad completa al Business Model Canvas de 9 bloques."
    )
    p_meth.paragraph_format.space_after = Pt(6)

    # =========================================================================
    # 2. DIAGNÓSTICO DE 14 FACTORES
    # =========================================================================
    _add_section_heading(doc, "2. Diagnóstico Estratégico de Factores")
    f_table = doc.add_table(rows=1, cols=6)
    f_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(f_table)
    _format_header_row(
        f_table.rows[0],
        ["N°", "Factor y Justificación", "Herramienta", "Análisis", "Impacto", "FODA"],
    )

    for idx, factor in enumerate(sorted(factores, key=lambda x: x.numero)):
        row = f_table.add_row()
        bg_row = WHITE if idx % 2 == 0 else LIGHT_BG_HEX
        values = [
            str(factor.numero),
            factor.descripcion,
            factor.herramienta,
            factor.analisis,
            factor.impacto,
            factor.foda,
        ]
        for c_idx, val in enumerate(values):
            cell = row.cells[c_idx]
            _set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)

            if c_idx == 1:
                _set_cell_shading(cell, bg_row)
                r_main = p.add_run(factor.descripcion)
                r_main.bold = True
                r_main.font.size = Pt(9)
                p_just = cell.add_paragraph()
                p_just.paragraph_format.space_before = Pt(2)
                p_just.paragraph_format.space_after = Pt(0)
                r_just = p_just.add_run(f"Justificación: {factor.justificacion}")
                r_just.italic = True
                r_just.font.size = Pt(8.5)
                r_just.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if c_idx == 5:
                    _set_cell_shading(cell, FODA_BG_HEX[factor.foda])
                else:
                    _set_cell_shading(cell, bg_row)
                run = p.add_run(val)
                run.font.size = Pt(9)
                if c_idx in (0, 4, 5):
                    run.bold = True

    # =========================================================================
    # 3. MOTOR DETERMINISTA Y CUADRANTE GANADOR
    # =========================================================================
    _add_section_heading(doc, "3. Motor Determinista de Decisión y Cuadrante Ganador")
    if decision is not None:
        p_dec = doc.add_paragraph(decision.resumen_explicativo)
        p_dec.paragraph_format.space_after = Pt(6)

        q_table = doc.add_table(rows=1, cols=5)
        q_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(q_table)
        _format_header_row(
            q_table.rows[0],
            ["Cuadrante", "Tipo", "Cálculo (Impacto Alto)", "Puntaje", "Resultado"],
        )
        for code in ("FO", "FA", "DO", "DA"):
            q = decision.puntajes[code]
            is_winner = code == decision.cuadrante_ganador
            row = q_table.add_row()
            row_vals = [
                f"{q.cuadrante} ({q.eje_interno} × {q.eje_externo})",
                q.etiqueta,
                f"{q.altos_interno} ({q.eje_interno}) + {q.altos_externo} ({q.eje_externo})",
                str(q.puntaje),
                "GANADOR" if is_winner else ("Válido" if q.valido else "No válido"),
            ]
            for c_idx, val in enumerate(row_vals):
                cell = row.cells[c_idx]
                _set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
                if is_winner:
                    _set_cell_shading(cell, GOLD_BG_HEX)
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                run = p.add_run(val)
                run.font.size = Pt(9.5)
                if is_winner:
                    run.bold = True
                    run.font.color.rgb = RGBColor(0x92, 0x40, 0x0E)

        p_filt_hdr = doc.add_paragraph()
        p_filt_hdr.paragraph_format.space_before = Pt(8)
        p_filt_hdr.paragraph_format.space_after = Pt(3)
        r_fh = p_filt_hdr.add_run(
            f"Factores estrictamente filtrados (Impacto Alto en ejes {decision.ejes_ganadores[0]} y {decision.ejes_ganadores[1]}):"
        )
        r_fh.bold = True
        r_fh.font.size = Pt(10)

        for f in decision.factores_filtrados_alto:
            pb = doc.add_paragraph(style="List Bullet")
            pb.paragraph_format.space_after = Pt(2)
            rb1 = pb.add_run(f"[#{f.numero} • {f.foda} • {f.herramienta}] ")
            rb1.bold = True
            rb1.font.size = Pt(9.5)
            rb2 = pb.add_run(f.descripcion)
            rb2.font.size = Pt(9.5)
    else:
        doc.add_paragraph("No se ha ejecutado aún el motor determinista para este proyecto.")

    # =========================================================================
    # 4. ESTRATEGIAS CRUZADAS PRIORITARIAS
    # =========================================================================
    _add_section_heading(doc, "4. Estrategias Cruzadas Prioritarias")
    if estrategias:
        s_table = doc.add_table(rows=1, cols=4)
        s_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(s_table)
        _format_header_row(
            s_table.rows[0],
            ["Código", "Estrategia", "Factores Cruzados", "Plan de Acción Concreta"],
        )
        for idx, strat in enumerate(estrategias):
            row = s_table.add_row()
            bg = WHITE if idx % 2 == 0 else LIGHT_BG_HEX
            vals = [
                strat.codigo,
                strat.nombre_estrategia,
                ", ".join(f"#{n}" for n in strat.factores_cruzados),
                strat.accion_concreta,
            ]
            for c_idx, val in enumerate(vals):
                cell = row.cells[c_idx]
                _set_cell_margins(cell, top=70, bottom=70, left=90, right=90)
                _set_cell_shading(cell, GOLD_BG_HEX if c_idx == 0 else bg)
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in (0, 2) else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                run = p.add_run(val)
                run.font.size = Pt(9.5)
                if c_idx in (0, 1):
                    run.bold = True
    else:
        doc.add_paragraph("Aún no se han generado estrategias cruzadas.")

    # =========================================================================
    # 5. BUSINESS MODEL CANVAS (9 BLOQUES)
    # =========================================================================
    _add_section_heading(doc, "5. Lienzo de Modelo de Negocio (Business Model Canvas)")
    if canvas is not None:
        c_table = doc.add_table(rows=1, cols=2)
        c_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(c_table)
        _format_header_row(c_table.rows[0], ["Bloque Estratégico", "Puntos Accionables y Trazabilidad FODA"])

        canvas_dict = canvas.model_dump()
        for idx, (field_key, block_label) in enumerate(CANVAS_BLOCKS_WORD):
            row = c_table.add_row()
            bg = WHITE if idx % 2 == 0 else LIGHT_BG_HEX

            left_cell = row.cells[0]
            _set_cell_shading(left_cell, LIGHT_BG_HEX)
            _set_cell_margins(left_cell, top=80, bottom=80, left=100, right=100)
            left_cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p_left = left_cell.paragraphs[0]
            p_left.paragraph_format.space_before = Pt(0)
            p_left.paragraph_format.space_after = Pt(0)
            r_left = p_left.add_run(block_label)
            r_left.bold = True
            r_left.font.size = Pt(9.5)

            right_cell = row.cells[1]
            _set_cell_shading(right_cell, bg)
            _set_cell_margins(right_cell, top=80, bottom=80, left=100, right=100)
            items = canvas_dict.get(field_key, [])
            for item_i, item in enumerate(items):
                p_item = right_cell.paragraphs[0] if item_i == 0 else right_cell.add_paragraph()
                p_item.paragraph_format.space_before = Pt(0 if item_i == 0 else 3)
                p_item.paragraph_format.space_after = Pt(2)
                r_bullet = p_item.add_run(f"• {item['punto']} ")
                r_bullet.font.size = Pt(9.5)
                tags = ", ".join(item["trazabilidad"])
                r_tags = p_item.add_run(f"[{tags}]")
                r_tags.bold = True
                r_tags.font.size = Pt(8.5)
                r_tags.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)
    else:
        doc.add_paragraph("El Business Model Canvas aún no ha sido generado.")

    output = BytesIO()
    doc.save(output)
    return output.getvalue()
