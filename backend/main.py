from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select

from config import settings
from database import AsyncSessionLocal, init_db
from models.project import Project
from routers.projects import router as projects_router
from services.seed_data import build_camba_catering_seed_project


async def _seed_initial_project_if_empty() -> None:
    """Precarga el proyecto basado en la foto (Delivery Catering Comida Tradicional Camba) si la BD está vacía."""
    async with AsyncSessionLocal() as session:
        count_result = await session.execute(select(func.count()).select_from(Project))
        total = count_result.scalar_one()
        if total == 0:
            payload = build_camba_catering_seed_project()
            session.add(Project(**payload))
            await session.commit()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await init_db()
    await _seed_initial_project_if_empty()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Sistema inteligente de diagnóstico estratégico (PESTA, 5 Fuerzas de Porter, Cadena de Valor), "
        "motor determinista FODA Cruzado y generación de Business Model Canvas con exportación Excel/Word."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects_router)


@app.get("/")
async def root() -> dict:
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/api/health",
    }
