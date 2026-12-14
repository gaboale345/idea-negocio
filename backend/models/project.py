from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import JSON, Boolean, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Project(Base):
    """Proyecto estratégico persistido con diagnóstico de 14 factores, motor FODA y Canvas."""

    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    tema_negocio: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    contexto_adicional: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="diagnosed")
    factores_json: Mapped[list[dict]] = mapped_column(JSON, nullable=False, default=list)
    decision_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    estrategias_json: Mapped[list[dict]] = mapped_column(JSON, nullable=False, default=list)
    canvas_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    is_seed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow
    )
