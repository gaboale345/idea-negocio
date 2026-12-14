from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

AnalisisTipo = Literal["Externo", "Interno"]
ImpactoTipo = Literal["Alto", "Medio", "Bajo"]
HerramientaTipo = Literal["PESTA", "5 F. Porter", "Cadena de Valor"]
FodaTipo = Literal["F", "O", "D", "A"]
CuadranteTipo = Literal["FO", "FA", "DO", "DA"]


class FactorItem(BaseModel):
    numero: int = Field(..., ge=1, description="Número correlativo del factor (1 a 14 o más)")
    descripcion: str = Field(..., min_length=5, description="Descripción concreta del factor estratégico")
    analisis: AnalisisTipo = Field(..., description="Tipo de análisis: Externo o Interno")
    impacto: ImpactoTipo = Field(..., description="Nivel de impacto: Alto, Medio o Bajo")
    herramienta: HerramientaTipo = Field(..., description="Herramienta de origen")
    foda: FodaTipo = Field(..., description="Clasificación FODA: F, O, D o A")
    justificacion: str = Field(
        ..., min_length=5, description="Explicación breve del nivel de impacto y clasificación FODA"
    )


class DiagnosticFactorsResponse(BaseModel):
    """Esquema estructurado para la Fase 2 (Gemini Flash)."""

    factores: list[FactorItem] = Field(
        ...,
        min_length=14,
        max_length=14,
        description="Lista exacta de 14 factores estratégicos (1-3 PESTA, 4-7 Porter, 8-14 Cadena de Valor)",
    )


class QuadrantScore(BaseModel):
    cuadrante: CuadranteTipo
    etiqueta: Literal["MAX-MAX", "MAX-MIN", "MIN-MAX", "MIN-MIN"]
    eje_interno: Literal["F", "D"]
    eje_externo: Literal["O", "A"]
    altos_interno: int
    altos_externo: int
    total_interno: int
    total_externo: int
    puntaje: int
    valido: bool


class DecisionEngineResult(BaseModel):
    conteo_total: dict[str, int]
    conteo_altos: dict[str, int]
    puntajes: dict[str, QuadrantScore]
    cuadrante_ganador: CuadranteTipo
    etiqueta_ganadora: Literal["MAX-MAX", "MAX-MIN", "MIN-MAX", "MIN-MIN"]
    ejes_ganadores: list[str]
    puntaje_ganador: int
    hubo_empate: bool
    regla_desempate: str
    factores_filtrados_alto: list[FactorItem]
    factores_excluidos_ejes: list[FactorItem]
    factores_excluidos_total: int
    resumen_explicativo: str


class StrategyItem(BaseModel):
    codigo: str = Field(..., description="Código de estrategia, ej. FA1, FA2, FA3")
    nombre_estrategia: str = Field(..., description="Nombre ejecutivo de la estrategia")
    factores_cruzados: list[int] = Field(
        ..., min_length=2, description="Lista de números de ítems de impacto Alto que se cruzan"
    )
    accion_concreta: str = Field(..., description="Plan detallado de ejecución de la estrategia")


class CanvasItem(BaseModel):
    punto: str = Field(..., description="Punto accionable del bloque del Business Model Canvas")
    trazabilidad: list[str] = Field(
        ...,
        min_length=1,
        description="Etiquetas de estrategia y factores FODA que respaldan este punto, ej. ['FA1', 'F#8', 'A#2']",
    )


class BusinessModelCanvas(BaseModel):
    segmentos_clientes: list[CanvasItem] = Field(..., min_length=3, max_length=5)
    propuesta_valor: list[CanvasItem] = Field(..., min_length=3, max_length=5)
    canales: list[CanvasItem] = Field(..., min_length=3, max_length=5)
    relacion_clientes: list[CanvasItem] = Field(..., min_length=3, max_length=5)
    fuentes_ingresos: list[CanvasItem] = Field(..., min_length=3, max_length=5)
    recursos_clave: list[CanvasItem] = Field(..., min_length=3, max_length=5)
    actividades_clave: list[CanvasItem] = Field(..., min_length=3, max_length=5)
    socios_clave: list[CanvasItem] = Field(..., min_length=3, max_length=5)
    estructura_costos: list[CanvasItem] = Field(..., min_length=3, max_length=5)


class StrategyCanvasResponse(BaseModel):
    """Esquema estructurado para la Fase 4 (Gemini Pro)."""

    estrategias: list[StrategyItem] = Field(..., min_length=3, max_length=4)
    canvas: BusinessModelCanvas


class DiagnoseRequest(BaseModel):
    tema_negocio: str = Field(..., min_length=3, max_length=255)
    contexto_adicional: str = Field(default="", max_length=4000)


class UpdateFactorsRequest(BaseModel):
    factores: list[FactorItem] = Field(..., min_length=2)


class ProjectSummaryResponse(BaseModel):
    id: str
    tema_negocio: str
    contexto_adicional: str
    status: str
    is_seed: bool
    cuadrante_ganador: str | None = None
    puntaje_ganador: int | None = None
    factores_count: int = 0
    estrategias_count: int = 0
    created_at: datetime
    updated_at: datetime


class ProjectDetailResponse(BaseModel):
    id: str
    tema_negocio: str
    contexto_adicional: str
    status: str
    is_seed: bool
    factores: list[FactorItem]
    decision: DecisionEngineResult | None = None
    estrategias: list[StrategyItem] = Field(default_factory=list)
    canvas: BusinessModelCanvas | None = None
    created_at: datetime
    updated_at: datetime
