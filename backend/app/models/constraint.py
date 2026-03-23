import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class ConstraintPolicy(Base):
    __tablename__ = "constraint_policies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    profile_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # strict, low_latency, balanced
    hard_bounds: Mapped[str] = mapped_column(Text, nullable=False)  # JSON
    soft_targets: Mapped[str] = mapped_column(Text, nullable=False)  # JSON
    risk_tier: Mapped[str] = mapped_column(String(50), default="medium")
    approval_required: Mapped[bool] = mapped_column(Boolean, default=False)
    version: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class ConstraintViolation(Base):
    __tablename__ = "constraint_violations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("experiment_candidates.id"), nullable=False
    )
    policy_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("constraint_policies.id"), nullable=True
    )
    violation_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # hard_bound, soft_target
    objective_name: Mapped[str] = mapped_column(String(100), nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    bound: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
