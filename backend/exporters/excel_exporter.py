from __future__ import annotations

from datetime import datetime, timezone
from io import BytesIO

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

from schemas.diagnostic import (
    BusinessModelCanvas,
    DecisionEngineResult,
    FactorItem,
    StrategyItem,
)

# Paleta ejecutiva sobria
NAVY_HEADER = "1E293B"
SLATE_SUBHEADER = "334155"
LIGHT_BG = "F8FAFC"
BORDER_COLOR = "CBD5E1"
WHITE = "FFFFFF"
GOLD_WINNER = "FEF3C7"
GOLD_TEXT = "92400E"

FODA_COLORS: dict[str, tuple[str, str]] = {
    "F": ("DBEAFE", "1D4ED8"),  # Azul
    "O": ("DCFCE7", "15803D"),  # Verde
    "D": ("FEF3C7", "B45309"),  # Ámbar
    "A": ("FEE2E2", "B91C1C"),  # Rojo
}

IMPACT_COLORS: dict[str, tuple[str, str]] = {
    "Alto": ("FEE2E2", "991B1B"),
    "Medio": ("FEF9C3", "854D0E"),
    "Bajo": ("E2E8F0", "334155"),
}

CANVAS_BLOCKS: list[tuple[str, str, str]] = [
    ("segmentos_clientes", "Segmentos de Clientes", "DBEAFE"),
    ("propuesta_valor", "Propuesta de Valor", "FEF3C7"),
    ("canales", "Canales", "DCFCE7"),
    ("relacion_clientes", "Relación con Clientes", "E0E7FF"),
    ("fuentes_ingresos", "Fuentes de Ingresos", "D1FAE5"),
    ("recursos_clave", "Recursos Clave", "FCE7F3"),
    ("actividades_clave", "Actividades Clave", "FFEDD5"),
    ("socios_clave", "Socios Clave", "F3E8FF"),
    ("estructura_costos", "Estructura de Costos", "FEE2E2"),
]

THIN_BORDER = Border(
    left=Side(style="thin", color=BORDER_COLOR),
    right=Side(style="thin", color=BORDER_COLOR),
    top=Side(style="thin", color=BORDER_COLOR),
    bottom=Side(style="thin", color=BORDER_COLOR),
)


def _style_banner(ws, max_col: int, title: str, subtitle: str) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    cell = ws.cell(row=1, column=1, value=title)
    cell.font = Font(name="Calibri", size=14, bold=True, color=WHITE)
    cell.fill = PatternFill("solid", fgColor=NAVY_HEADER)
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 30

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    sub = ws.cell(row=2, column=1, value=subtitle)
    sub.font = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
    sub.fill = PatternFill("solid", fgColor=SLATE_SUBHEADER)
    sub.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20


def _apply_header_row(ws, row_idx: int, headers: list[str]) -> None:
    ws.row_dimensions[row_idx].height = 24
    for col_idx, text in enumerate(headers, start=1):
        c = ws.cell(row=row_idx, column=col_idx, value=text)
        c.font = Font(name="Calibri", size=10, bold=True, color=WHITE)
        c.fill = PatternFill("solid", fgColor=NAVY_HEADER)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = THIN_BORDER


def generate_excel_report(
    tema_negocio: str,
    contexto_adicional: str,
    factores: list[FactorItem],
    decision: DecisionEngineResult | None,
    estrategias: list[StrategyItem],
    canvas: BusinessModelCanvas | None,
) -> bytes:
    """
    Genera un libro Excel (.xlsx) profesional con 4 pestañas, fórmulas dinámicas
    (=IF, =COUNTIF, =COUNTIFS, =SUM), validación de datos y 2 gráficos de barras nativos.
    """
    wb = Workbook()
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    subtitle = f"Proyecto: {tema_negocio}  |  Generado por StratCanvas AI ({timestamp})"

    # =========================================================================
    # PESTAÑA 1: Matriz FODA y Cruzada
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Matriz FODA y Cruzada"
    ws1.views.sheetView[0].showGridLines = True
    _style_banner(ws1, 4, "MATRIZ FODA Y ESTRATEGIAS CRUZADAS", subtitle)

    # --- Bloque A: Matriz FODA 2x2 ---
    ws1.cell(row=4, column=1, value="1. Matriz FODA de Clasificación (2x2)").font = Font(
        name="Calibri", size=11, bold=True, color=NAVY_HEADER
    )

    foda_buckets: dict[str, list[str]] = {"F": [], "O": [], "D": [], "A": []}
    for f in sorted(factores, key=lambda item: item.numero):
        foda_buckets[f.foda].append(f"#{f.numero} [{f.impacto}] {f.descripcion}")

    quadrants_2x2 = [
        (5, 1, "FORTALEZAS (F) — Interno Positivo", "F"),
        (5, 3, "OPORTUNIDADES (O) — Externo Positivo", "O"),
        (7, 1, "DEBILIDADES (D) — Interno Negativo", "D"),
        (7, 3, "AMENAZAS (A) — Externo Negativo", "A"),
    ]
    for header_row, start_col, title_txt, code in quadrants_2x2:
        bg, fg = FODA_COLORS[code]
        ws1.merge_cells(
            start_row=header_row, start_column=start_col, end_row=header_row, end_column=start_col + 1
        )
        hdr = ws1.cell(row=header_row, column=start_col, value=title_txt)
        hdr.font = Font(name="Calibri", size=10, bold=True, color=fg)
        hdr.fill = PatternFill("solid", fgColor=bg)
        hdr.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        hdr.border = THIN_BORDER
        ws1.cell(row=header_row, column=start_col + 1).border = THIN_BORDER
        ws1.row_dimensions[header_row].height = 22

        body_row = header_row + 1
        ws1.merge_cells(
            start_row=body_row, start_column=start_col, end_row=body_row, end_column=start_col + 1
        )
        body_text = "\n".join(foda_buckets[code]) if foda_buckets[code] else "Sin factores registrados."
        body = ws1.cell(row=body_row, column=start_col, value=body_text)
        body.font = Font(name="Calibri", size=9.5, color="0F172A")
        body.fill = PatternFill("solid", fgColor=WHITE)
        body.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        body.border = THIN_BORDER
        ws1.cell(row=body_row, column=start_col + 1).border = THIN_BORDER
        ws1.row_dimensions[body_row].height = max(75, min(180, 18 * max(len(foda_buckets[code]), 3)))

    # --- Bloque B: Motor Determinista de Cuadrantes ---
    row_cursor = 10
    ws1.cell(row=row_cursor, column=1, value="2. Motor Determinista de Priorización (Puntajes por Impacto Alto)").font = Font(
        name="Calibri", size=11, bold=True, color=NAVY_HEADER
    )
    row_cursor += 1
    _apply_header_row(ws1, row_cursor, ["Cuadrante", "Tipo de Cruce", "Puntaje (Impacto Alto)", "Estado / Selección"])
    row_cursor += 1

    if decision is not None:
        for code in ("FO", "FA", "DO", "DA"):
            q = decision.puntajes[code]
            is_winner = code == decision.cuadrante_ganador
            status_text = (
                "CUADRANTE GANADOR (PRIORIZADO)"
                if is_winner
                else ("Válido" if q.valido else "No válido (eje vacío)")
            )
            values = [
                f"{q.cuadrante} ({q.eje_interno} + {q.eje_externo})",
                q.etiqueta,
                q.puntaje,
                status_text,
            ]
            for c_idx, val in enumerate(values, start=1):
                cell = ws1.cell(row=row_cursor, column=c_idx, value=val)
                cell.border = THIN_BORDER
                cell.alignment = Alignment(
                    horizontal="center" if c_idx in (1, 2, 3) else "left", vertical="center"
                )
                if is_winner:
                    cell.fill = PatternFill("solid", fgColor=GOLD_WINNER)
                    cell.font = Font(name="Calibri", size=10, bold=True, color=GOLD_TEXT)
                else:
                    cell.font = Font(name="Calibri", size=10, color="1E293B")
            ws1.row_dimensions[row_cursor].height = 20
            row_cursor += 1

        ws1.merge_cells(start_row=row_cursor, start_column=1, end_row=row_cursor, end_column=4)
        note = ws1.cell(row=row_cursor, column=1, value=decision.resumen_explicativo)
        note.font = Font(name="Calibri", size=9.5, italic=True, color="334155")
        note.fill = PatternFill("solid", fgColor=LIGHT_BG)
        note.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        note.border = THIN_BORDER
        ws1.row_dimensions[row_cursor].height = 38
        row_cursor += 2
    else:
        row_cursor += 1

    # --- Bloque C: Matriz Cruzada de Estrategias ---
    ws1.cell(row=row_cursor, column=1, value="3. Estrategias Cruzadas Formuladas (Exclusivamente Impacto Alto)").font = Font(
        name="Calibri", size=11, bold=True, color=NAVY_HEADER
    )
    row_cursor += 1
    _apply_header_row(ws1, row_cursor, ["Código", "Nombre de Estrategia", "Factores Cruzados", "Acción Concreta"])
    row_cursor += 1

    if estrategias:
        for strat in estrategias:
            refs_str = ", ".join(f"#{n}" for n in strat.factores_cruzados)
            vals = [strat.codigo, strat.nombre_estrategia, refs_str, strat.accion_concreta]
            for c_idx, val in enumerate(vals, start=1):
                cell = ws1.cell(row=row_cursor, column=c_idx, value=val)
                cell.border = THIN_BORDER
                cell.font = Font(name="Calibri", size=10, bold=(c_idx in (1, 2)), color="0F172A")
                cell.alignment = Alignment(
                    horizontal="center" if c_idx in (1, 3) else "left",
                    vertical="top",
                    wrap_text=True,
                )
                if c_idx == 1:
                    cell.fill = PatternFill("solid", fgColor=GOLD_WINNER)
                    cell.font = Font(name="Calibri", size=10, bold=True, color=GOLD_TEXT)
            ws1.row_dimensions[row_cursor].height = 54
            row_cursor += 1
    else:
        ws1.merge_cells(start_row=row_cursor, start_column=1, end_row=row_cursor, end_column=4)
        empty = ws1.cell(
            row=row_cursor,
            column=1,
            value="Aún no se han generado estrategias cruzadas para este diagnóstico.",
        )
        empty.font = Font(name="Calibri", size=10, italic=True, color="64748B")
        empty.border = THIN_BORDER

    for col_letter, width in [("A", 20), ("B", 34), ("C", 22), ("D", 62)]:
        ws1.column_dimensions[col_letter].width = width

    # =========================================================================
    # PESTAÑA 2: Diagnóstico 14 Factores (con DataValidation y fórmulas =IF)
    # =========================================================================
    ws2 = wb.create_sheet(title="Diagnóstico 14 Factores")
    ws2.views.sheetView[0].showGridLines = True
    _style_banner(ws2, 8, "DIAGNÓSTICO ESTRATÉGICO DE FACTORES (PESTA, 5 F. PORTER Y CADENA DE VALOR)", subtitle)

    headers_ws2 = [
        "N°",
        "Factor Estratégico",
        "Herramienta",
        "Análisis",
        "Impacto",
        "FODA",
        "Categoría FODA (Fórmula)",
        "Justificación",
    ]
    _apply_header_row(ws2, 4, headers_ws2)

    sorted_factors = sorted(factores, key=lambda item: item.numero)
    first_data_row = 5
    last_data_row = first_data_row + max(len(sorted_factors), 1) - 1

    for offset, factor in enumerate(sorted_factors):
        r = first_data_row + offset
        foda_formula = (
            f'=IF(F{r}="F","Fortaleza",'
            f'IF(F{r}="O","Oportunidad",'
            f'IF(F{r}="D","Debilidad",'
            f'IF(F{r}="A","Amenaza","Sin definir"))))'
        )
        row_values = [
            factor.numero,
            factor.descripcion,
            factor.herramienta,
            factor.analisis,
            factor.impacto,
            factor.foda,
            foda_formula,
            factor.justificacion,
        ]
        for c_idx, val in enumerate(row_values, start=1):
            cell = ws2.cell(row=r, column=c_idx, value=val)
            cell.border = THIN_BORDER
            cell.font = Font(name="Calibri", size=10, color="0F172A")
            cell.alignment = Alignment(
                horizontal="center" if c_idx in (1, 3, 4, 5, 6, 7) else "left",
                vertical="center",
                wrap_text=True,
            )

        # Estilos semánticos para Impacto y FODA
        imp_bg, imp_fg = IMPACT_COLORS[factor.impacto]
        ws2.cell(row=r, column=5).fill = PatternFill("solid", fgColor=imp_bg)
        ws2.cell(row=r, column=5).font = Font(name="Calibri", size=10, bold=True, color=imp_fg)

        foda_bg, foda_fg = FODA_COLORS[factor.foda]
        ws2.cell(row=r, column=6).fill = PatternFill("solid", fgColor=foda_bg)
        ws2.cell(row=r, column=6).font = Font(name="Calibri", size=10, bold=True, color=foda_fg)
        ws2.cell(row=r, column=7).fill = PatternFill("solid", fgColor=foda_bg)
        ws2.cell(row=r, column=7).font = Font(name="Calibri", size=10, color=foda_fg)

        ws2.row_dimensions[r].height = 42

    # Validación de datos nativa en Excel
    dv_tool = DataValidation(type="list", formula1='"PESTA,5 F. Porter,Cadena de Valor"', allow_blank=False)
    dv_analysis = DataValidation(type="list", formula1='"Externo,Interno"', allow_blank=False)
    dv_impact = DataValidation(type="list", formula1='"Alto,Medio,Bajo"', allow_blank=False)
    dv_foda = DataValidation(type="list", formula1='"F,O,D,A"', allow_blank=False)

    ws2.add_data_validation(dv_tool)
    ws2.add_data_validation(dv_analysis)
    ws2.add_data_validation(dv_impact)
    ws2.add_data_validation(dv_foda)

    dv_tool.add(f"C{first_data_row}:C{last_data_row}")
    dv_analysis.add(f"D{first_data_row}:D{last_data_row}")
    dv_impact.add(f"E{first_data_row}:E{last_data_row}")
    dv_foda.add(f"F{first_data_row}:F{last_data_row}")

    ws2_widths = {"A": 6, "B": 48, "C": 18, "D": 12, "E": 12, "F": 9, "G": 20, "H": 44}
    for col_letter, width in ws2_widths.items():
        ws2.column_dimensions[col_letter].width = width

    # =========================================================================
    # PESTAÑA 3: Resumen y Gráficos (=COUNTIF, =COUNTIFS, =SUM + 2 BarCharts)
    # =========================================================================
    ws3 = wb.create_sheet(title="Resumen y Gráficos")
    ws3.views.sheetView[0].showGridLines = True
    _style_banner(ws3, 12, "RESUMEN EJECUTIVO, FÓRMULAS DINÁMICAS Y GRÁFICOS", subtitle)

    ref_sheet = "'Diagnóstico 14 Factores'"
    foda_range = f"{ref_sheet}!$F${first_data_row}:$F${last_data_row}"
    impact_range = f"{ref_sheet}!$E${first_data_row}:$E${last_data_row}"
    tool_range = f"{ref_sheet}!$C${first_data_row}:$C${last_data_row}"

    # --- Tabla 1: Por Categoría FODA ---
    ws3.cell(row=4, column=1, value="Resumen por Categoría FODA").font = Font(
        name="Calibri", size=11, bold=True, color=NAVY_HEADER
    )
    _apply_header_row(ws3, 5, ["Categoría FODA", "Total Factores", "Impacto Alto", "Impacto Medio/Bajo"])

    foda_rows = [("F", "Fortalezas (F)"), ("O", "Oportunidades (O)"), ("D", "Debilidades (D)"), ("A", "Amenazas (A)")]
    for idx, (code, label) in enumerate(foda_rows, start=6):
        ws3.cell(row=idx, column=1, value=label)
        ws3.cell(row=idx, column=2, value=f'=COUNTIF({foda_range},"{code}")')
        ws3.cell(row=idx, column=3, value=f'=COUNTIFS({foda_range},"{code}",{impact_range},"Alto")')
        ws3.cell(row=idx, column=4, value=f"=B{idx}-C{idx}")
        for c in range(1, 5):
            cell = ws3.cell(row=idx, column=c)
            cell.border = THIN_BORDER
            cell.font = Font(name="Calibri", size=10, color="0F172A")
            cell.alignment = Alignment(horizontal="left" if c == 1 else "center", vertical="center")

    # Fila Total FODA (row 10)
    ws3.cell(row=10, column=1, value="TOTAL")
    ws3.cell(row=10, column=2, value="=SUM(B6:B9)")
    ws3.cell(row=10, column=3, value="=SUM(C6:C9)")
    ws3.cell(row=10, column=4, value="=SUM(D6:D9)")
    for c in range(1, 5):
        cell = ws3.cell(row=10, column=c)
        cell.border = THIN_BORDER
        cell.fill = PatternFill("solid", fgColor=LIGHT_BG)
        cell.font = Font(name="Calibri", size=10, bold=True, color=NAVY_HEADER)
        cell.alignment = Alignment(horizontal="left" if c == 1 else "center", vertical="center")

    # --- Tabla 2: Por Herramienta ---
    ws3.cell(row=12, column=1, value="Resumen por Herramienta de Análisis").font = Font(
        name="Calibri", size=11, bold=True, color=NAVY_HEADER
    )
    _apply_header_row(ws3, 13, ["Herramienta", "Total Factores", "Impacto Alto", "Participación"])

    tools = ["PESTA", "5 F. Porter", "Cadena de Valor"]
    for idx, tool in enumerate(tools, start=14):
        ws3.cell(row=idx, column=1, value=tool)
        ws3.cell(row=idx, column=2, value=f'=COUNTIF({tool_range},"{tool}")')
        ws3.cell(row=idx, column=3, value=f'=COUNTIFS({tool_range},"{tool}",{impact_range},"Alto")')
        ws3.cell(row=idx, column=4, value=f"=IF($B$17>0,B{idx}/$B$17,0)")
        ws3.cell(row=idx, column=4).number_format = "0.0%"
        for c in range(1, 5):
            cell = ws3.cell(row=idx, column=c)
            cell.border = THIN_BORDER
            cell.font = Font(name="Calibri", size=10, color="0F172A")
            cell.alignment = Alignment(horizontal="left" if c == 1 else "center", vertical="center")

    ws3.cell(row=17, column=1, value="TOTAL")
    ws3.cell(row=17, column=2, value="=SUM(B14:B16)")
    ws3.cell(row=17, column=3, value="=SUM(C14:C16)")
    ws3.cell(row=17, column=4, value="=SUM(D14:D16)")
    ws3.cell(row=17, column=4).number_format = "0.0%"
    for c in range(1, 5):
        cell = ws3.cell(row=17, column=c)
        cell.border = THIN_BORDER
        cell.fill = PatternFill("solid", fgColor=LIGHT_BG)
        cell.font = Font(name="Calibri", size=10, bold=True, color=NAVY_HEADER)
        cell.alignment = Alignment(horizontal="left" if c == 1 else "center", vertical="center")

    # --- Tabla 3: Por Nivel de Impacto ---
    ws3.cell(row=19, column=1, value="Resumen por Nivel de Impacto").font = Font(
        name="Calibri", size=11, bold=True, color=NAVY_HEADER
    )
    _apply_header_row(ws3, 20, ["Nivel de Impacto", "Cantidad", "Porcentaje", "Uso en Estrategias"])

    impact_rows = [
        ("Alto", "Incluido (Filtro estricto)"),
        ("Medio", "Excluido del cruce"),
        ("Bajo", "Excluido del cruce"),
    ]
    for idx, (imp, note_txt) in enumerate(impact_rows, start=21):
        ws3.cell(row=idx, column=1, value=imp)
        ws3.cell(row=idx, column=2, value=f'=COUNTIF({impact_range},"{imp}")')
        ws3.cell(row=idx, column=3, value=f"=IF($B$24>0,B{idx}/$B$24,0)")
        ws3.cell(row=idx, column=3).number_format = "0.0%"
        ws3.cell(row=idx, column=4, value=note_txt)
        for c in range(1, 5):
            cell = ws3.cell(row=idx, column=c)
            cell.border = THIN_BORDER
            cell.font = Font(name="Calibri", size=10, color="0F172A")
            cell.alignment = Alignment(horizontal="left" if c in (1, 4) else "center", vertical="center")

    ws3.cell(row=24, column=1, value="TOTAL")
    ws3.cell(row=24, column=2, value="=SUM(B21:B23)")
    ws3.cell(row=24, column=3, value="=SUM(C21:C23)")
    ws3.cell(row=24, column=3).number_format = "0.0%"
    ws3.cell(row=24, column=4, value="100% del diagnóstico")
    for c in range(1, 5):
        cell = ws3.cell(row=24, column=c)
        cell.border = THIN_BORDER
        cell.fill = PatternFill("solid", fgColor=LIGHT_BG)
        cell.font = Font(name="Calibri", size=10, bold=True, color=NAVY_HEADER)
        cell.alignment = Alignment(horizontal="left" if c in (1, 4) else "center", vertical="center")

    # --- Tabla 4: Cálculo Dinámico de Cuadrantes (referencia a C6:C9) ---
    ws3.cell(row=26, column=1, value="Puntaje Dinámico de Cuadrantes (Fórmulas)").font = Font(
        name="Calibri", size=11, bold=True, color=NAVY_HEADER
    )
    _apply_header_row(ws3, 27, ["Cuadrante", "Fórmula de Cruce", "Puntaje Alto", "Criterio de Validez"])

    quad_formulas = [
        ("FO (MAX-MAX)", "Altos F + Altos O", "=IF(AND(B6>0,B7>0),C6+C7,0)", "=IF(AND(B6>0,B7>0),\"Válido\",\"Inválido\")"),
        ("FA (MAX-MIN)", "Altos F + Altos A", "=IF(AND(B6>0,B9>0),C6+C9,0)", "=IF(AND(B6>0,B9>0),\"Válido\",\"Inválido\")"),
        ("DO (MIN-MAX)", "Altos D + Altos O", "=IF(AND(B8>0,B7>0),C8+C7,0)", "=IF(AND(B8>0,B7>0),\"Válido\",\"Inválido\")"),
        ("DA (MIN-MIN)", "Altos D + Altos A", "=IF(AND(B8>0,B9>0),C8+C9,0)", "=IF(AND(B8>0,B9>0),\"Válido\",\"Inválido\")"),
    ]
    for idx, (qname, qdesc, qscore_f, qval_f) in enumerate(quad_formulas, start=28):
        ws3.cell(row=idx, column=1, value=qname)
        ws3.cell(row=idx, column=2, value=qdesc)
        ws3.cell(row=idx, column=3, value=qscore_f)
        ws3.cell(row=idx, column=4, value=qval_f)
        for c in range(1, 5):
            cell = ws3.cell(row=idx, column=c)
            cell.border = THIN_BORDER
            cell.font = Font(name="Calibri", size=10, color="0F172A")
            cell.alignment = Alignment(horizontal="center" if c in (3, 4) else "left", vertical="center")

    # --- 2 Gráficos de Barras Nativos (BarChart) ---
    chart1 = BarChart()
    chart1.type = "col"
    chart1.style = 10
    chart1.title = "Distribución por Categoría FODA (Total vs. Impacto Alto)"
    chart1.y_axis.title = "Número de Factores"
    chart1.x_axis.title = "Categoría FODA"
    data1 = Reference(ws3, min_col=2, max_col=3, min_row=5, max_row=9)
    cats1 = Reference(ws3, min_col=1, min_row=6, max_row=9)
    chart1.add_data(data1, titles_from_data=True)
    chart1.set_categories(cats1)
    chart1.width = 16
    chart1.height = 9.5
    ws3.add_chart(chart1, "F4")

    chart2 = BarChart()
    chart2.type = "col"
    chart2.style = 11
    chart2.title = "Factores por Herramienta (Total vs. Impacto Alto)"
    chart2.y_axis.title = "Número de Factores"
    chart2.x_axis.title = "Herramienta"
    data2 = Reference(ws3, min_col=2, max_col=3, min_row=13, max_row=16)
    cats2 = Reference(ws3, min_col=1, min_row=14, max_row=16)
    chart2.add_data(data2, titles_from_data=True)
    chart2.set_categories(cats2)
    chart2.width = 16
    chart2.height = 9.5
    ws3.add_chart(chart2, "F20")

    for col_letter, width in [("A", 24), ("B", 18), ("C", 16), ("D", 24)]:
        ws3.column_dimensions[col_letter].width = width

    # =========================================================================
    # PESTAÑA 4: Modelo de Negocio Canvas (9 Bloques con Trazabilidad)
    # =========================================================================
    ws4 = wb.create_sheet(title="Modelo de Negocio Canvas")
    ws4.views.sheetView[0].showGridLines = True
    _style_banner(ws4, 4, "LIENZO DE MODELO DE NEGOCIO (BUSINESS MODEL CANVAS — 9 BLOQUES)", subtitle)

    _apply_header_row(
        ws4,
        4,
        ["Bloque del Canvas", "Ítem", "Definición Accionable", "Trazabilidad (Estrategias / FODA)"],
    )

    r_canvas = 5
    if canvas is not None:
        canvas_dict = canvas.model_dump()
        for field_key, block_title, block_color in CANVAS_BLOCKS:
            items = canvas_dict.get(field_key, [])
            start_r = r_canvas
            for idx, item in enumerate(items, start=1):
                ws4.cell(row=r_canvas, column=1, value=block_title)
                ws4.cell(row=r_canvas, column=2, value=idx)
                ws4.cell(row=r_canvas, column=3, value=item["punto"])
                ws4.cell(row=r_canvas, column=4, value=", ".join(item["trazabilidad"]))

                for c in range(1, 5):
                    cell = ws4.cell(row=r_canvas, column=c)
                    cell.border = THIN_BORDER
                    cell.font = Font(
                        name="Calibri",
                        size=10,
                        bold=(c == 1),
                        color="0F172A",
                    )
                    cell.alignment = Alignment(
                        horizontal="center" if c in (2, 4) else "left",
                        vertical="center",
                        wrap_text=True,
                    )
                ws4.cell(row=r_canvas, column=1).fill = PatternFill("solid", fgColor=block_color)
                ws4.row_dimensions[r_canvas].height = 38
                r_canvas += 1

            if len(items) > 1:
                ws4.merge_cells(
                    start_row=start_r, start_column=1, end_row=r_canvas - 1, end_column=1
                )
    else:
        ws4.merge_cells("A5:D5")
        c = ws4.cell(row=5, column=1, value="El Business Model Canvas aún no ha sido generado.")
        c.font = Font(name="Calibri", size=10, italic=True, color="64748B")
        c.border = THIN_BORDER

    for col_letter, width in [("A", 26), ("B", 7), ("C", 74), ("D", 28)]:
        ws4.column_dimensions[col_letter].width = width

    # Ajuste de impresión apaisada en todas las hojas
    for ws in (ws1, ws2, ws3, ws4):
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True

    output = BytesIO()
    wb.save(output)
    return output.getvalue()
