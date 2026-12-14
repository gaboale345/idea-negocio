from __future__ import annotations

import pytest

from schemas.diagnostic import FactorItem
from services.seed_data import get_camba_catering_factors
from services.strategy_engine import evaluate_strategic_quadrant


def _make_factor(
    numero: int,
    foda: str,
    impacto: str,
    herramienta: str | None = None,
) -> FactorItem:
    analisis = "Interno" if foda in ("F", "D") else "Externo"
    if herramienta is None:
        herramienta = "Cadena de Valor" if analisis == "Interno" else "PESTA"
    return FactorItem(
        numero=numero,
        descripcion=f"Factor estratégico de prueba número {numero} ({foda}/{impacto})",
        analisis=analisis,  # type: ignore[arg-type]
        impacto=impacto,  # type: ignore[arg-type]
        herramienta=herramienta,  # type: ignore[arg-type]
        foda=foda,  # type: ignore[arg-type]
        justificacion="Justificación analítica verificada para pruebas unitarias.",
    )


def test_camba_catering_seed_structure_and_winner() -> None:
    factors = get_camba_catering_factors()
    assert len(factors) == 14

    # Verificar distribución metodológica exacta 1-3 PESTA, 4-7 Porter, 8-14 Cadena de Valor
    for f in factors:
        if 1 <= f.numero <= 3:
            assert f.herramienta == "PESTA"
            assert f.analisis == "Externo"
            assert f.foda in ("O", "A")
        elif 4 <= f.numero <= 7:
            assert f.herramienta == "5 F. Porter"
            assert f.analisis == "Externo"
            assert f.foda in ("O", "A")
        else:
            assert f.herramienta == "Cadena de Valor"
            assert f.analisis == "Interno"
            assert f.foda in ("F", "D")

    result = evaluate_strategic_quadrant(factors)
    assert result.conteo_altos == {"F": 4, "O": 2, "D": 1, "A": 3}
    assert result.puntajes["FO"].puntaje == 6
    assert result.puntajes["FA"].puntaje == 7
    assert result.puntajes["DO"].puntaje == 3
    assert result.puntajes["DA"].puntaje == 4
    assert result.cuadrante_ganador == "FA"
    assert result.etiqueta_ganadora == "MAX-MIN"
    assert result.puntaje_ganador == 7
    assert result.hubo_empate is False

    # Filtrado estricto: solo Alto de F (8,9,10,11) y A (2,4,5). #7 (A, Medio) debe ser excluido.
    filtered_nums = [f.numero for f in result.factores_filtrados_alto]
    assert filtered_nums == [2, 4, 5, 8, 9, 10, 11]
    assert all(f.impacto == "Alto" for f in result.factores_filtrados_alto)
    assert [f.numero for f in result.factores_excluidos_ejes] == [7]


def test_tie_break_priority_fa_over_fo() -> None:
    factors = [
        _make_factor(1, "F", "Alto"),
        _make_factor(2, "F", "Alto"),
        _make_factor(3, "O", "Alto"),
        _make_factor(4, "A", "Alto"),
        _make_factor(5, "D", "Medio"),
    ]
    # FO = 2+1 = 3, FA = 2+1 = 3 -> Empate -> gana FA
    result = evaluate_strategic_quadrant(factors)
    assert result.puntajes["FO"].puntaje == 3
    assert result.puntajes["FA"].puntaje == 3
    assert result.hubo_empate is True
    assert result.cuadrante_ganador == "FA"


def test_tie_break_priority_fo_over_do() -> None:
    factors = [
        _make_factor(1, "F", "Alto"),
        _make_factor(2, "D", "Alto"),
        _make_factor(3, "O", "Alto"),
        _make_factor(4, "O", "Alto"),
    ]
    # FO = 1+2 = 3, DO = 1+2 = 3 (A vacío => FA/DA inválidos) -> gana FO
    result = evaluate_strategic_quadrant(factors)
    assert result.puntajes["FA"].valido is False
    assert result.puntajes["DA"].valido is False
    assert result.puntajes["FO"].puntaje == 3
    assert result.puntajes["DO"].puntaje == 3
    assert result.hubo_empate is True
    assert result.cuadrante_ganador == "FO"


def test_tie_break_priority_do_over_da() -> None:
    factors = [
        _make_factor(1, "D", "Alto"),
        _make_factor(2, "D", "Alto"),
        _make_factor(3, "O", "Alto"),
        _make_factor(4, "A", "Alto"),
    ]
    # F vacío -> FO y FA inválidos; DO = 3, DA = 3 -> gana DO
    result = evaluate_strategic_quadrant(factors)
    assert result.puntajes["FO"].valido is False
    assert result.puntajes["FA"].valido is False
    assert result.puntajes["DO"].puntaje == 3
    assert result.puntajes["DA"].puntaje == 3
    assert result.cuadrante_ganador == "DO"


def test_da_wins_when_highest_score() -> None:
    factors = [
        _make_factor(1, "D", "Alto"),
        _make_factor(2, "D", "Alto"),
        _make_factor(3, "A", "Alto"),
        _make_factor(4, "A", "Alto"),
        _make_factor(5, "A", "Medio"),
        _make_factor(6, "F", "Bajo"),
        _make_factor(7, "O", "Medio"),
    ]
    result = evaluate_strategic_quadrant(factors)
    assert result.cuadrante_ganador == "DA"
    assert result.etiqueta_ganadora == "MIN-MIN"
    assert result.puntaje_ganador == 4
    assert [f.numero for f in result.factores_filtrados_alto] == [1, 2, 3, 4]
    assert [f.numero for f in result.factores_excluidos_ejes] == [5]


def test_invalid_when_missing_internal_or_external_axis() -> None:
    only_external = [
        _make_factor(1, "O", "Alto"),
        _make_factor(2, "A", "Alto"),
    ]
    with pytest.raises(ValueError, match="ningún cuadrante válido"):
        evaluate_strategic_quadrant(only_external)

    with pytest.raises(ValueError, match="no puede estar vacía"):
        evaluate_strategic_quadrant([])
