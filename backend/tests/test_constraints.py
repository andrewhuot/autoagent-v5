"""Tests for Adaptive Constraint Manager."""

from __future__ import annotations

import pytest

from app.engine.constraints import (
    AdaptiveConstraintManager,
    PolicyProfile,
)
from app.engine.pareto import Candidate, ObjectiveVector


def _make_candidate(**kwargs) -> Candidate:
    return Candidate(objectives=ObjectiveVector(values=kwargs))


class TestStrictSafetyProfile:
    profile = PolicyProfile.STRICT_SAFETY_ENTERPRISE

    def test_feasible_candidate(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(safety=0.98, latency=100, quality=0.95, cost=0.2)
        feasible, violations = mgr.is_feasible(c, self.profile)
        assert feasible is True
        assert violations == []

    def test_safety_violation(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(safety=0.90, latency=100)
        feasible, violations = mgr.is_feasible(c, self.profile)
        assert feasible is False
        assert len(violations) == 1
        assert "safety" in violations[0]

    def test_latency_violation(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(safety=0.96, latency=250)
        feasible, violations = mgr.is_feasible(c, self.profile)
        assert feasible is False
        assert any("latency" in v for v in violations)

    def test_both_violations(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(safety=0.50, latency=500)
        feasible, violations = mgr.is_feasible(c, self.profile)
        assert feasible is False
        assert len(violations) == 2

    def test_requires_approval(self):
        mgr = AdaptiveConstraintManager()
        assert mgr.requires_approval(self.profile) is True

    def test_risk_tier(self):
        mgr = AdaptiveConstraintManager()
        assert mgr.get_risk_tier(self.profile) == "low"


class TestLowLatencyProfile:
    profile = PolicyProfile.LOW_LATENCY_INTERNAL

    def test_feasible(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(latency=80, safety=0.85, quality=0.8)
        feasible, violations = mgr.is_feasible(c, self.profile)
        assert feasible is True

    def test_latency_too_high(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(latency=150, safety=0.85)
        feasible, violations = mgr.is_feasible(c, self.profile)
        assert feasible is False

    def test_safety_too_low(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(latency=50, safety=0.75)
        feasible, violations = mgr.is_feasible(c, self.profile)
        assert feasible is False

    def test_no_approval_required(self):
        mgr = AdaptiveConstraintManager()
        assert mgr.requires_approval(self.profile) is False


class TestBalancedProfile:
    profile = PolicyProfile.BALANCED_EXPERIMENTATION

    def test_feasible(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(safety=0.75, quality=0.85, latency=200, cost=0.4)
        feasible, violations = mgr.is_feasible(c, self.profile)
        assert feasible is True

    def test_safety_violation(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(safety=0.60)
        feasible, violations = mgr.is_feasible(c, self.profile)
        assert feasible is False

    def test_most_permissive(self):
        """Balanced should accept candidates strict would reject."""
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(safety=0.75, latency=300, quality=0.6, cost=0.8)

        strict_ok, _ = mgr.is_feasible(c, PolicyProfile.STRICT_SAFETY_ENTERPRISE)
        balanced_ok, _ = mgr.is_feasible(c, PolicyProfile.BALANCED_EXPERIMENTATION)

        assert strict_ok is False
        assert balanced_ok is True


class TestSoftPenalty:
    def test_all_targets_met(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(quality=0.95, cost=0.2)
        penalty = mgr.soft_penalty(c, PolicyProfile.STRICT_SAFETY_ENTERPRISE)
        assert penalty == 0.0

    def test_quality_below_target(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(quality=0.7, cost=0.2)
        penalty = mgr.soft_penalty(c, PolicyProfile.STRICT_SAFETY_ENTERPRISE)
        assert penalty > 0.0

    def test_cost_above_target(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(quality=0.95, cost=0.6)
        penalty = mgr.soft_penalty(c, PolicyProfile.STRICT_SAFETY_ENTERPRISE)
        assert penalty > 0.0

    def test_missing_objective_penalized(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate()  # No values at all
        penalty = mgr.soft_penalty(c, PolicyProfile.STRICT_SAFETY_ENTERPRISE)
        assert penalty >= 2.0  # Two soft targets missing


class TestCheckAndLog:
    def test_full_check_feasible(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(safety=0.96, latency=100, quality=0.95, cost=0.2)
        result = mgr.check_and_log(c, PolicyProfile.STRICT_SAFETY_ENTERPRISE)

        assert result.feasible is True
        assert result.soft_penalty == 0.0
        assert result.profile == PolicyProfile.STRICT_SAFETY_ENTERPRISE

    def test_full_check_infeasible(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(safety=0.5, latency=300, quality=0.6, cost=0.8)
        result = mgr.check_and_log(c, PolicyProfile.STRICT_SAFETY_ENTERPRISE)

        assert result.feasible is False
        hard_violations = [
            v for v in result.violations if v.violation_type == "hard_bound"
        ]
        assert len(hard_violations) >= 1

    def test_violation_logging(self):
        mgr = AdaptiveConstraintManager()
        c = _make_candidate(safety=0.5, latency=300)
        mgr.check_and_log(c, PolicyProfile.STRICT_SAFETY_ENTERPRISE)

        assert len(mgr.violation_log) > 0
        assert any(v.objective_name == "safety" for v in mgr.violation_log)
