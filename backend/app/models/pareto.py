import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class ParetoArchive(Base):
    __tablename__ = "pareto_archives"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experiment_id: Mapped[int] = mapped_column(
        ForeignKey("experiments.id"), nullable=False
    )
    entries: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON list
    hypervolume: Mapped[float] = mapped_column(Float, default=0.0)
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class ParetoEntry(Base):
    __tablename__ = "pareto_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    archive_id: Mapped[int] = mapped_column(
        ForeignKey("pareto_archives.id"), nullable=False
    )
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("experiment_candidates.id"), nullable=False
    )
    objectives: Mapped[str] = mapped_column(Text, nullable=False)  # JSON objective vector
    crowding_distance: Mapped[float] = mapped_column(Float, default=0.0)
