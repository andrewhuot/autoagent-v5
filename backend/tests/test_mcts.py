"""Tests for MCTS implementation."""

from __future__ import annotations

import math

import pytest

from app.engine.evaluator import ScopedEvaluator
from app.engine.mcts import MCTSNode, MCTSOperator, generate_default_actions


class TestMCTSNode:
    def test_initial_state(self):
        node = MCTSNode()
        assert node.visits == 0
        assert node.value == 0.0
        assert node.parent is None
        assert node.children == []
        assert node.mean_value == 0.0
        assert node.value_variance == 0.0

    def test_is_terminal(self):
        node = MCTSNode()
        assert node.is_terminal()

        node_with_actions = MCTSNode(untried_actions=[{"type": "test"}])
        assert not node_with_actions.is_terminal()

    def test_is_fully_expanded(self):
        node = MCTSNode(untried_actions=[{"type": "a"}, {"type": "b"}])
        assert not node.is_fully_expanded()

        node.untried_actions.clear()
        assert node.is_fully_expanded()

    def test_mean_value(self):
        node = MCTSNode(visits=4, value=2.0)
        assert node.mean_value == 0.5

    def test_variance_tracking(self):
        node = MCTSNode()
        # Simulate some backpropagations
        rewards = [0.5, 0.7, 0.3, 0.9]
        for r in rewards:
            node.visits += 1
            node.value += r
            node.value_sum_sq += r * r

        assert node.visits == 4
        assert node.value_variance > 0


class TestUCB1:
    def test_ucb1_unexplored_node(self):
        mcts = MCTSOperator()
        node = MCTSNode(visits=0)
        score = mcts.ucb1_score(node, parent_visits=10)
        assert score == float("inf")

    def test_ucb1_score_calculation(self):
        mcts = MCTSOperator(exploration_constant=1.414)
        node = MCTSNode(visits=10, value=7.0)
        parent_visits = 100

        expected_exploitation = 7.0 / 10  # 0.7
        expected_exploration = 1.414 * math.sqrt(math.log(100) / 10)
        expected = expected_exploitation + expected_exploration

        score = mcts.ucb1_score(node, parent_visits)
        assert abs(score - expected) < 1e-6

    def test_ucb1_balances_exploration_exploitation(self):
        mcts = MCTSOperator()

        # High-value, well-visited node
        exploited = MCTSNode(visits=50, value=40.0)

        # Low-visits node (should have high exploration bonus)
        unexplored = MCTSNode(visits=2, value=1.5)

        score_exploited = mcts.ucb1_score(exploited, parent_visits=100)
        score_unexplored = mcts.ucb1_score(unexplored, parent_visits=100)

        # With few visits, exploration bonus should make unexplored competitive
        assert score_unexplored > score_exploited * 0.5  # At least reasonably close


class TestMCTSSelect:
    def test_select_returns_expandable_node(self):
        mcts = MCTSOperator()
        root = MCTSNode(
            visits=10,
            untried_actions=[{"type": "test"}],
        )
        selected = mcts.select(root)
        assert selected is root

    def test_select_walks_to_leaf(self):
        mcts = MCTSOperator()

        root = MCTSNode(visits=20, value=10.0)
        child1 = MCTSNode(parent=root, visits=10, value=8.0)
        child2 = MCTSNode(parent=root, visits=10, value=5.0)
        root.children = [child1, child2]

        # child1 has higher value, so select should choose it
        selected = mcts.select(root)
        assert selected is child1


class TestMCTSExpand:
    def test_expand_creates_child(self):
        mcts = MCTSOperator(max_depth=5)
        root = MCTSNode(
            untried_actions=[{"type": "a"}, {"type": "b"}],
            depth=0,
        )
        initial_actions = len(root.untried_actions)

        child = mcts.expand(root)

        assert child.parent is root
        assert child in root.children
        assert len(root.untried_actions) == initial_actions - 1
        assert child.depth == 1
        assert child.action is not None

    def test_expand_raises_on_fully_expanded(self):
        mcts = MCTSOperator()
        node = MCTSNode(untried_actions=[])
        with pytest.raises(ValueError):
            mcts.expand(node)


class TestMCTSBackpropagate:
    def test_backpropagate_updates_path(self):
        mcts = MCTSOperator()

        root = MCTSNode()
        child = MCTSNode(parent=root)
        grandchild = MCTSNode(parent=child)

        mcts.backpropagate(grandchild, 0.8)

        assert grandchild.visits == 1
        assert grandchild.value == 0.8
        assert child.visits == 1
        assert child.value == 0.8
        assert root.visits == 1
        assert root.value == 0.8

    def test_backpropagate_accumulates(self):
        mcts = MCTSOperator()
        root = MCTSNode()
        child = MCTSNode(parent=root)

        mcts.backpropagate(child, 0.5)
        mcts.backpropagate(child, 0.9)

        assert child.visits == 2
        assert abs(child.value - 1.4) < 1e-6
        assert root.visits == 2
        assert abs(root.value - 1.4) < 1e-6


class TestMCTSSearch:
    def test_full_search_loop(self):
        mcts = MCTSOperator(exploration_constant=1.414, max_depth=3)
        evaluator = ScopedEvaluator(seed=42, noise_scale=0.01)

        root = mcts.create_root()
        result = mcts.search(root, budget=50, evaluator=evaluator)

        assert result is not None
        assert root.visits == 50
        assert len(root.children) > 0

    def test_search_convergence(self):
        """With enough budget, MCTS should have a clear best child."""
        mcts = MCTSOperator(max_depth=2)
        evaluator = ScopedEvaluator(seed=42, noise_scale=0.01)

        root = mcts.create_root()
        mcts.search(root, budget=200, evaluator=evaluator)

        best = mcts.most_visited_child(root)
        assert best is not None
        assert best.visits > root.visits / len(root.children)

    def test_tree_stats(self):
        mcts = MCTSOperator(max_depth=3)
        evaluator = ScopedEvaluator(seed=42)

        root = mcts.create_root()
        mcts.search(root, budget=30, evaluator=evaluator)

        stats = mcts.get_tree_stats(root)
        assert stats["total_nodes"] > 1
        assert stats["root_visits"] == 30
        assert stats["num_root_children"] > 0

    def test_best_child_vs_most_visited(self):
        mcts = MCTSOperator(max_depth=2)
        evaluator = ScopedEvaluator(seed=42)

        root = mcts.create_root()
        mcts.search(root, budget=100, evaluator=evaluator)

        best_value = mcts.best_child(root)
        most_visited = mcts.most_visited_child(root)

        assert best_value is not None
        assert most_visited is not None
