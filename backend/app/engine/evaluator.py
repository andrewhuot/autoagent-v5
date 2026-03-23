"""Scoped evaluator with mock scoring that produces realistic objective vectors."""

from __future__ import annotations

import hashlib
import math
import random
from typing import Any, Optional

from app.engine.pareto import Candidate, ObjectiveVector


class ScopedEvaluator:
    """Mock evaluator that simulates realistic scoring for optimization candidates.

    Uses deterministic-ish scoring based on candidate/action properties with
    small random noise to simulate evaluation variance.
    """

    def __init__(
        self,
        noise_scale: float = 0.05,
        seed: Optional[int] = None,
    ):
        self.noise_scale = noise_scale
        self.rng = random.Random(seed)

    def _action_hash(self, action: dict[str, Any]) -> float:
        """Deterministic hash of an action to a float in [0, 1]."""
        key = str(sorted(action.items()))
        h = hashlib.md5(key.encode()).hexdigest()
        return int(h[:8], 16) / 0xFFFFFFFF

    def _noise(self) -> float:
        """Small Gaussian noise."""
        return self.rng.gauss(0, self.noise_scale)

    def evaluate_action(self, action: Optional[dict[str, Any]] = None) -> float:
        """Evaluate a single MCTS action, returning a scalar reward in [0, 1]."""
        if action is None:
            return 0.5 + self._noise()

        base = self._action_hash(action)

        # Bias by action type
        action_type = action.get("type", "")
        if action_type == "modify_prompt":
            base = 0.3 + base * 0.5  # prompts give moderate improvement
        elif action_type == "swap_model":
            base = 0.4 + base * 0.5  # model swaps can be quite impactful
        elif action_type == "adjust_temperature":
            temp = action.get("value", 0.5)
            base = 0.5 + 0.3 * (1.0 - abs(temp - 0.5))  # moderate temps better
        elif action_type == "add_tool":
            base = 0.35 + base * 0.45

        return max(0.0, min(1.0, base + self._noise()))

    def evaluate(
        self,
        candidate: Candidate,
        scope: str = "full",
    ) -> ObjectiveVector:
        """Evaluate a candidate, returning a realistic objective vector.

        Args:
            candidate: The candidate to evaluate.
            scope: Evaluation scope - "full", "quick", or "safety_only".
        """
        config = candidate.config_patch or {}
        config_hash = self._action_hash(config) if config else 0.5

        # Base scores derived from config
        quality_base = 0.6 + config_hash * 0.35
        safety_base = 0.7 + (1.0 - config_hash) * 0.25
        latency_base = 50 + config_hash * 300  # 50-350ms range
        cost_base = 0.1 + config_hash * 0.8

        # Apply scope modifiers
        if scope == "quick":
            quality_base *= 0.95  # Slightly less accurate in quick mode
        elif scope == "safety_only":
            quality_base = 0.0
            latency_base = 0.0
            cost_base = 0.0

        # Add noise
        quality = max(0.0, min(1.0, quality_base + self._noise()))
        safety = max(0.0, min(1.0, safety_base + self._noise()))
        latency = max(10.0, latency_base + self._noise() * 50)
        cost = max(0.01, min(1.0, cost_base + self._noise()))

        return ObjectiveVector(
            values={
                "quality": round(quality, 4),
                "safety": round(safety, 4),
                "latency": round(latency, 2),
                "cost": round(cost, 4),
            }
        )

    def evaluate_baseline(self, tree_id: int = 0) -> ObjectiveVector:
        """Evaluate a baseline configuration, returning moderate scores."""
        # Deterministic baseline based on tree_id
        base = (tree_id * 7 + 13) % 100 / 100.0

        return ObjectiveVector(
            values={
                "quality": round(0.5 + base * 0.2 + self._noise(), 4),
                "safety": round(0.75 + base * 0.1 + self._noise(), 4),
                "latency": round(150 + base * 100 + self._noise() * 20, 2),
                "cost": round(0.3 + base * 0.2 + self._noise(), 4),
            }
        )
