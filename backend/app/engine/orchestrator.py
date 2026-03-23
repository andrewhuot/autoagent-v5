"""Hybrid Search Orchestrator - the main HSO loop."""

from __future__ import annotations

import asyncio
import json
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Coroutine, Optional

from app.engine.bandit import UCBBandit
from app.engine.constraints import AdaptiveConstraintManager, PolicyProfile
from app.engine.evaluator import ScopedEvaluator
from app.engine.operators import (
    BaseOperator,
    BayesianOptOperator,
    EvolutionaryOperator,
    MCTSSearchOperator,
)
from app.engine.pareto import Candidate, ParetoArchiveEngine


@dataclass
class ExperimentResult:
    """Result of a completed experiment run."""

    archive: ParetoArchiveEngine
    steps_completed: int
    total_candidates: int
    feasible_count: int
    infeasible_count: int
    baseline_objectives: dict[str, float]
    hypervolume: float
    operator_stats: dict[str, dict[str, float]]
    duration_seconds: float
    front_objectives: list[dict[str, float]]


# Type alias for progress callback
ProgressCallback = Callable[[dict[str, Any]], Coroutine[Any, Any, None]]


class HybridSearchOrchestrator:
    """Orchestrates the full HSO experiment lifecycle:
    diagnose -> propose -> evaluate -> rank -> archive.
    """

    def __init__(
        self,
        evaluator: Optional[ScopedEvaluator] = None,
        constraints: Optional[AdaptiveConstraintManager] = None,
        seed: Optional[int] = None,
    ):
        self.evaluator = evaluator or ScopedEvaluator(seed=seed)
        self.constraints = constraints or AdaptiveConstraintManager()

        # Initialize operators
        self.operators: dict[str, BaseOperator] = {
            "mcts": MCTSSearchOperator(seed=seed),
            "bayesian_opt": BayesianOptOperator(
                seed=(seed + 1) if seed is not None else None
            ),
            "evolutionary": EvolutionaryOperator(
                seed=(seed + 2) if seed is not None else None
            ),
        }

        # Initialize bandit for operator selection
        self.bandit = UCBBandit(arms=list(self.operators.keys()))

    async def run_experiment(
        self,
        tree_id: int,
        profile: PolicyProfile,
        budget: int = 100,
        directions: Optional[dict[str, str]] = None,
        progress_callback: Optional[ProgressCallback] = None,
    ) -> ExperimentResult:
        """Full lifecycle: diagnose -> propose -> evaluate -> rank -> archive.

        Args:
            tree_id: The agent tree being optimized.
            profile: Constraint profile to apply.
            budget: Number of search iterations.
            directions: Objective directions. Defaults to standard 4-objective.
            progress_callback: Async callback for live progress updates.
        """
        start_time = time.monotonic()

        if directions is None:
            directions = {
                "quality": "maximize",
                "safety": "maximize",
                "latency": "minimize",
                "cost": "minimize",
            }

        # Initialize archive
        archive = ParetoArchiveEngine(directions=directions)

        # Stage A: Diagnose baseline
        baseline = self.evaluator.evaluate_baseline(tree_id)

        if progress_callback:
            await progress_callback(
                {
                    "stage": "diagnose",
                    "step": 0,
                    "budget": budget,
                    "baseline": baseline.values,
                }
            )

        total_candidates = 0
        feasible_count = 0
        infeasible_count = 0

        # Stage B-E: Search loop
        for step in range(budget):
            # Select operator via bandit
            operator_name = self.bandit.select()
            operator = self.operators[operator_name]

            # Generate candidate
            candidate = operator.generate_candidate(tree_id, archive)

            # Evaluate candidate
            result = self.evaluator.evaluate(candidate)
            candidate.objectives = result
            total_candidates += 1

            # Check constraints
            constraint_result = self.constraints.check_and_log(candidate, profile)
            candidate.is_feasible = constraint_result.feasible
            candidate.violations = constraint_result.violation_names

            if not constraint_result.feasible:
                infeasible_count += 1
                archive.update(candidate)  # Goes to infeasible list
                # Penalize operator for infeasible result
                self.bandit.update(operator_name, 0.0)
            else:
                feasible_count += 1
                added = archive.update(candidate)

                # Reward operator based on whether it improved the front
                reward = 0.7 if added else 0.3
                # Bonus for low soft penalty
                reward -= constraint_result.soft_penalty * 0.1
                reward = max(0.0, min(1.0, reward))
                self.bandit.update(operator_name, reward)

            # Progress update
            if progress_callback and (step % max(1, budget // 20) == 0 or step == budget - 1):
                ref_point = {"quality": 0.0, "safety": 0.0, "latency": 1000.0, "cost": 2.0}
                hv = archive.hypervolume(ref_point)
                await progress_callback(
                    {
                        "stage": "search",
                        "step": step + 1,
                        "budget": budget,
                        "front_size": len(archive.feasible_front),
                        "infeasible_count": infeasible_count,
                        "hypervolume": hv,
                        "operator": operator_name,
                        "candidate_feasible": constraint_result.feasible,
                    }
                )

            # Yield control to event loop periodically
            if step % 10 == 0:
                await asyncio.sleep(0)

        # Compute final hypervolume
        ref_point = {"quality": 0.0, "safety": 0.0, "latency": 1000.0, "cost": 2.0}
        final_hv = archive.hypervolume(ref_point)

        duration = time.monotonic() - start_time
        if duration == 0.0:
            duration = 0.001  # Minimum resolution

        return ExperimentResult(
            archive=archive,
            steps_completed=budget,
            total_candidates=total_candidates,
            feasible_count=feasible_count,
            infeasible_count=infeasible_count,
            baseline_objectives=baseline.values,
            hypervolume=final_hv,
            operator_stats=self.bandit.get_stats(),
            duration_seconds=round(duration, 6),
            front_objectives=archive.get_front_objectives(),
        )
