"""Deployment endpoints."""

from __future__ import annotations

import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models.deployment import Deployment
from app.models.experiment import Experiment, ExperimentCandidate
from app.schemas.api import DeploymentCreate, DeploymentResponse

router = APIRouter(prefix="/api/deployments", tags=["deployments"])


@router.get("", response_model=list[DeploymentResponse])
async def list_deployments(session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(Deployment).order_by(Deployment.created_at.desc())
    )
    return result.scalars().all()


@router.post("", response_model=DeploymentResponse, status_code=201)
async def create_deployment(
    data: DeploymentCreate,
    session: AsyncSession = Depends(get_session),
):
    experiment = await session.get(Experiment, data.experiment_id)
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")

    candidate = await session.get(ExperimentCandidate, data.candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    if candidate.experiment_id != data.experiment_id:
        raise HTTPException(
            status_code=400,
            detail="Candidate does not belong to this experiment",
        )

    deployment = Deployment(
        experiment_id=data.experiment_id,
        candidate_id=data.candidate_id,
        status="pending",
        strategy=data.strategy,
        risk_tier=data.risk_tier,
        approved_by=data.approved_by,
    )
    session.add(deployment)
    await session.commit()
    await session.refresh(deployment)
    return deployment
