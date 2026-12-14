from __future__ import annotations

from io import BytesIO

from docx import Document
from openpyxl import load_workbook

from exporters.excel_exporter import generate_excel_report
from exporters.word_exporter import generate_word_report
from schemas.diagnostic import BusinessModelCanvas, DecisionEngineResult, FactorItem, StrategyItem
from services.seed_data import build_camba_catering_seed_project


def _load_seed_objects():
    seed = build_camba_catering_seed_project()
    factores = [FactorItem.model_validate(f) for f in seed["factores_json"]]
    decision = DecisionEngineResult.model_validate(seed["decision_json"])
    estrategias = [StrategyItem.model_validate(s) for s in seed["estrategias_json"]]
    canvas = BusinessModelCanvas.model_validate(seed["canvas_json"])
    return seed["tema_negocio"], seed["contexto_adicional"], factores, decision, estrategias, canvas


def test_excel_exporter_sheets_formulas_validations_and_charts() -> None:
    tema, ctx, factores, decision, estrategias, canvas = _load_seed_objects()
    xlsx_bytes = generate_excel_report(tema, ctx, factores, decision, estrategias, canvas)
    assert len(xlsx_bytes) > 5000

    wb = load_workbook(BytesIO(xlsx_bytes), data_only=False)
    assert wb.sheetnames == [
        "Matriz FODA y Cruzada",
        "Diagnóstico 14 Factores",
        "Resumen y Gráficos",
        "Modelo de Negocio Canvas",
    ]

    # Pestaña 2: fórmulas =IF(...) y validación de datos
    ws2 = wb["Diagnóstico 14 Factores"]
    assert str(ws2["G5"].value).startswith("=IF(")
    assert str(ws2["G18"].value).startswith("=IF(")
    assert len(ws2.data_validations.dataValidation) >= 2

    # Pestaña 3: fórmulas =COUNTIF, =COUNTIFS, =SUM y 2 BarCharts
    ws3 = wb["Resumen y Gráficos"]
    assert str(ws3["B6"].value).startswith("=COUNTIF(")
    assert str(ws3["C6"].value).startswith("=COUNTIFS(")
    assert str(ws3["B10"].value) == "=SUM(B6:B9)"
    assert str(ws3["B14"].value).startswith("=COUNTIF(")
    assert str(ws3["B17"].value) == "=SUM(B14:B16)"
    assert str(ws3["B21"].value).startswith("=COUNTIF(")
    assert str(ws3["B24"].value) == "=SUM(B21:B23)"
    assert len(ws3._charts) == 2

    # Pestaña 4: los 9 bloques del Canvas presentes
    ws4 = wb["Modelo de Negocio Canvas"]
    canvas_text = "\n".join(str(row[0].value or "") for row in ws4.iter_rows(min_row=5, max_col=1))
    for expected_block in (
        "Segmentos de Clientes",
        "Propuesta de Valor",
        "Canales",
        "Relación con Clientes",
        "Fuentes de Ingresos",
        "Recursos Clave",
        "Actividades Clave",
        "Socios Clave",
        "Estructura de Costos",
    ):
        assert expected_block in canvas_text


def test_word_exporter_structure_and_tables() -> None:
    tema, ctx, factores, decision, estrategias, canvas = _load_seed_objects()
    docx_bytes = generate_word_report(tema, ctx, factores, decision, estrategias, canvas)
    assert len(docx_bytes) > 5000

    doc = Document(BytesIO(docx_bytes))
    full_text = "\n".join(p.text for p in doc.paragraphs)
    assert "1. Resumen Metodológico" in full_text
    assert "2. Diagnóstico Estratégico de Factores" in full_text
    assert "3. Motor Determinista de Decisión y Cuadrante Ganador" in full_text
    assert "4. Estrategias Cruzadas Prioritarias" in full_text
    assert "5. Lienzo de Modelo de Negocio (Business Model Canvas)" in full_text

    # Banner + tabla de factores + tabla de cuadrantes + tabla de estrategias + tabla de canvas = 5 tablas
    assert len(doc.tables) == 5
    # La tabla de Canvas debe tener cabecera + 9 bloques = 10 filas
    assert len(doc.tables[4].rows) == 10
