"""Dashboard and briefing endpoints."""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models.agent_tree import AgentTree
from app.models.deployment import Deployment
from app.models.experiment import Experiment, ExperimentCandidate
from app.models.operator import OperatorStats
from app.models.safety import SafetyIncident
from app.schemas.api import DashboardBriefing, DashboardStats

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/briefing", response_model=DashboardBriefing)
async def get_briefing(session: AsyncSession = Depends(get_session)):
    # Count trees
    tree_count = await session.scalar(select(func.count(AgentTree.id)))

    # Count experiments by status
    total_exp = await session.scalar(select(func.count(Experiment.id)))
    active_exp = await session.scalar(
        select(func.count(Experiment.id)).where(Experiment.status == "running")
    )
    completed_exp = await session.scalar(
        select(func.count(Experiment.id)).where(Experiment.status == "completed")
    )

    # Count deployments
    deploy_count = await session.scalar(select(func.count(Deployment.id)))

    # Recent experiments
    recent_result = await session.execute(
        select(Experiment).order_by(Experiment.created_at.desc()).limit(5)
    )
    recent = recent_result.scalars().all()
    recent_list = []
    for exp in recent:
        results = None
        if exp.results:
            try:
                results = json.loads(exp.results)
            except (json.JSONDecodeError, TypeError):
                pass
        recent_list.append(
            {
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
        )

    # Best hypervolume from results
    best_hv = None
    completed_result = await session.execute(
        select(Experiment).where(Experiment.status == "completed")
    )
    for exp in completed_result.scalars():
        if exp.results:
            try:
                r = json.loads(exp.results)
                hv = r.get("hypervolume")
                if hv is not None and (best_hv is None or hv > best_hv):
                    best_hv = hv
            except (json.JSONDecodeError, TypeError):
                pass

    return DashboardBriefing(
        total_trees=tree_count or 0,
        total_experiments=total_exp or 0,
        active_experiments=active_exp or 0,
        completed_experiments=completed_exp or 0,
        total_deployments=deploy_count or 0,
        recent_experiments=recent_list,
        best_hypervolume=best_hv,
    )


@router.get("/stats", response_model=DashboardStats)
async def get_stats(session: AsyncSession = Depends(get_session)):
    tree_count = await session.scalar(select(func.count(AgentTree.id)))
    exp_count = await session.scalar(select(func.count(Experiment.id)))
    cand_count = await session.scalar(select(func.count(ExperimentCandidate.id)))
    feasible_count = await session.scalar(
        select(func.count(ExperimentCandidate.id)).where(
            ExperimentCandidate.is_feasible == True
        )
    )
    infeasible_count = await session.scalar(
        select(func.count(ExperimentCandidate.id)).where(
            ExperimentCandidate.is_feasible == False
        )
    )
    deploy_count = await session.scalar(select(func.count(Deployment.id)))
    incident_count = await session.scalar(select(func.count(SafetyIncident.id)))

    # Operator stats
    op_result = await session.execute(select(OperatorStats))
    op_performance: dict[str, dict[str, float]] = {}
    for op in op_result.scalars():
        op_performance[op.operator_name] = {
            "total_runs": float(op.total_runs),
            "total_reward": op.total_reward,
            "avg_reward": op.avg_reward,
        }

    return DashboardStats(
        total_trees=tree_count or 0,
        total_experiments=exp_count or 0,
        total_candidates=cand_count or 0,
        total_feasible=feasible_count or 0,
        total_infeasible=infeasible_count or 0,
        total_deployments=deploy_count or 0,
        total_safety_incidents=incident_count or 0,
        operator_performance=op_performance,
    )
