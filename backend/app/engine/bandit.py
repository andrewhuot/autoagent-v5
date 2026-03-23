"""UCB bandit for operator selection."""

from __future__ import annotations

import math
from typing import Optional


class UCBBandit:
    """Upper Confidence Bound bandit for selecting search operators."""

    def __init__(self, arms: list[str], c: float = 1.414):
        if not arms:
            raise ValueError("Must provide at least one arm")
        self.arms = list(arms)
        self.counts: dict[str, int] = {a: 0 for a in arms}
        self.values: dict[str, float] = {a: 0.0 for a in arms}
        self.c = c

    def select(self) -> str:
        """Select an arm using UCB1.

        Untried arms are selected first (infinite UCB score).
        """
        # First, try any arm that hasn't been pulled yet
        for arm in self.arms:
            if self.counts[arm] == 0:
                return arm

        total = sum(self.counts.values())
        return max(
            self.arms,
            key=lambda a: (
                self.values[a] / self.counts[a]
                + self.c * math.sqrt(math.log(total) / self.counts[a])
            ),
        )

    def update(self, arm: str, reward: float) -> None:
        """Update an arm with an observed reward."""
        if arm not in self.counts:
            raise ValueError(f"Unknown arm: {arm}")
        self.counts[arm] += 1
        self.values[arm] += reward

    def get_stats(self) -> dict[str, dict[str, float]]:
        """Get stats for all arms."""
        stats = {}
        for arm in self.arms:
            count = self.counts[arm]
            stats[arm] = {
                "count": count,
                "total_reward": self.values[arm],
                "avg_reward": self.values[arm] / count if count > 0 else 0.0,
            }
        return stats

    def best_arm(self) -> str:
        """Return the arm with the highest average reward."""
        return max(
            self.arms,
            key=lambda a: (
                self.values[a] / self.counts[a] if self.counts[a] > 0 else 0.0
            ),
        )

    def reset(self) -> None:
        """Reset all counts and values."""
        self.counts = {a: 0 for a in self.arms}
        self.values = {a: 0.0 for a in self.arms}
