"""Tests for UCB Bandit."""

from __future__ import annotations

import pytest

from app.engine.bandit import UCBBandit


class TestUCBBandit:
    def test_initialization(self):
        bandit = UCBBandit(arms=["a", "b", "c"])
        assert len(bandit.arms) == 3
        assert all(bandit.counts[a] == 0 for a in bandit.arms)
        assert all(bandit.values[a] == 0.0 for a in bandit.arms)

    def test_empty_arms_raises(self):
        with pytest.raises(ValueError):
            UCBBandit(arms=[])

    def test_explores_untried_first(self):
        bandit = UCBBandit(arms=["a", "b", "c"])

        # First three selections should be each arm once (untried)
        selected = set()
        for _ in range(3):
            arm = bandit.select()
            selected.add(arm)
            bandit.update(arm, 0.5)

        assert selected == {"a", "b", "c"}

    def test_update(self):
        bandit = UCBBandit(arms=["a", "b"])
        bandit.update("a", 0.8)
        assert bandit.counts["a"] == 1
        assert bandit.values["a"] == 0.8

    def test_update_unknown_arm_raises(self):
        bandit = UCBBandit(arms=["a"])
        with pytest.raises(ValueError):
            bandit.update("unknown", 0.5)

    def test_convergence_to_best_arm(self):
        """After many rounds, UCB should pull the best arm most often."""
        bandit = UCBBandit(arms=["good", "medium", "bad"], c=1.414)

        rewards = {"good": 0.9, "medium": 0.5, "bad": 0.1}

        for _ in range(200):
            arm = bandit.select()
            bandit.update(arm, rewards[arm])

        # Good arm should be pulled the most
        assert bandit.counts["good"] > bandit.counts["bad"]
        assert bandit.best_arm() == "good"

    def test_get_stats(self):
        bandit = UCBBandit(arms=["a", "b"])
        bandit.update("a", 0.8)
        bandit.update("a", 0.6)
        bandit.update("b", 0.3)

        stats = bandit.get_stats()
        assert stats["a"]["count"] == 2
        assert abs(stats["a"]["avg_reward"] - 0.7) < 1e-6
        assert stats["b"]["count"] == 1

    def test_reset(self):
        bandit = UCBBandit(arms=["a", "b"])
        bandit.update("a", 0.8)
        bandit.reset()

        assert all(bandit.counts[a] == 0 for a in bandit.arms)
        assert all(bandit.values[a] == 0.0 for a in bandit.arms)

    def test_ucb_prefers_uncertain_arms(self):
        """With equal average reward, UCB should prefer less-explored arm."""
        bandit = UCBBandit(arms=["explored", "uncertain"], c=2.0)

        # Give both the same avg reward but different visit counts
        for _ in range(50):
            bandit.update("explored", 0.5)
        bandit.update("uncertain", 0.5)

        # Next selection should prefer uncertain due to exploration bonus
        next_arm = bandit.select()
        assert next_arm == "uncertain"
