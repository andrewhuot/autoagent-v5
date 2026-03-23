import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Experiment(Base):
    __tablename__ = "experiments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tree_id: Mapped[int] = mapped_column(ForeignKey("agent_trees.id"), nullable=False)
    profile_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("objective_profiles.id"), nullable=True
    )
    status: Mapped[str] = mapped_column(
        String(50), default="pending"
    )  # pending, running, completed, failed, cancelled
    operator_family: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    risk_tier: Mapped[str] = mapped_column(String(50), default="medium")
    budget: Mapped[int] = mapped_column(Integer, default=100)
    steps_completed: Mapped[int] = mapped_column(Integer, default=0)
    results: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    started_at: Mapped[Optional[datetime.datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[Optional[datetime.datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    candidates: Mapped[list["ExperimentCandidate"]] = relationship(
        back_populates="experiment", cascade="all, delete-orphan"
    )


class ExperimentCandidate(Base):
    __tablename__ = "experiment_candidates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experiment_id: Mapped[int] = mapped_column(
        ForeignKey("experiments.id"), nullable=False
    )
    node_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("agent_nodes.id"), nullable=True
    )
    objectives: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    config_patch: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    is_feasible: Mapped[bool] = mapped_column(Boolean, default=True)
    constraint_violations: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )  # JSON
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    experiment: Mapped["Experiment"] = relationship(back_populates="candidates")
