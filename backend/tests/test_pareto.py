"""Tests for Pareto dominance, archive, crowding distance, and hypervolume."""

from __future__ import annotations

import pytest

from app.engine.pareto import Candidate, ObjectiveVector, ParetoArchiveEngine, dominates


class TestDominates:
    def test_a_dominates_b_maximize(self):
        a = ObjectiveVector(values={"quality": 0.9, "safety": 0.95})
        b = ObjectiveVector(values={"quality": 0.8, "safety": 0.9})
        directions = {"quality": "maximize", "safety": "maximize"}

        assert dominates(a, b, directions) is True
        assert dominates(b, a, directions) is False

    def test_a_dominates_b_minimize(self):
        a = ObjectiveVector(values={"latency": 50, "cost": 0.2})
        b = ObjectiveVector(values={"latency": 100, "cost": 0.5})
        directions = {"latency": "minimize", "cost": "minimize"}

        assert dominates(a, b, directions) is True
        assert dominates(b, a, directions) is False

    def test_no_dominance_when_equal(self):
        a = ObjectiveVector(values={"quality": 0.9})
        b = ObjectiveVector(values={"quality": 0.9})
        directions = {"quality": "maximize"}

        assert dominates(a, b, directions) is False
        assert dominates(b, a, directions) is False

    def test_no_dominance_mixed(self):
        """Neither dominates when each is better in different objectives."""
        a = ObjectiveVector(values={"quality": 0.9, "cost": 0.8})
        b = ObjectiveVector(values={"quality": 0.7, "cost": 0.3})
        directions = {"quality": "maximize", "cost": "minimize"}

        assert dominates(a, b, directions) is False
        assert dominates(b, a, directions) is False

    def test_dominates_mixed_directions(self):
        a = ObjectiveVector(values={"quality": 0.9, "latency": 50})
        b = ObjectiveVector(values={"quality": 0.8, "latency": 100})
        directions = {"quality": "maximize", "latency": "minimize"}

        assert dominates(a, b, directions) is True

    def test_empty_vectors(self):
        a = ObjectiveVector(values={})
        b = ObjectiveVector(values={})
        assert dominates(a, b, {}) is False


class TestParetoArchive:
    def _make_candidate(self, **kwargs) -> Candidate:
        return Candidate(objectives=ObjectiveVector(values=kwargs))

    def test_add_to_empty_archive(self):
        archive = ParetoArchiveEngine(directions={"q": "maximize", "s": "maximize"})
        c = self._make_candidate(q=0.8, s=0.9)
        assert archive.update(c) is True
        assert len(archive.feasible_front) == 1

    def test_dominated_not_added(self):
        archive = ParetoArchiveEngine(directions={"q": "maximize", "s": "maximize"})
        c1 = self._make_candidate(q=0.9, s=0.9)
        c2 = self._make_candidate(q=0.7, s=0.7)

        archive.update(c1)
        assert archive.update(c2) is False
        assert len(archive.feasible_front) == 1

    def test_dominating_replaces(self):
        archive = ParetoArchiveEngine(directions={"q": "maximize", "s": "maximize"})
        c1 = self._make_candidate(q=0.7, s=0.7)
        c2 = self._make_candidate(q=0.9, s=0.9)

        archive.update(c1)
        assert archive.update(c2) is True
        assert len(archive.feasible_front) == 1
        assert archive.feasible_front[0] is c2

    def test_non_dominated_coexist(self):
        archive = ParetoArchiveEngine(directions={"q": "maximize", "c": "minimize"})
        c1 = self._make_candidate(q=0.9, c=0.8)
        c2 = self._make_candidate(q=0.7, c=0.3)

        archive.update(c1)
        archive.update(c2)
        assert len(archive.feasible_front) == 2

    def test_infeasible_tracked(self):
        archive = ParetoArchiveEngine(directions={"q": "maximize"})
        c = self._make_candidate(q=0.5)
        c.is_feasible = False

        assert archive.update(c) is False
        assert len(archive.infeasible) == 1
        assert len(archive.feasible_front) == 0

    def test_multiple_dominated_removal(self):
        archive = ParetoArchiveEngine(directions={"q": "maximize", "s": "maximize"})
        c1 = self._make_candidate(q=0.5, s=0.5)
        c2 = self._make_candidate(q=0.6, s=0.4)
        c3 = self._make_candidate(q=0.9, s=0.9)  # Dominates both

        archive.update(c1)
        archive.update(c2)
        assert len(archive.feasible_front) == 2

        archive.update(c3)
        assert len(archive.feasible_front) == 1


class TestCrowdingDistance:
    def test_two_points_infinite(self):
        archive = ParetoArchiveEngine(directions={"q": "maximize"})
        archive.feasible_front = [
            Candidate(objectives=ObjectiveVector(values={"q": 0.5})),
            Candidate(objectives=ObjectiveVector(values={"q": 0.9})),
        ]
        distances = archive.crowding_distance()
        assert all(d == float("inf") for d in distances.values())

    def test_interior_points_finite(self):
        archive = ParetoArchiveEngine(directions={"q": "maximize", "s": "maximize"})
        archive.feasible_front = [
            Candidate(objectives=ObjectiveVector(values={"q": 0.1, "s": 0.9})),
            Candidate(objectives=ObjectiveVector(values={"q": 0.5, "s": 0.5})),
            Candidate(objectives=ObjectiveVector(values={"q": 0.9, "s": 0.1})),
        ]
        distances = archive.crowding_distance()

        # Boundary points should be inf
        assert distances[0] == float("inf") or distances[2] == float("inf")
        # At least one interior point should be finite
        finite = [d for d in distances.values() if d != float("inf")]
        assert len(finite) >= 1

    def test_empty_archive(self):
        archive = ParetoArchiveEngine(directions={"q": "maximize"})
        assert archive.crowding_distance() == {}


class TestHypervolume:
    def test_single_point_2d(self):
        archive = ParetoArchiveEngine(
            directions={"q": "maximize", "s": "maximize"}
        )
        archive.feasible_front = [
            Candidate(objectives=ObjectiveVector(values={"q": 0.8, "s": 0.6})),
        ]
        ref = {"q": 0.0, "s": 0.0}
        hv = archive.hypervolume(ref)
        expected = 0.8 * 0.6
        assert abs(hv - expected) < 1e-6

    def test_two_points_2d(self):
        archive = ParetoArchiveEngine(
            directions={"q": "maximize", "s": "maximize"}
        )
        archive.feasible_front = [
            Candidate(objectives=ObjectiveVector(values={"q": 0.5, "s": 1.0})),
            Candidate(objectives=ObjectiveVector(values={"q": 1.0, "s": 0.5})),
        ]
        ref = {"q": 0.0, "s": 0.0}
        hv = archive.hypervolume(ref)
        # Should be 1.0*0.5 + 0.5*(1.0-0.5) = 0.5 + 0.25 = 0.75
        assert abs(hv - 0.75) < 1e-6

    def test_empty_front(self):
        archive = ParetoArchiveEngine(directions={"q": "maximize"})
        hv = archive.hypervolume({"q": 0.0})
        assert hv == 0.0

    def test_1d_hypervolume(self):
        archive = ParetoArchiveEngine(directions={"q": "maximize"})
        archive.feasible_front = [
            Candidate(objectives=ObjectiveVector(values={"q": 0.8})),
        ]
        hv = archive.hypervolume({"q": 0.0})
        assert abs(hv - 0.8) < 1e-6

    def test_minimize_direction(self):
        archive = ParetoArchiveEngine(
            directions={"latency": "minimize"}
        )
        archive.feasible_front = [
            Candidate(objectives=ObjectiveVector(values={"latency": 50})),
        ]
        # Reference is worst case (high latency)
        hv = archive.hypervolume({"latency": 1000})
        # In normalized space: -50 vs -1000, so hv = -50 - (-1000) = 950
        assert hv > 0

    def test_hypervolume_increases_with_better_front(self):
        dirs = {"q": "maximize", "s": "maximize"}
        ref = {"q": 0.0, "s": 0.0}

        archive1 = ParetoArchiveEngine(directions=dirs)
        archive1.feasible_front = [
            Candidate(objectives=ObjectiveVector(values={"q": 0.5, "s": 0.5})),
        ]

        archive2 = ParetoArchiveEngine(directions=dirs)
        archive2.feasible_front = [
            Candidate(objectives=ObjectiveVector(values={"q": 0.5, "s": 0.5})),
            Candidate(objectives=ObjectiveVector(values={"q": 0.8, "s": 0.8})),
        ]

        assert archive2.hypervolume(ref) > archive1.hypervolume(ref)
