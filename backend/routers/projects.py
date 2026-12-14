from __future__ import annotations

import re
import unicodedata
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database import get_db
from exporters.excel_exporter import generate_excel_report
from exporters.word_exporter import generate_word_report
from models.project import Project
from schemas.diagnostic import (
    BusinessModelCanvas,
    DecisionEngineResult,
    DiagnoseRequest,
    FactorItem,
    ProjectDetailResponse,
    ProjectSummaryResponse,
    StrategyItem,
    UpdateFactorsRequest,
)
from services.gemini_service import GeminiService, GeminiServiceError
from services.seed_data import build_camba_catering_seed_project
from services.strategy_engine import evaluate_strategic_quadrant

router = APIRouter(prefix="/api", tags=["projects"])


def _slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", normalized).strip("-").lower()
    return (slug[:60] or "stratcanvas-report")


def _to_summary(project: Project) -> ProjectSummaryResponse:
    decision = project.decision_json or {}
    return ProjectSummaryResponse(
        id=project.id,
        tema_negocio=project.tema_negocio,
        contexto_adicional=project.contexto_adicional,
        status=project.status,
        is_seed=project.is_seed,
        cuadrante_ganador=decision.get("cuadrante_ganador"),
        puntaje_ganador=decision.get("puntaje_ganador"),
        factores_count=len(project.factores_json or []),
        estrategias_count=len(project.estrategias_json or []),
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


def _to_detail(project: Project) -> ProjectDetailResponse:
    factores = [FactorItem.model_validate(item) for item in (project.factores_json or [])]
    decision = (
        DecisionEngineResult.model_validate(project.decision_json)
        if project.decision_json
        else None
    )
    estrategias = [StrategyItem.model_validate(item) for item in (project.estrategias_json or [])]
    canvas = (
        BusinessModelCanvas.model_validate(project.canvas_json)
        if project.canvas_json
        else None
    )
    return ProjectDetailResponse(
        id=project.id,
        tema_negocio=project.tema_negocio,
        contexto_adicional=project.contexto_adicional,
        status=project.status,
        is_seed=project.is_seed,
        factores=factores,
        decision=decision,
        estrategias=estrategias,
        canvas=canvas,
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


async def _get_project_or_404(project_id: str, db: AsyncSession) -> Project:
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Proyecto '{project_id}' no encontrado.",
        )
    return project


@router.get("/health")
async def health_check() -> dict:
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "gemini_configured": bool(settings.gemini_api_key.strip()),
        "models": {
            "flash": settings.gemini_flash_model,
            "pro": settings.gemini_pro_model,
        },
    }


@router.get("/projects", response_model=list[ProjectSummaryResponse])
async def list_projects(db: AsyncSession = Depends(get_db)) -> list[ProjectSummaryResponse]:
    result = await db.execute(select(Project).order_by(desc(Project.updated_at)))
    projects = result.scalars().all()
    return [_to_summary(p) for p in projects]


@router.get("/projects/{project_id}", response_model=ProjectDetailResponse)
async def get_project(
    project_id: str, db: AsyncSession = Depends(get_db)
) -> ProjectDetailResponse:
    project = await _get_project_or_404(project_id, db)
    return _to_detail(project)


@router.post("/projects/seed-demo", response_model=ProjectDetailResponse, status_code=201)
async def create_seed_demo_project(
    db: AsyncSession = Depends(get_db),
) -> ProjectDetailResponse:
    """Crea una copia completa del proyecto modelo basado en la foto (Delivery Catering Camba)."""
    payload = build_camba_catering_seed_project()
    project = Project(**payload)
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return _to_detail(project)


@router.post("/projects/diagnose", response_model=ProjectDetailResponse, status_code=201)
async def diagnose_business_idea(
    body: DiagnoseRequest, db: AsyncSession = Depends(get_db)
) -> ProjectDetailResponse:
    """Fase 1 y 2: Genera 14 factores con Gemini Flash y precalcula el motor determinista."""
    gemini = GeminiService()
    try:
        factors = await gemini.generate_diagnostic_factors(
            tema_negocio=body.tema_negocio,
            contexto_adicional=body.contexto_adicional,
        )
    except GeminiServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    decision_dict = None
    try:
        decision = evaluate_strategic_quadrant(factors)
        decision_dict = decision.model_dump()
    except ValueError:
        decision_dict = None

    project = Project(
        tema_negocio=body.tema_negocio.strip(),
        contexto_adicional=body.contexto_adicional.strip(),
        status="diagnosed",
        is_seed=False,
        factores_json=[f.model_dump() for f in factors],
        decision_json=decision_dict,
        estrategias_json=[],
        canvas_json=None,
    )
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return _to_detail(project)


@router.put("/projects/{project_id}/factors", response_model=ProjectDetailResponse)
async def update_project_factors(
    project_id: str,
    body: UpdateFactorsRequest,
    db: AsyncSession = Depends(get_db),
) -> ProjectDetailResponse:
    """Guarda ediciones de factores (impacto, FODA, texto, agregar/eliminar) y recalcula Fase 3."""
    project = await _get_project_or_404(project_id, db)

    renumbered = [
        factor.model_copy(update={"numero": idx})
        for idx, factor in enumerate(body.factores, start=1)
    ]

    try:
        decision = evaluate_strategic_quadrant(renumbered)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    project.factores_json = [f.model_dump() for f in renumbered]
    project.decision_json = decision.model_dump()
    project.status = "diagnosed"
    project.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(project)
    return _to_detail(project)


@router.post("/projects/{project_id}/evaluate", response_model=DecisionEngineResult)
async def evaluate_project_decision(
    project_id: str, db: AsyncSession = Depends(get_db)
) -> DecisionEngineResult:
    """Ejecuta únicamente el motor determinista puro (Fase 3) sin llamar a Gemini."""
    project = await _get_project_or_404(project_id, db)
    factors = [FactorItem.model_validate(item) for item in (project.factores_json or [])]
    try:
        decision = evaluate_strategic_quadrant(factors)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    project.decision_json = decision.model_dump()
    project.updated_at = datetime.now(timezone.utc)
    await db.commit()
    return decision


@router.post("/projects/{project_id}/generate-strategy", response_model=ProjectDetailResponse)
async def generate_strategies_and_canvas(
    project_id: str, db: AsyncSession = Depends(get_db)
) -> ProjectDetailResponse:
    """
    Fase 3 (Motor Determinista en Python puro) + Fase 4 (Gemini Pro).
    Solo envía a Gemini los factores con impacto == 'Alto' del cuadrante ganador.
    """
    project = await _get_project_or_404(project_id, db)
    factors = [FactorItem.model_validate(item) for item in (project.factores_json or [])]

    try:
        decision = evaluate_strategic_quadrant(factors)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    if not decision.factores_filtrados_alto:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"El cuadrante ganador {decision.cuadrante_ganador} no posee factores con impacto 'Alto'. "
                "Cambia al menos un factor de sus ejes a impacto 'Alto' para formular estrategias."
            ),
        )

    gemini = GeminiService()
    try:
        ai_result = await gemini.generate_strategies_and_canvas(
            tema_negocio=project.tema_negocio,
            contexto_adicional=project.contexto_adicional,
            decision=decision,
        )
    except GeminiServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    project.decision_json = decision.model_dump()
    project.estrategias_json = [s.model_dump() for s in ai_result.estrategias]
    project.canvas_json = ai_result.canvas.model_dump()
    project.status = "completed"
    project.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(project)
    return _to_detail(project)


@router.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(project_id: str, db: AsyncSession = Depends(get_db)) -> Response:
    project = await _get_project_or_404(project_id, db)
    await db.delete(project)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/projects/{project_id}/export/excel")
async def export_project_excel(
    project_id: str, db: AsyncSession = Depends(get_db)
) -> Response:
    project = await _get_project_or_404(project_id, db)
    detail = _to_detail(project)
    decision = detail.decision
    if decision is None and detail.factores:
        try:
            decision = evaluate_strategic_quadrant(detail.factores)
        except ValueError:
            decision = None

    xlsx_bytes = generate_excel_report(
        tema_negocio=detail.tema_negocio,
        contexto_adicional=detail.contexto_adicional,
        factores=detail.factores,
        decision=decision,
        estrategias=detail.estrategias,
        canvas=detail.canvas,
    )
    filename = f"stratcanvas-{_slugify(detail.tema_negocio)}.xlsx"
    return Response(
        content=xlsx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/projects/{project_id}/export/word")
async def export_project_word(
    project_id: str, db: AsyncSession = Depends(get_db)
) -> Response:
    project = await _get_project_or_404(project_id, db)
    detail = _to_detail(project)
    decision = detail.decision
    if decision is None and detail.factores:
        try:
            decision = evaluate_strategic_quadrant(detail.factores)
        except ValueError:
            decision = None

    docx_bytes = generate_word_report(
        tema_negocio=detail.tema_negocio,
        contexto_adicional=detail.contexto_adicional,
        factores=detail.factores,
        decision=decision,
        estrategias=detail.estrategias,
        canvas=detail.canvas,
    )
    filename = f"stratcanvas-{_slugify(detail.tema_negocio)}.docx"
    return Response(
        content=docx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
