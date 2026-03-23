"""Tests for the Hybrid Search Orchestrator."""

from __future__ import annotations

import pytest
import pytest_asyncio

from app.engine.constraints import PolicyProfile
from app.engine.orchestrator import HybridSearchOrchestrator


@pytest.mark.asyncio
class TestOrchestrator:
    async def test_full_experiment_lifecycle(self):
        orchestrator = HybridSearchOrchestrator(seed=42)
        result = await orchestrator.run_experiment(
            tree_id=1,
            profile=PolicyProfile.BALANCED_EXPERIMENTATION,
            budget=20,
        )

        assert result.steps_completed == 20
        assert result.total_candidates == 20
        assert result.feasible_count + result.infeasible_count == 20
        assert result.hypervolume >= 0.0
        assert result.duration_seconds > 0.0
        assert len(result.baseline_objectives) == 4

    async def test_strict_profile_more_infeasible(self):
        """Strict profile should reject more candidates than balanced."""
        strict_orch = HybridSearchOrchestrator(seed=42)
        balanced_orch = HybridSearchOrchestrator(seed=42)

        strict_result = await strict_orch.run_experiment(
            tree_id=1,
            profile=PolicyProfile.STRICT_SAFETY_ENTERPRISE,
            budget=50,
        )
        balanced_result = await balanced_orch.run_experiment(
            tree_id=1,
            profile=PolicyProfile.BALANCED_EXPERIMENTATION,
            budget=50,
        )

        # Strict should have at least as many infeasible
        assert strict_result.infeasible_count >= balanced_result.infeasible_count

    async def test_budget_exhaustion(self):
        orchestrator = HybridSearchOrchestrator(seed=42)
        result = await orchestrator.run_experiment(
            tree_id=1,
            profile=PolicyProfile.BALANCED_EXPERIMENTATION,
            budget=10,
        )
        assert result.steps_completed == 10
        assert result.total_candidates == 10

    async def test_pareto_front_populated(self):
        orchestrator = HybridSearchOrchestrator(seed=42)
        result = await orchestrator.run_experiment(
            tree_id=1,
            profile=PolicyProfile.BALANCED_EXPERIMENTATION,
            budget=30,
        )
        assert len(result.front_objectives) > 0
        # Each front member should have 4 objectives
        for obj in result.front_objectives:
            assert "quality" in obj
            assert "safety" in obj

    async def test_operator_stats_populated(self):
        orchestrator = HybridSearchOrchestrator(seed=42)
        result = await orchestrator.run_experiment(
            tree_id=1,
            profile=PolicyProfile.BALANCED_EXPERIMENTATION,
            budget=30,
        )
        assert len(result.operator_stats) == 3
        for name, stats in result.operator_stats.items():
            assert "count" in stats
            assert "total_reward" in stats

    async def test_progress_callback(self):
        progress_events: list[dict] = []

        async def callback(data: dict) -> None:
            progress_events.append(data)

        orchestrator = HybridSearchOrchestrator(seed=42)
        await orchestrator.run_experiment(
            tree_id=1,
            profile=PolicyProfile.BALANCED_EXPERIMENTATION,
            budget=20,
            progress_callback=callback,
        )

        assert len(progress_events) > 0
        # First event should be diagnose
        assert progress_events[0]["stage"] == "diagnose"
        # Should have search events
        search_events = [e for e in progress_events if e["stage"] == "search"]
        assert len(search_events) > 0

    async def test_custom_directions(self):
        orchestrator = HybridSearchOrchestrator(seed=42)
        result = await orchestrator.run_experiment(
            tree_id=1,
            profile=PolicyProfile.BALANCED_EXPERIMENTATION,
            budget=10,
            directions={"quality": "maximize", "cost": "minimize"},
        )
        assert result.steps_completed == 10
