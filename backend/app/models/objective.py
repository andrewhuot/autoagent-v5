import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class ObjectiveProfile(Base):
    __tablename__ = "objective_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    objectives: Mapped[str] = mapped_column(Text, nullable=False)  # JSON: {name: direction}
    hard_constraints: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    soft_targets: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class ObjectiveValue(Base):
    """Stores individual objective values for tracking."""
    __tablename__ = "objective_values"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    profile_id: Mapped[int] = mapped_column(Integer, nullable=False)
    objective_name: Mapped[str] = mapped_column(String(100), nullable=False)
    direction: Mapped[str] = mapped_column(String(20), nullable=False)  # maximize/minimize
    target_value: Mapped[Optional[float]] = mapped_column(nullable=True)
