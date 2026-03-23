"""Constraint profile and checking endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.engine.constraints import (
    PROFILE_CONFIGS,
    AdaptiveConstraintManager,
    PolicyProfile,
)
from app.engine.pareto import Candidate, ObjectiveVector
from app.schemas.api import (
    ConstraintCheckRequest,
    ConstraintCheckResponse,
    ConstraintProfileResponse,
)

router = APIRouter(prefix="/api/constraints", tags=["constraints"])

PROFILE_MAP = {
    "strict": PolicyProfile.STRICT_SAFETY_ENTERPRISE,
    "low_latency": PolicyProfile.LOW_LATENCY_INTERNAL,
    "balanced": PolicyProfile.BALANCED_EXPERIMENTATION,
}

manager = AdaptiveConstraintManager()


@router.get("/profiles", response_model=list[ConstraintProfileResponse])
async def list_profiles():
    profiles = []
    for profile_enum, config in PROFILE_CONFIGS.items():
        hard_bounds_serialized = {}
        for name, (lower, upper) in config["hard_bounds"].items():
            hard_bounds_serialized[name] = [lower, upper]

        profiles.append(
            ConstraintProfileResponse(
                name=profile_enum.name,
                profile_type=profile_enum.value,
                hard_bounds=hard_bounds_serialized,
                soft_targets=config["soft_targets"],
                risk_tier=config["risk_tier"],
                approval_required=config["approval_required"],
            )
        )
    return profiles


@router.post("/check", response_model=ConstraintCheckResponse)
async def check_constraints(data: ConstraintCheckRequest):
    profile_enum = PROFILE_MAP.get(data.profile)
    if not profile_enum:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown profile: {data.profile}. Valid: {list(PROFILE_MAP.keys())}",
        )

    candidate = Candidate(
        objectives=ObjectiveVector(values=data.objectives),
    )

    result = manager.check_and_log(candidate, profile_enum)

    return ConstraintCheckResponse(
        feasible=result.feasible,
        violations=[v.description for v in result.violations],
        soft_penalty=result.soft_penalty,
        profile=data.profile,
    )
