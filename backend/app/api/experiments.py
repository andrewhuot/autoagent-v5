"""Experiment lifecycle endpoints."""

from __future__ import annotations

import asyncio
import datetime
import json
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.engine.constraints import PolicyProfile
from app.engine.orchestrator import HybridSearchOrchestrator
from app.models.agent_tree import AgentTree
from app.models.experiment import Experiment, ExperimentCandidate
from app.models.pareto import ParetoArchive as ParetoArchiveModel
from app.schemas.api import (
    CandidateResponse,
    ExperimentCreate,
    ExperimentResponse,
    ExperimentStatusResponse,
)

router = APIRouter(prefix="/api/experiments", tags=["experiments"])

# Map string profile names to enum
PROFILE_MAP = {
    "strict": PolicyProfile.STRICT_SAFETY_ENTERPRISE,
    "low_latency": PolicyProfile.LOW_LATENCY_INTERNAL,
    "balanced": PolicyProfile.BALANCED_EXPERIMENTATION,
}

# Track running experiments for progress updates
_running_experiments: dict[int, dict[str, Any]] = {}


def get_experiment_progress(experiment_id: int) -> dict[str, Any] | None:
    """Get current progress for a running experiment."""
    return _running_experiments.get(experiment_id)


@router.get("", response_model=list[ExperimentResponse])
async def list_experiments(session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(Experiment).order_by(Experiment.created_at.desc())
    )
    experiments = result.scalars().all()
    return [_experiment_to_response(e) for e in experiments]


@router.post("", response_model=ExperimentResponse, status_code=201)
async def create_experiment(
    data: ExperimentCreate,
    session: AsyncSession = Depends(get_session),
):
    tree = await session.get(AgentTree, data.tree_id)
    if not tree:
        raise HTTPException(status_code=404, detail="Tree not found")

    experiment = Experiment(
        tree_id=data.tree_id,
        profile_id=data.profile_id,
        operator_family=data.operator_family,
        risk_tier=data.risk_tier,
        budget=data.budget,
        status="pending",
    )
    session.add(experiment)
    await session.commit()
    await session.refresh(experiment)
    return _experiment_to_response(experiment)


@router.post("/{experiment_id}/start", response_model=ExperimentStatusResponse)
async def start_experiment(
    experiment_id: int,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
):
    experiment = await session.get(Experiment, experiment_id)
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")
    if experiment.status != "pending":
        raise HTTPException(
            status_code=400,
            detail=f"Experiment is {experiment.status}, not pending",
        )

    experiment.status = "running"
    experiment.started_at = datetime.datetime.now(datetime.timezone.utc)
    await session.commit()

    # Determine profile
    profile_str = "balanced"
    if experiment.results:
        try:
            r = json.loads(experiment.results)
            profile_str = r.get("constraint_profile", "balanced")
        except (json.JSONDecodeError, TypeError):
            pass

    profile = PROFILE_MAP.get(profile_str, PolicyProfile.BALANCED_EXPERIMENTATION)

    # Run experiment in background
    background_tasks.add_task(
        _run_experiment_task,
        experiment_id,
        experiment.tree_id,
        experiment.budget,
        profile,
    )

    return ExperimentStatusResponse(
        id=experiment.id,
        status="running",
        steps_completed=0,
        budget=experiment.budget,
        progress_pct=0.0,
    )


@router.get("/{experiment_id}/status", response_model=ExperimentStatusResponse)
async def get_experiment_status(
    experiment_id: int,
    session: AsyncSession = Depends(get_session),
):
    experiment = await session.get(Experiment, experiment_id)
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")

    progress = get_experiment_progress(experiment_id)
    front_size = None
    hypervolume = None
    if progress:
        front_size = progress.get("front_size")
        hypervolume = progress.get("hypervolume")

    pct = (
        (experiment.steps_completed / experiment.budget * 100)
        if experiment.budget > 0
        else 0.0
    )

    return ExperimentStatusResponse(
        id=experiment.id,
        status=experiment.status,
        steps_completed=experiment.steps_completed,
        budget=experiment.budget,
        progress_pct=round(pct, 1),
        front_size=front_size,
        hypervolume=hypervolume,
    )


@router.get("/{experiment_id}/candidates", response_model=list[CandidateResponse])
async def list_candidates(
    experiment_id: int,
    session: AsyncSession = Depends(get_session),
):
    experiment = await session.get(Experiment, experiment_id)
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")

    result = await session.execute(
        select(ExperimentCandidate)
        .where(ExperimentCandidate.experiment_id == experiment_id)
        .order_by(ExperimentCandidate.created_at.desc())
    )
    candidates = result.scalars().all()
    return [_candidate_to_response(c) for c in candidates]


async def _run_experiment_task(
    experiment_id: int,
    tree_id: int,
    budget: int,
    profile: PolicyProfile,
) -> None:
    """Background task to run the HSO loop."""
    from app.database import async_session

    _running_experiments[experiment_id] = {"step": 0, "budget": budget}

    async def progress_callback(data: dict[str, Any]) -> None:
        _running_experiments[experiment_id] = data
        # Also update the DB with steps_completed
        async with async_session() as session:
            exp = await session.get(Experiment, experiment_id)
            if exp:
                exp.steps_completed = data.get("step", 0)
                await session.commit()

    try:
        orchestrator = HybridSearchOrchestrator(seed=experiment_id)
        result = await orchestrator.run_experiment(
            tree_id=tree_id,
            profile=profile,
            budget=budget,
            progress_callback=progress_callback,
        )

        # Store results
        async with async_session() as session:
            exp = await session.get(Experiment, experiment_id)
            if exp:
                exp.status = "completed"
                exp.steps_completed = result.steps_completed
                exp.completed_at = datetime.datetime.now(datetime.timezone.utc)
                exp.results = json.dumps(
                    {
                        "total_candidates": result.total_candidates,
                        "feasible_count": result.feasible_count,
                        "infeasible_count": result.infeasible_count,
                        "hypervolume": result.hypervolume,
                        "duration_seconds": result.duration_seconds,
                        "baseline": result.baseline_objectives,
                        "operator_stats": result.operator_stats,
                        "front_size": len(result.front_objectives),
                        "front_objectives": result.front_objectives,
                    }
                )
                await session.commit()

                # Store Pareto archive
                archive_model = ParetoArchiveModel(
                    experiment_id=experiment_id,
                    entries=json.dumps(result.front_objectives),
                    hypervolume=result.hypervolume,
                )
                session.add(archive_model)

                # Store candidates
                for c in result.archive.feasible_front:
                    candidate = ExperimentCandidate(
                        experiment_id=experiment_id,
                        objectives=json.dumps(c.objectives.values),
                        config_patch=json.dumps(c.config_patch),
                        is_feasible=True,
                    )
                    session.add(candidate)

                for c in result.archive.infeasible:
                    candidate = ExperimentCandidate(
                        experiment_id=experiment_id,
                        objectives=json.dumps(c.objectives.values),
                        config_patch=json.dumps(c.config_patch),
                        is_feasible=False,
                        constraint_violations=json.dumps(c.violations),
                    )
                    session.add(candidate)

                await session.commit()

    except Exception as e:
        async with async_session() as session:
            exp = await session.get(Experiment, experiment_id)
            if exp:
                exp.status = "failed"
                exp.results = json.dumps({"error": str(e)})
                await session.commit()
    finally:
        _running_experiments.pop(experiment_id, None)


def _experiment_to_response(exp: Experiment) -> dict:
    results = None
    if exp.results:
        try:
            results = json.loads(exp.results)
        except (json.JSONDecodeError, TypeError):
            pass
    return {
        "id": exp.id,
        "tree_id": exp.tree_id,
        "profile_id": exp.profile_id,
        "status": exp.status,
        "operator_family": exp.operator_family,
        "risk_tier": exp.risk_tier,
        "budget": exp.budget,
        "steps_completed": exp.steps_completed,
        "results": results,
        "created_at": exp.created_at,
        "started_at": exp.started_at,
        "completed_at": exp.completed_at,
    }


def _candidate_to_response(c: ExperimentCandidate) -> dict:
    objectives = None
    if c.objectives:
        try:
            objectives = json.loads(c.objectives)
        except (json.JSONDecodeError, TypeError):
            pass

    config_patch = None
    if c.config_patch:
        try:
            config_patch = json.loads(c.config_patch)
        except (json.JSONDecodeError, TypeError):
            pass

    violations = None
    if c.constraint_violations:
        try:
            violations = json.loads(c.constraint_violations)
        except (json.JSONDecodeError, TypeError):
            pass

    return {
        "id": c.id,
        "experiment_id": c.experiment_id,
        "node_id": c.node_id,
        "objectives": objectives,
        "config_patch": config_patch,
        "is_feasible": c.is_feasible,
        "constraint_violations": violations,
        "created_at": c.created_at,
    }
