"""Real Monte Carlo Tree Search implementation with UCB1, tree policy, and backpropagation."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Any, Callable, Optional


@dataclass
class MCTSNode:
    """Node in the MCTS search tree."""

    parent: Optional[MCTSNode] = None
    children: list[MCTSNode] = field(default_factory=list)
    visits: int = 0
    value: float = 0.0
    value_sum_sq: float = 0.0  # For variance tracking
    action: Optional[dict[str, Any]] = None
    untried_actions: list[dict[str, Any]] = field(default_factory=list)
    depth: int = 0

    @property
    def value_variance(self) -> float:
        """Compute variance of observed rewards."""
        if self.visits < 2:
            return 0.0
        mean = self.value / self.visits
        return (self.value_sum_sq / self.visits) - (mean * mean)

    @property
    def mean_value(self) -> float:
        if self.visits == 0:
            return 0.0
        return self.value / self.visits

    def is_terminal(self) -> bool:
        return len(self.children) == 0 and len(self.untried_actions) == 0

    def is_fully_expanded(self) -> bool:
        return len(self.untried_actions) == 0


def generate_default_actions(depth: int = 0) -> list[dict[str, Any]]:
    """Generate a set of candidate optimization actions for a node."""
    actions = [
        {"type": "modify_prompt", "variant": "concise", "depth": depth},
        {"type": "modify_prompt", "variant": "detailed", "depth": depth},
        {"type": "swap_model", "model": "gpt-4", "depth": depth},
        {"type": "swap_model", "model": "claude-3", "depth": depth},
        {"type": "adjust_temperature", "value": 0.3, "depth": depth},
        {"type": "adjust_temperature", "value": 0.7, "depth": depth},
        {"type": "add_tool", "tool": "retrieval", "depth": depth},
        {"type": "add_tool", "tool": "code_exec", "depth": depth},
    ]
    return actions


class MCTSOperator:
    """Full MCTS implementation with UCB1 selection."""

    def __init__(
        self,
        exploration_constant: float = 1.414,
        max_depth: int = 10,
        action_generator: Optional[Callable[[int], list[dict[str, Any]]]] = None,
    ):
        self.exploration_constant = exploration_constant
        self.max_depth = max_depth
        self.action_generator = action_generator or generate_default_actions

    def ucb1_score(self, node: MCTSNode, parent_visits: int) -> float:
        """UCB1 = value/visits + C * sqrt(ln(parent_visits) / visits)"""
        if node.visits == 0:
            return float("inf")
        exploitation = node.value / node.visits
        exploration = self.exploration_constant * math.sqrt(
            math.log(parent_visits) / node.visits
        )
        return exploitation + exploration

    def select(self, node: MCTSNode) -> MCTSNode:
        """Tree policy: walk down selecting best UCB1 child until a leaf or expandable node."""
        while node.children and node.is_fully_expanded():
            node = max(
                node.children,
                key=lambda c: self.ucb1_score(c, node.visits),
            )
        return node

    def expand(self, node: MCTSNode) -> MCTSNode:
        """Add a child for an untried action."""
        if not node.untried_actions:
            raise ValueError("Cannot expand a fully expanded node")
        action = node.untried_actions.pop()
        child = MCTSNode(
            parent=node,
            action=action,
            untried_actions=(
                self.action_generator(node.depth + 1)
                if node.depth + 1 < self.max_depth
                else []
            ),
            depth=node.depth + 1,
        )
        node.children.append(child)
        return child

    def simulate(
        self,
        node: MCTSNode,
        evaluator: Any,
    ) -> float:
        """Run evaluation to get reward signal."""
        return evaluator.evaluate_action(node.action)

    def backpropagate(self, node: MCTSNode, reward: float) -> None:
        """Walk up the tree updating value, visit counts, and variance tracking."""
        current: Optional[MCTSNode] = node
        while current is not None:
            current.visits += 1
            current.value += reward
            current.value_sum_sq += reward * reward
            current = current.parent

    def best_child(self, node: MCTSNode) -> Optional[MCTSNode]:
        """Return the child with highest mean value (exploitation only)."""
        if not node.children:
            return None
        return max(node.children, key=lambda c: c.mean_value)

    def most_visited_child(self, node: MCTSNode) -> Optional[MCTSNode]:
        """Return the most-visited child (more robust than best_child)."""
        if not node.children:
            return None
        return max(node.children, key=lambda c: c.visits)

    def search(
        self,
        root: MCTSNode,
        budget: int,
        evaluator: Any,
    ) -> Optional[MCTSNode]:
        """Main MCTS loop: select, expand, simulate, backpropagate for `budget` iterations."""
        for _ in range(budget):
            # Selection
            leaf = self.select(root)

            # Expansion
            if leaf.untried_actions:
                leaf = self.expand(leaf)

            # Simulation
            reward = self.simulate(leaf, evaluator)

            # Backpropagation
            self.backpropagate(leaf, reward)

        return self.most_visited_child(root)

    def create_root(self) -> MCTSNode:
        """Create a root node with default actions."""
        return MCTSNode(
            untried_actions=self.action_generator(0),
            depth=0,
        )

    def get_tree_stats(self, root: MCTSNode) -> dict[str, Any]:
        """Gather stats about the search tree."""
        total_nodes = 0
        max_depth_seen = 0
        total_visits = 0

        stack = [root]
        while stack:
            node = stack.pop()
            total_nodes += 1
            total_visits += node.visits
            if node.depth > max_depth_seen:
                max_depth_seen = node.depth
            stack.extend(node.children)

        return {
            "total_nodes": total_nodes,
            "max_depth": max_depth_seen,
            "root_visits": root.visits,
            "total_visits_in_tree": total_visits,
            "num_root_children": len(root.children),
        }
