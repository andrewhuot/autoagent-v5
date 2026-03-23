"""Research Memory Graph v2 - graph-based experiment memory."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple
from enum import Enum
import time
import math


class NodeType(Enum):
    EXPERIMENT = "experiment"
    PATTERN = "pattern"
    ANTI_PATTERN = "anti_pattern"
    ENVIRONMENT = "environment"


class EdgeType(Enum):
    TRANSFERABILITY = "transferability"
    CONTRADICTION = "contradiction"
    DEPENDENCY = "dependency"
    CONFIDENCE_DECAY = "confidence_decay"


@dataclass
class MemoryNode:
    id: str
    node_type: NodeType
    content: Dict
    confidence: float = 1.0
    created_at: float = field(default_factory=time.time)
    access_count: int = 0
    last_accessed: float = field(default_factory=time.time)


@dataclass
class MemoryEdge:
    source_id: str
    target_id: str
    edge_type: EdgeType
    weight: float = 1.0
    created_at: float = field(default_factory=time.time)


class ResearchMemoryGraph:
    """Graph-based research memory with confidence decay and transfer learning."""

    def __init__(self, decay_rate: float = 0.01):
        self.nodes: Dict[str, MemoryNode] = {}
        self.edges: List[MemoryEdge] = []
        self.decay_rate = decay_rate

    def add_node(self, node: MemoryNode) -> None:
        self.nodes[node.id] = node

    def add_edge(self, edge: MemoryEdge) -> None:
        if edge.source_id in self.nodes and edge.target_id in self.nodes:
            self.edges.append(edge)

    def get_node(self, node_id: str) -> Optional[MemoryNode]:
        node = self.nodes.get(node_id)
        if node:
            node.access_count += 1
            node.last_accessed = time.time()
        return node

    def get_neighbors(self, node_id: str, edge_type: Optional[EdgeType] = None) -> List[Tuple[MemoryNode, MemoryEdge]]:
        """Get all neighbors of a node, optionally filtered by edge type."""
        neighbors = []
        for edge in self.edges:
            if edge_type and edge.edge_type != edge_type:
                continue
            if edge.source_id == node_id and edge.target_id in self.nodes:
                neighbors.append((self.nodes[edge.target_id], edge))
            elif edge.target_id == node_id and edge.source_id in self.nodes:
                neighbors.append((self.nodes[edge.source_id], edge))
        return neighbors

    def apply_confidence_decay(self) -> None:
        """Decay confidence of all nodes based on time since last access."""
        now = time.time()
        for node in self.nodes.values():
            age = now - node.last_accessed
            node.confidence *= math.exp(-self.decay_rate * age / 3600)  # decay per hour

    def find_patterns(self, min_confidence: float = 0.5) -> List[MemoryNode]:
        """Find all pattern nodes above confidence threshold."""
        return [n for n in self.nodes.values()
                if n.node_type == NodeType.PATTERN and n.confidence >= min_confidence]

    def find_anti_patterns(self, min_confidence: float = 0.5) -> List[MemoryNode]:
        """Find anti-patterns to avoid."""
        return [n for n in self.nodes.values()
                if n.node_type == NodeType.ANTI_PATTERN and n.confidence >= min_confidence]

    def find_transferable(self, source_env: str, min_weight: float = 0.5) -> List[Tuple[MemoryNode, float]]:
        """Find patterns transferable from a source environment."""
        env_nodes = [n for n in self.nodes.values()
                     if n.node_type == NodeType.ENVIRONMENT and n.content.get("name") == source_env]
        if not env_nodes:
            return []

        transferable = []
        for env_node in env_nodes:
            neighbors = self.get_neighbors(env_node.id, EdgeType.TRANSFERABILITY)
            for node, edge in neighbors:
                if edge.weight >= min_weight and node.node_type == NodeType.PATTERN:
                    transferable.append((node, edge.weight))

        return sorted(transferable, key=lambda x: x[1], reverse=True)

    def find_contradictions(self, node_id: str) -> List[Tuple[MemoryNode, MemoryEdge]]:
        """Find nodes that contradict a given node."""
        return self.get_neighbors(node_id, EdgeType.CONTRADICTION)

    def record_experiment(self, experiment_id: str, config: Dict, result: Dict,
                         pattern_type: NodeType = NodeType.EXPERIMENT) -> MemoryNode:
        """Record an experiment result in the graph."""
        node = MemoryNode(
            id=experiment_id,
            node_type=pattern_type,
            content={"config": config, "result": result},
            confidence=1.0
        )
        self.add_node(node)
        return node

    def link_experiments(self, exp1_id: str, exp2_id: str,
                        relationship: EdgeType, weight: float = 1.0) -> Optional[MemoryEdge]:
        """Link two experiments with a typed relationship."""
        if exp1_id in self.nodes and exp2_id in self.nodes:
            edge = MemoryEdge(
                source_id=exp1_id,
                target_id=exp2_id,
                edge_type=relationship,
                weight=weight
            )
            self.add_edge(edge)
            return edge
        return None

    def get_graph_stats(self) -> Dict:
        """Get summary statistics of the memory graph."""
        type_counts: Dict[str, int] = {}
        for node in self.nodes.values():
            t = node.node_type.value
            type_counts[t] = type_counts.get(t, 0) + 1

        edge_type_counts: Dict[str, int] = {}
        for edge in self.edges:
            t = edge.edge_type.value
            edge_type_counts[t] = edge_type_counts.get(t, 0) + 1

        avg_confidence = sum(n.confidence for n in self.nodes.values()) / len(self.nodes) if self.nodes else 0

        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "node_types": type_counts,
            "edge_types": edge_type_counts,
            "avg_confidence": avg_confidence
        }
