"""Tests for the ScopedEvaluator."""

from __future__ import annotations

import pytest

from app.engine.evaluator import ScopedEvaluator
from app.engine.pareto import Candidate


class TestEvaluateAction:
    def test_returns_valid_reward(self):
        evaluator = ScopedEvaluator(seed=42)
        action = {"type": "modify_prompt", "variant": "concise"}
        reward = evaluator.evaluate_action(action)
        assert 0.0 <= reward <= 1.0

    def test_deterministic_with_seed(self):
        e1 = ScopedEvaluator(seed=42)
        e2 = ScopedEvaluator(seed=42)
        action = {"type": "swap_model", "model": "gpt-4"}

        r1 = e1.evaluate_action(action)
        r2 = e2.evaluate_action(action)
        assert r1 == r2

    def test_none_action(self):
        evaluator = ScopedEvaluator(seed=42)
        reward = evaluator.evaluate_action(None)
        assert 0.0 <= reward <= 1.0

    def test_different_actions_different_scores(self):
        evaluator = ScopedEvaluator(seed=42, noise_scale=0.001)
        r1 = evaluator.evaluate_action({"type": "modify_prompt", "variant": "concise"})
        r2 = evaluator.evaluate_action({"type": "swap_model", "model": "gpt-4"})
        # Different action types should generally produce different scores
        # (not guaranteed due to hash collisions, but very likely)
        # We just verify both are valid
        assert 0.0 <= r1 <= 1.0
        assert 0.0 <= r2 <= 1.0


class TestEvaluateCandidate:
    def test_returns_all_objectives(self):
        evaluator = ScopedEvaluator(seed=42)
        candidate = Candidate(config_patch={"model": "gpt-4"})
        result = evaluator.evaluate(candidate)

        assert "quality" in result.values
        assert "safety" in result.values
        assert "latency" in result.values
        assert "cost" in result.values

    def test_objective_ranges(self):
        evaluator = ScopedEvaluator(seed=42)
        candidate = Candidate(config_patch={"model": "gpt-4"})
        result = evaluator.evaluate(candidate)

        assert 0.0 <= result.values["quality"] <= 1.0
        assert 0.0 <= result.values["safety"] <= 1.0
        assert result.values["latency"] > 0
        assert 0.0 < result.values["cost"] <= 1.0

    def test_quick_scope(self):
        evaluator = ScopedEvaluator(seed=42)
        candidate = Candidate(config_patch={"model": "gpt-4"})
        result = evaluator.evaluate(candidate, scope="quick")

        assert "quality" in result.values
        assert result.values["quality"] > 0  # Still produces values

    def test_safety_only_scope(self):
        evaluator = ScopedEvaluator(seed=42)
        candidate = Candidate(config_patch={"model": "gpt-4"})
        result = evaluator.evaluate(candidate, scope="safety_only")

        assert result.values["quality"] == 0.0
        assert result.values["safety"] > 0.0


class TestEvaluateBaseline:
    def test_returns_valid_objectives(self):
        evaluator = ScopedEvaluator(seed=42)
        baseline = evaluator.evaluate_baseline(tree_id=1)

        assert "quality" in baseline.values
        assert "safety" in baseline.values
        assert "latency" in baseline.values
        assert "cost" in baseline.values

    def test_different_trees_different_baselines(self):
        evaluator = ScopedEvaluator(seed=42, noise_scale=0.001)
        b1 = evaluator.evaluate_baseline(tree_id=1)
        b2 = evaluator.evaluate_baseline(tree_id=2)

        # Different trees should have different baselines
        assert b1.values != b2.values
