from __future__ import annotations

from collections.abc import Sequence

from schemas.diagnostic import (
    CuadranteTipo,
    DecisionEngineResult,
    FactorItem,
    FodaTipo,
    QuadrantScore,
)

# Orden estricto de desempate definido por la metodología de negocio:
# FA > FO > DO > DA
TIE_BREAK_PRIORITY: tuple[CuadranteTipo, ...] = ("FA", "FO", "DO", "DA")

QUADRANT_DEFINITIONS: dict[CuadranteTipo, tuple[str, str, str]] = {
    "FO": ("MAX-MAX", "F", "O"),
    "FA": ("MAX-MIN", "F", "A"),
    "DO": ("MIN-MAX", "D", "O"),
    "DA": ("MIN-MIN", "D", "A"),
}

FODA_NAMES: dict[str, str] = {
    "F": "Fortalezas",
    "O": "Oportunidades",
    "D": "Debilidades",
    "A": "Amenazas",
}


def evaluate_strategic_quadrant(factors: Sequence[FactorItem]) -> DecisionEngineResult:
    """
    Motor determinista de priorización estratégica (Fase 3 - Python puro).

    Reglas exactas:
    1. Agrupa factores en F, O, D, A.
    2. Cuenta factores con impacto == "Alto" en cada categoría: altos_F, altos_O, altos_D, altos_A.
    3. Calcula puntajes de los 4 cruces:
       - FO (MAX-MAX): altos_F + altos_O (válido solo si len(F) > 0 y len(O) > 0)
       - FA (MAX-MIN): altos_F + altos_A (válido solo si len(F) > 0 y len(A) > 0)
       - DO (MIN-MAX): altos_D + altos_O (válido solo si len(D) > 0 y len(O) > 0)
       - DA (MIN-MIN): altos_D + altos_A (válido solo si len(D) > 0 y len(A) > 0)
    4. Selecciona automáticamente el cuadrante válido con mayor puntaje.
       En empate, prioriza estrictamente: FA > FO > DO > DA.
    5. Filtrado estricto: extrae ÚNICAMENTE los factores con impacto == "Alto"
       pertenecientes a los dos ejes del cuadrante ganador.
    """
    if not factors:
        raise ValueError("La lista de factores no puede estar vacía.")

    grouped: dict[FodaTipo, list[FactorItem]] = {"F": [], "O": [], "D": [], "A": []}
    for factor in factors:
        grouped[factor.foda].append(factor)

    conteo_total: dict[str, int] = {k: len(v) for k, v in grouped.items()}
    conteo_altos: dict[str, int] = {
        k: sum(1 for item in v if item.impacto == "Alto") for k, v in grouped.items()
    }

    puntajes: dict[str, QuadrantScore] = {}
    valid_quadrants: list[QuadrantScore] = []

    for code in ("FO", "FA", "DO", "DA"):
        etiqueta, internal_axis, external_axis = QUADRANT_DEFINITIONS[code]
        total_int = conteo_total[internal_axis]
        total_ext = conteo_total[external_axis]
        altos_int = conteo_altos[internal_axis]
        altos_ext = conteo_altos[external_axis]
        valido = total_int > 0 and total_ext > 0
        puntaje = (altos_int + altos_ext) if valido else 0

        score_obj = QuadrantScore(
            cuadrante=code,
            etiqueta=etiqueta,  # type: ignore[arg-type]
            eje_interno=internal_axis,  # type: ignore[arg-type]
            eje_externo=external_axis,  # type: ignore[arg-type]
            altos_interno=altos_int,
            altos_externo=altos_ext,
            total_interno=total_int,
            total_externo=total_ext,
            puntaje=puntaje,
            valido=valido,
        )
        puntajes[code] = score_obj
        if valido:
            valid_quadrants.append(score_obj)

    if not valid_quadrants:
        raise ValueError(
            "No existe ningún cuadrante válido: se requiere al menos un factor interno (F o D) "
            "y un factor externo (O o A)."
        )

    max_score = max(q.puntaje for q in valid_quadrants)
    tied = [q for q in valid_quadrants if q.puntaje == max_score]
    hubo_empate = len(tied) > 1

    winner = min(tied, key=lambda q: TIE_BREAK_PRIORITY.index(q.cuadrante))
    winning_axes = [winner.eje_interno, winner.eje_externo]

    # Filtrado estricto: SOLO factores con impacto == "Alto" de los dos ejes ganadores
    factores_filtrados_alto = sorted(
        [
            f
            for f in factors
            if f.foda in winning_axes and f.impacto == "Alto"
        ],
        key=lambda f: f.numero,
    )

    # Factores de los ejes ganadores que se descartan por tener impacto Medio o Bajo
    factores_excluidos_ejes = sorted(
        [
            f
            for f in factors
            if f.foda in winning_axes and f.impacto != "Alto"
        ],
        key=lambda f: f.numero,
    )

    factores_excluidos_total = len(factors) - len(factores_filtrados_alto)

    eje_int_nombre = FODA_NAMES[winner.eje_interno]
    eje_ext_nombre = FODA_NAMES[winner.eje_externo]
    tie_note = (
        f" Se aplicó la regla de desempate prioritaria ({' > '.join(TIE_BREAK_PRIORITY)})."
        if hubo_empate
        else ""
    )
    resumen_explicativo = (
        f"El motor determinista seleccionó el cuadrante {winner.cuadrante} ({winner.etiqueta}) "
        f"con {winner.puntaje} puntos ({winner.altos_interno} {eje_int_nombre} de impacto Alto + "
        f"{winner.altos_externo} {eje_ext_nombre} de impacto Alto).{tie_note} "
        f"Se filtraron estrictamente {len(factores_filtrados_alto)} factores de impacto Alto "
        f"para formular estrategias cruzadas y se excluyeron {factores_excluidos_total} factores "
        f"(incluidos {len(factores_excluidos_ejes)} de impacto Medio/Bajo en los ejes ganadores)."
    )

    return DecisionEngineResult(
        conteo_total=conteo_total,
        conteo_altos=conteo_altos,
        puntajes=puntajes,
        cuadrante_ganador=winner.cuadrante,
        etiqueta_ganadora=winner.etiqueta,
        ejes_ganadores=winning_axes,
        puntaje_ganador=winner.puntaje,
        hubo_empate=hubo_empate,
        regla_desempate="FA > FO > DO > DA",
        factores_filtrados_alto=factores_filtrados_alto,
        factores_excluidos_ejes=factores_excluidos_ejes,
        factores_excluidos_total=factores_excluidos_total,
        resumen_explicativo=resumen_explicativo,
    )
