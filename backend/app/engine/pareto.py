"""Real Pareto dominance, archive management, crowding distance, and hypervolume computation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ObjectiveVector:
    """Vector of named objective values."""

    values: dict[str, float] = field(default_factory=dict)

    def __getitem__(self, key: str) -> float:
        return self.values[key]

    def __setitem__(self, key: str, value: float) -> None:
        self.values[key] = value

    def keys(self) -> list[str]:
        return list(self.values.keys())


@dataclass
class Candidate:
    """A candidate solution with its objective vector and metadata."""

    id: Optional[int] = None
    objectives: ObjectiveVector = field(default_factory=ObjectiveVector)
    config_patch: dict = field(default_factory=dict)
    is_feasible: bool = True
    violations: list[str] = field(default_factory=list)


def dominates(
    a: ObjectiveVector,
    b: ObjectiveVector,
    directions: dict[str, str],
) -> bool:
    """True if a Pareto-dominates b.

    directions maps objective name -> 'maximize' or 'minimize'.
    a dominates b iff a is at least as good as b on all objectives
    and strictly better on at least one.
    """
    if not a.values or not b.values:
        return False

    at_least_one_better = False
    for key in directions:
        av = a.values.get(key, 0.0)
        bv = b.values.get(key, 0.0)
        if directions[key] == "maximize":
            if av < bv:
                return False
            if av > bv:
                at_least_one_better = True
        else:  # minimize
            if av > bv:
                return False
            if av < bv:
                at_least_one_better = True
    return at_least_one_better


class ParetoArchiveEngine:
    """Manages a Pareto-optimal front with feasibility separation."""

    def __init__(self, directions: dict[str, str]):
        """
        Args:
            directions: Maps objective name -> 'maximize' or 'minimize'.
        """
        self.directions = directions
        self.feasible_front: list[Candidate] = []
        self.infeasible: list[Candidate] = []

    def update(self, candidate: Candidate) -> bool:
        """Add a candidate and recompute the non-dominated set.

        Returns True if the candidate was added to the feasible front.
        """
        if not candidate.is_feasible:
            self.infeasible.append(candidate)
            return False

        # Check if dominated by any existing front member
        if any(
            dominates(c.objectives, candidate.objectives, self.directions)
            for c in self.feasible_front
        ):
            return False

        # Remove members dominated by the new candidate
        self.feasible_front = [
            c
            for c in self.feasible_front
            if not dominates(candidate.objectives, c.objectives, self.directions)
        ]

        self.feasible_front.append(candidate)
        return True

    def crowding_distance(self) -> dict[int, float]:
        """NSGA-II style crowding distance for diversity maintenance.

        Returns a mapping from index in feasible_front to crowding distance.
        """
        n = len(self.feasible_front)
        if n == 0:
            return {}

        distances: dict[int, float] = {i: 0.0 for i in range(n)}

        if n <= 2:
            return {i: float("inf") for i in range(n)}

        for obj_name in self.directions:
            # Sort indices by this objective's value
            sorted_indices = sorted(
                range(n),
                key=lambda i: self.feasible_front[i].objectives.values.get(
                    obj_name, 0.0
                ),
            )

            # Boundary points get infinite distance
            distances[sorted_indices[0]] = float("inf")
            distances[sorted_indices[-1]] = float("inf")

            # Get range for normalization
            obj_min = self.feasible_front[sorted_indices[0]].objectives.values.get(
                obj_name, 0.0
            )
            obj_max = self.feasible_front[sorted_indices[-1]].objectives.values.get(
                obj_name, 0.0
            )
            obj_range = obj_max - obj_min

            if obj_range == 0:
                continue

            # Interior points
            for k in range(1, n - 1):
                prev_val = self.feasible_front[
                    sorted_indices[k - 1]
                ].objectives.values.get(obj_name, 0.0)
                next_val = self.feasible_front[
                    sorted_indices[k + 1]
                ].objectives.values.get(obj_name, 0.0)
                distances[sorted_indices[k]] += (next_val - prev_val) / obj_range

        return distances

    def hypervolume(self, reference_point: dict[str, float]) -> float:
        """Compute the hypervolume indicator of the current front.

        For 2D: uses the sweep-line algorithm.
        For nD: uses inclusion-exclusion (exact, works for small fronts).

        The reference_point should be a dominated point (worst possible values).
        """
        if not self.feasible_front:
            return 0.0

        obj_names = list(self.directions.keys())
        n_obj = len(obj_names)

        if n_obj == 0:
            return 0.0

        # Normalize: flip minimization objectives so everything is "maximize"
        normalized_points: list[list[float]] = []
        ref_normalized: list[float] = []

        for i, name in enumerate(obj_names):
            ref_val = reference_point.get(name, 0.0)
            if self.directions[name] == "minimize":
                ref_normalized.append(-ref_val)
            else:
                ref_normalized.append(ref_val)

        for candidate in self.feasible_front:
            point = []
            for i, name in enumerate(obj_names):
                val = candidate.objectives.values.get(name, 0.0)
                if self.directions[name] == "minimize":
                    point.append(-val)
                else:
                    point.append(val)
            normalized_points.append(point)

        if n_obj == 1:
            return self._hypervolume_1d(normalized_points, ref_normalized)
        elif n_obj == 2:
            return self._hypervolume_2d(normalized_points, ref_normalized)
        else:
            return self._hypervolume_nd(normalized_points, ref_normalized)

    def _hypervolume_1d(
        self, points: list[list[float]], ref: list[float]
    ) -> float:
        """1D hypervolume: max point value minus reference."""
        best = max(p[0] for p in points)
        return max(0.0, best - ref[0])

    def _hypervolume_2d(
        self, points: list[list[float]], ref: list[float]
    ) -> float:
        """2D hypervolume via sweep line.

        All values are in "maximize" space. Reference is the dominated corner.
        """
        # Filter points that actually dominate the reference
        valid = [p for p in points if p[0] > ref[0] and p[1] > ref[1]]
        if not valid:
            return 0.0

        # Sort by first objective descending
        valid.sort(key=lambda p: p[0], reverse=True)

        hv = 0.0
        prev_y = ref[1]

        for p in valid:
            if p[1] > prev_y:
                hv += (p[0] - ref[0]) * (p[1] - prev_y)
                prev_y = p[1]

        return hv

    def _hypervolume_nd(
        self, points: list[list[float]], ref: list[float]
    ) -> float:
        """nD hypervolume via inclusion-exclusion (exact, for small fronts).

        Uses the HSO recursive algorithm.
        """
        # Filter dominated by reference
        n_obj = len(ref)
        valid = [p for p in points if all(p[i] > ref[i] for i in range(n_obj))]
        if not valid:
            return 0.0

        return self._hv_recursive(valid, ref, n_obj)

    def _hv_recursive(
        self,
        points: list[list[float]],
        ref: list[float],
        dim: int,
    ) -> float:
        """Recursive hypervolume computation."""
        if dim == 1:
            return max(p[0] for p in points) - ref[0]

        if len(points) == 1:
            vol = 1.0
            for i in range(dim):
                vol *= points[0][i] - ref[i]
            return vol

        # Inclusion-exclusion on the last dimension
        # Sort by last dimension descending
        sorted_points = sorted(points, key=lambda p: p[dim - 1], reverse=True)

        hv = 0.0
        prev_slice = ref[dim - 1]

        for i, p in enumerate(sorted_points):
            height = p[dim - 1] - prev_slice
            if height <= 0:
                continue

            # Project remaining points into dim-1 space
            # Only include points that extend into the current slice
            projected = [
                q[: dim - 1]
                for q in sorted_points[: i + 1]
                if q[dim - 1] >= p[dim - 1]
            ]

            if projected:
                slice_hv = self._hv_recursive(projected, ref[: dim - 1], dim - 1)
                hv += slice_hv * height

            prev_slice = p[dim - 1]

        return hv

    def get_front_objectives(self) -> list[dict[str, float]]:
        """Return the objective vectors of all front members."""
        return [c.objectives.values.copy() for c in self.feasible_front]
