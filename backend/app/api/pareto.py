"""Pareto archive/frontier endpoints."""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.engine.pareto import Candidate, ObjectiveVector, ParetoArchiveEngine
from app.models.experiment import Experiment, ExperimentCandidate
from app.models.pareto import ParetoArchive as ParetoArchiveModel
from app.schemas.api import HypervolumeResponse, ParetoFrontResponse

router = APIRouter(prefix="/api/pareto", tags=["pareto"])

DEFAULT_DIRECTIONS = {
    "quality": "maximize",
    "safety": "maximize",
    "latency": "minimize",
    "cost": "minimize",
}

DEFAULT_REF_POINT = {
    "quality": 0.0,
    "safety": 0.0,
    "latency": 1000.0,
    "cost": 2.0,
}


@router.get("/{experiment_id}", response_model=ParetoFrontResponse)
async def get_pareto_front(
    experiment_id: int,
    session: AsyncSession = Depends(get_session),
):
    experiment = await session.get(Experiment, experiment_id)
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")

    # Try to load from stored archive
    result = await session.execute(
        select(ParetoArchiveModel)
        .where(ParetoArchiveModel.experiment_id == experiment_id)
        .order_by(ParetoArchiveModel.updated_at.desc())
        .limit(1)
    )
    archive_model = result.scalar_one_or_none()

    if archive_model and archive_model.entries:
        front = json.loads(archive_model.entries)
        # Compute crowding distance
        engine = ParetoArchiveEngine(directions=DEFAULT_DIRECTIONS)
        for i, obj_dict in enumerate(front):
            c = Candidate(id=i, objectives=ObjectiveVector(values=obj_dict))
            engine.feasible_front.append(c)

        distances = engine.crowding_distance()

        return ParetoFrontResponse(
            experiment_id=experiment_id,
            front_size=len(front),
            directions=DEFAULT_DIRECTIONS,
            front=front,
            crowding_distances=distances,
        )

    # Fallback: reconstruct from candidates
    cand_result = await session.execute(
        select(ExperimentCandidate)
        .where(
            ExperimentCandidate.experiment_id == experiment_id,
            ExperimentCandidate.is_feasible == True,
        )
    )
    candidates = cand_result.scalars().all()

    engine = ParetoArchiveEngine(directions=DEFAULT_DIRECTIONS)
    for c in candidates:
        if c.objectives:
            obj = json.loads(c.objectives)
            candidate = Candidate(
                id=c.id,
                objectives=ObjectiveVector(values=obj),
                is_feasible=True,
            )
            engine.update(candidate)

    front = engine.get_front_objectives()
    distances = engine.crowding_distance()

    return ParetoFrontResponse(
        experiment_id=experiment_id,
        front_size=len(front),
        directions=DEFAULT_DIRECTIONS,
        front=front,
        crowding_distances=distances,
    )


@router.get("/{experiment_id}/hypervolume", response_model=HypervolumeResponse)
async def get_hypervolume(
    experiment_id: int,
    session: AsyncSession = Depends(get_session),
):
    experiment = await session.get(Experiment, experiment_id)
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")

    # Try stored archive first
    result = await session.execute(
        select(ParetoArchiveModel)
        .where(ParetoArchiveModel.experiment_id == experiment_id)
        .order_by(ParetoArchiveModel.updated_at.desc())
        .limit(1)
    )
    archive_model = result.scalar_one_or_none()

    if archive_model:
        return HypervolumeResponse(
            experiment_id=experiment_id,
            hypervolume=archive_model.hypervolume,
            reference_point=DEFAULT_REF_POINT,
            front_size=len(json.loads(archive_model.entries)) if archive_model.entries else 0,
        )

    # Fallback: compute from candidates
    cand_result = await session.execute(
        select(ExperimentCandidate)
        .where(
            ExperimentCandidate.experiment_id == experiment_id,
            ExperimentCandidate.is_feasible == True,
        )
    )
    candidates = cand_result.scalars().all()

    engine = ParetoArchiveEngine(directions=DEFAULT_DIRECTIONS)
    for c in candidates:
        if c.objectives:
            obj = json.loads(c.objectives)
            candidate = Candidate(
                id=c.id,
                objectives=ObjectiveVector(values=obj),
                is_feasible=True,
            )
            engine.update(candidate)

    hv = engine.hypervolume(DEFAULT_REF_POINT)

    return HypervolumeResponse(
        experiment_id=experiment_id,
        hypervolume=hv,
        reference_point=DEFAULT_REF_POINT,
        front_size=len(engine.feasible_front),
    )
