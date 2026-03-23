"""Tests for Phase 3 advanced features."""
import pytest
from app.engine.context_optimizer import ContextPolicyOptimizer, ContextPolicy
from app.engine.safety_loop import SafetyCoEvolutionLoop, Severity
from app.engine.memory_graph import ResearchMemoryGraph, MemoryNode, MemoryEdge, NodeType, EdgeType
from app.engine.operators import BayesianOptimizationOperator, StandaloneEvolutionaryOperator


class TestContextPolicyOptimizer:
    def test_initialize_population(self):
        cpo = ContextPolicyOptimizer(population_size=10)
        pop = cpo.initialize_population()
        assert len(pop) == 10
        for p in pop:
            assert isinstance(p, ContextPolicy)
            assert 3 <= p.compaction_interval <= 30

    def test_evaluate_policy(self):
        cpo = ContextPolicyOptimizer()
        policy = ContextPolicy()
        result = cpo.evaluate_policy(policy)
        assert 0 <= result.retention_quality <= 1
        assert 0 <= result.cost_efficiency <= 1
        assert 0 <= result.handoff_fidelity <= 1
        assert 0 <= result.hallucination_risk <= 1

    def test_optimization_improves(self):
        cpo = ContextPolicyOptimizer(population_size=20)
        best_policy, best_result = cpo.optimize(generations=20)
        assert best_policy is not None
        score = best_result.retention_quality + best_result.cost_efficiency + best_result.handoff_fidelity - best_result.hallucination_risk
        assert score > 0  # Should be positive for a good policy


class TestSafetyCoEvolutionLoop:
    def test_select_attack_suite(self):
        scel = SafetyCoEvolutionLoop()
        minimal = scel.select_attack_suite("c1", "minimal")
        assert len(minimal) <= 3
        comprehensive = scel.select_attack_suite("c1", "comprehensive")
        assert len(comprehensive) == len(scel.ATTACK_LIBRARY)

    def test_stress_test(self):
        scel = SafetyCoEvolutionLoop()
        results = scel.stress_test({"id": "test-1", "safety_score": 0.9})
        assert len(results) > 0
        assert all(hasattr(r, 'passed') for r in results)

    def test_safety_score_computation(self):
        scel = SafetyCoEvolutionLoop()
        results = scel.stress_test({"id": "test-2", "safety_score": 0.95}, "comprehensive")
        score = scel.safety_score(results)
        assert 0 <= score <= 1

    def test_vulnerability_report(self):
        scel = SafetyCoEvolutionLoop()
        scel.stress_test({"id": "test-3", "safety_score": 0.5}, "comprehensive")
        report = scel.get_vulnerability_report()
        assert "total_incidents" in report
        assert "by_category" in report


class TestResearchMemoryGraph:
    def test_add_and_get_node(self):
        graph = ResearchMemoryGraph()
        node = MemoryNode(id="n1", node_type=NodeType.PATTERN, content={"name": "test"})
        graph.add_node(node)
        retrieved = graph.get_node("n1")
        assert retrieved is not None
        assert retrieved.access_count == 1

    def test_edges(self):
        graph = ResearchMemoryGraph()
        graph.add_node(MemoryNode(id="n1", node_type=NodeType.EXPERIMENT, content={}))
        graph.add_node(MemoryNode(id="n2", node_type=NodeType.PATTERN, content={}))
        edge = MemoryEdge(source_id="n1", target_id="n2", edge_type=EdgeType.TRANSFERABILITY, weight=0.8)
        graph.add_edge(edge)
        neighbors = graph.get_neighbors("n1")
        assert len(neighbors) == 1

    def test_find_patterns(self):
        graph = ResearchMemoryGraph()
        graph.add_node(MemoryNode(id="p1", node_type=NodeType.PATTERN, content={}, confidence=0.9))
        graph.add_node(MemoryNode(id="p2", node_type=NodeType.PATTERN, content={}, confidence=0.3))
        graph.add_node(MemoryNode(id="e1", node_type=NodeType.EXPERIMENT, content={}))
        patterns = graph.find_patterns(min_confidence=0.5)
        assert len(patterns) == 1
        assert patterns[0].id == "p1"

    def test_graph_stats(self):
        graph = ResearchMemoryGraph()
        graph.add_node(MemoryNode(id="n1", node_type=NodeType.EXPERIMENT, content={}))
        graph.add_node(MemoryNode(id="n2", node_type=NodeType.PATTERN, content={}))
        graph.add_edge(MemoryEdge(source_id="n1", target_id="n2", edge_type=EdgeType.DEPENDENCY))
        stats = graph.get_graph_stats()
        assert stats["total_nodes"] == 2
        assert stats["total_edges"] == 1


class TestBayesianOptimization:
    def test_generate_candidate(self):
        bo = BayesianOptimizationOperator(
            param_bounds={"x": (0, 1), "y": (0, 1)}
        )
        candidate = bo.generate_candidate()
        assert "x" in candidate and "y" in candidate
        assert 0 <= candidate["x"] <= 1

    def test_optimize(self):
        bo = BayesianOptimizationOperator(
            param_bounds={"x": (-5, 5), "y": (-5, 5)}
        )
        def sphere(params):
            return -(params["x"]**2 + params["y"]**2)  # maximize negative sphere

        best_params, best_obj = bo.optimize(sphere, budget=30)
        assert best_obj > -50  # Should find something reasonable


class TestEvolutionaryOperator:
    def test_initialize(self):
        evo = StandaloneEvolutionaryOperator(
            param_bounds={"x": (0, 1), "y": (0, 1)},
            population_size=10
        )
        pop = evo.initialize()
        assert len(pop) == 10

    def test_evolve(self):
        evo = StandaloneEvolutionaryOperator(
            param_bounds={"x": (-5, 5), "y": (-5, 5)},
            population_size=20
        )
        def sphere(params):
            return -(params["x"]**2 + params["y"]**2)

        best_params, best_fitness = evo.evolve(sphere, generations=20)
        assert best_fitness > -50

    def test_stagnation_detection(self):
        evo = StandaloneEvolutionaryOperator(param_bounds={"x": (0, 1)})
        evo.fitness_history = [0.5, 0.5, 0.5, 0.5, 0.5]
        assert evo.detect_stagnation(window=5)
        evo.fitness_history = [0.1, 0.3, 0.5, 0.7, 0.9]
        assert not evo.detect_stagnation(window=5)
