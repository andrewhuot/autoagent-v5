"""Pydantic v2 request/response schemas for the API."""

from __future__ import annotations

import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


# --- Agent Tree Schemas ---

class AgentTreeCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None


class AgentTreeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None


class AgentTreeResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    created_at: datetime.datetime
    updated_at: datetime.datetime

    model_config = {"from_attributes": True}


# --- Agent Node Schemas ---

class AgentNodeCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    role: str = Field(..., min_length=1, max_length=100)
    agent_type: str = Field(..., min_length=1, max_length=100)
    parent_id: Optional[int] = None
    config: Optional[dict[str, Any]] = None
    position_x: float = 0.0
    position_y: float = 0.0


class AgentNodeResponse(BaseModel):
    id: int
    tree_id: int
    parent_id: Optional[int]
    name: str
    role: str
    agent_type: str
    config: Optional[dict[str, Any]] = None
    position_x: float
    position_y: float

    model_config = {"from_attributes": True}


# --- Experiment Schemas ---

class ExperimentCreate(BaseModel):
    tree_id: int
    profile_id: Optional[int] = None
    operator_family: Optional[str] = None
    risk_tier: str = "medium"
    budget: int = Field(default=100, ge=1, le=10000)
    constraint_profile: str = "balanced"  # strict, low_latency, balanced


class ExperimentResponse(BaseModel):
    id: int
    tree_id: int
    profile_id: Optional[int]
    status: str
    operator_family: Optional[str]
    risk_tier: str
    budget: int
    steps_completed: int
    results: Optional[dict[str, Any]] = None
    created_at: datetime.datetime
    started_at: Optional[datetime.datetime]
    completed_at: Optional[datetime.datetime]

    model_config = {"from_attributes": True}


class ExperimentStatusResponse(BaseModel):
    id: int
    status: str
    steps_completed: int
    budget: int
    progress_pct: float
    front_size: Optional[int] = None
    hypervolume: Optional[float] = None


# --- Candidate Schemas ---

class CandidateResponse(BaseModel):
    id: int
    experiment_id: int
    node_id: Optional[int]
    objectives: Optional[dict[str, float]] = None
    config_patch: Optional[dict[str, Any]] = None
    is_feasible: bool
    constraint_violations: Optional[list[str]] = None
    created_at: datetime.datetime

    model_config = {"from_attributes": True}


# --- Pareto Schemas ---

class ParetoFrontResponse(BaseModel):
    experiment_id: int
    front_size: int
    directions: dict[str, str]
    front: list[dict[str, float]]
    crowding_distances: Optional[dict[int, float]] = None


class HypervolumeResponse(BaseModel):
    experiment_id: int
    hypervolume: float
    reference_point: dict[str, float]
    front_size: int


# --- Constraint Schemas ---

class ConstraintProfileResponse(BaseModel):
    name: str
    profile_type: str
    hard_bounds: dict[str, list[Optional[float]]]
    soft_targets: dict[str, float]
    risk_tier: str
    approval_required: bool


class ConstraintCheckRequest(BaseModel):
    objectives: dict[str, float]
    profile: str = "balanced"  # strict, low_latency, balanced


class ConstraintCheckResponse(BaseModel):
    feasible: bool
    violations: list[str]
    soft_penalty: float
    profile: str


# --- Dashboard Schemas ---

class DashboardBriefing(BaseModel):
    total_trees: int
    total_experiments: int
    active_experiments: int
    completed_experiments: int
    total_deployments: int
    recent_experiments: list[ExperimentResponse]
    best_hypervolume: Optional[float] = None


class DashboardStats(BaseModel):
    total_trees: int
    total_experiments: int
    total_candidates: int
    total_feasible: int
    total_infeasible: int
    total_deployments: int
    total_safety_incidents: int
    operator_performance: dict[str, dict[str, float]]


# --- Deployment Schemas ---

class DeploymentCreate(BaseModel):
    experiment_id: int
    candidate_id: int
    strategy: str = "canary"  # canary, full, rollback
    risk_tier: str = "medium"
    approved_by: Optional[str] = None


class DeploymentResponse(BaseModel):
    id: int
    experiment_id: int
    candidate_id: int
    status: str
    strategy: str
    risk_tier: str
    approved_by: Optional[str]
    created_at: datetime.datetime
    deployed_at: Optional[datetime.datetime]
    rolled_back_at: Optional[datetime.datetime]

    model_config = {"from_attributes": True}


# --- WebSocket Schemas ---

class WSProgressMessage(BaseModel):
    experiment_id: int
    stage: str
    step: int
    budget: int
    front_size: Optional[int] = None
    hypervolume: Optional[float] = None
    operator: Optional[str] = None
    candidate_feasible: Optional[bool] = None
    baseline: Optional[dict[str, float]] = None
