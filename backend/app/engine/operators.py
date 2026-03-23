"""Bayesian Optimization and Evolutionary operator implementations.

Includes both standalone optimization operators (BayesianOptimizationOperator,
EvolutionaryOperator) and Pareto-integrated search operators (BayesianOptOperator,
EvolutionaryOperator as BaseOperator subclass).
"""

from __future__ import annotations

import copy
import math
import random
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

from app.engine.pareto import Candidate, ObjectiveVector, ParetoArchiveEngine


# ==========================================================================
# Standalone Optimization Operators (Phase 3)
# ==========================================================================

@dataclass
class BOObservation:
    params: Dict[str, float]
    objective: float


class GaussianProcessSurrogate:
    """Simple GP surrogate using RBF kernel for BO."""

    def __init__(self, length_scale: float = 1.0, noise: float = 0.1):
        self.length_scale = length_scale
        self.noise = noise
        self.observations: List[BOObservation] = []

    def rbf_kernel(self, x1: Dict[str, float], x2: Dict[str, float]) -> float:
        """Radial basis function kernel."""
        keys = sorted(set(x1.keys()) & set(x2.keys()))
        sq_dist = sum((x1[k] - x2[k]) ** 2 for k in keys)
        return math.exp(-sq_dist / (2 * self.length_scale ** 2))

    def fit(self, observations: List[BOObservation]) -> None:
        self.observations = list(observations)

    def predict(self, params: Dict[str, float]) -> Tuple[float, float]:
        """Predict mean and variance at a point."""
        if not self.observations:
            return 0.0, 1.0

        # Kernel values between query and observations
        k_star = [self.rbf_kernel(params, obs.params) for obs in self.observations]

        # Simple prediction: weighted average by kernel similarity
        total_k = sum(k_star) + 1e-8
        mean = sum(k * obs.objective for k, obs in zip(k_star, self.observations)) / total_k

        # Variance: decreases near observed points
        max_k = max(k_star) if k_star else 0
        variance = max(0.01, 1.0 - max_k)

        return mean, variance


class BayesianOptimizationOperator:
    """Bayesian optimization for continuous parameter tuning."""

    def __init__(self, param_bounds: Dict[str, Tuple[float, float]],
                 exploration_weight: float = 2.0):
        self.param_bounds = param_bounds
        self.exploration_weight = exploration_weight
        self.surrogate = GaussianProcessSurrogate()
        self.observations: List[BOObservation] = []
        self.best_params: Optional[Dict[str, float]] = None
        self.best_objective: float = -float('inf')

    def expected_improvement(self, params: Dict[str, float]) -> float:
        """Compute expected improvement acquisition function."""
        mean, var = self.surrogate.predict(params)
        std = math.sqrt(var)
        if std < 1e-8:
            return 0.0

        z = (mean - self.best_objective) / std
        # Approximate EI using z-score
        ei = std * (z * self._norm_cdf(z) + self._norm_pdf(z))
        return ei

    def _norm_pdf(self, x: float) -> float:
        return math.exp(-x**2 / 2) / math.sqrt(2 * math.pi)

    def _norm_cdf(self, x: float) -> float:
        return 0.5 * (1 + math.erf(x / math.sqrt(2)))

    def generate_candidate(self, n_random: int = 100) -> Dict[str, float]:
        """Generate next candidate using acquisition function."""
        if len(self.observations) < 3:
            # Random exploration for initial points
            return {k: random.uniform(lo, hi) for k, (lo, hi) in self.param_bounds.items()}

        self.surrogate.fit(self.observations)

        # Random search over acquisition function
        best_ei = -float('inf')
        best_params = None

        for _ in range(n_random):
            params = {k: random.uniform(lo, hi) for k, (lo, hi) in self.param_bounds.items()}
            ei = self.expected_improvement(params)
            if ei > best_ei:
                best_ei = ei
                best_params = params

        return best_params

    def observe(self, params: Dict[str, float], objective: float) -> None:
        """Record an observation."""
        obs = BOObservation(params=params, objective=objective)
        self.observations.append(obs)
        if objective > self.best_objective:
            self.best_objective = objective
            self.best_params = dict(params)

    def optimize(self, eval_fn: Callable[[Dict[str, float]], float],
                 budget: int = 50) -> Tuple[Dict[str, float], float]:
        """Run full BO loop."""
        for _ in range(budget):
            params = self.generate_candidate()
            objective = eval_fn(params)
            self.observe(params, objective)

        return self.best_params, self.best_objective


# ---------- Standalone Evolutionary Operator ----------

@dataclass
class Individual:
    genome: Dict[str, float]
    fitness: float = 0.0
    age: int = 0


class StandaloneEvolutionaryOperator:
    """Evolutionary search for diversity injection and stagnation escape."""

    def __init__(self, param_bounds: Dict[str, Tuple[float, float]],
                 population_size: int = 30,
                 mutation_rate: float = 0.3,
                 crossover_rate: float = 0.7,
                 tournament_size: int = 3):
        self.param_bounds = param_bounds
        self.population_size = population_size
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.tournament_size = tournament_size
        self.population: List[Individual] = []
        self.generation: int = 0
        self.best_individual: Optional[Individual] = None
        self.stagnation_counter: int = 0
        self.fitness_history: List[float] = []

    def initialize(self) -> List[Individual]:
        """Create random initial population."""
        self.population = []
        for _ in range(self.population_size):
            genome = {k: random.uniform(lo, hi) for k, (lo, hi) in self.param_bounds.items()}
            self.population.append(Individual(genome=genome))
        return self.population

    def tournament_select(self) -> Individual:
        """Tournament selection."""
        contestants = random.sample(self.population, min(self.tournament_size, len(self.population)))
        return max(contestants, key=lambda x: x.fitness)

    def mutate(self, individual: Individual) -> Individual:
        """Gaussian mutation."""
        new = copy.deepcopy(individual)
        for key in new.genome:
            if random.random() < self.mutation_rate:
                lo, hi = self.param_bounds[key]
                sigma = (hi - lo) * 0.1  # 10% of range
                new.genome[key] = max(lo, min(hi, new.genome[key] + random.gauss(0, sigma)))
        new.age = 0
        return new

    def crossover(self, parent1: Individual, parent2: Individual) -> Individual:
        """Uniform crossover."""
        genome = {}
        for key in parent1.genome:
            if random.random() < 0.5:
                genome[key] = parent1.genome[key]
            else:
                genome[key] = parent2.genome[key]
        return Individual(genome=genome)

    def detect_stagnation(self, window: int = 5) -> bool:
        """Detect if optimization has stagnated."""
        if len(self.fitness_history) < window:
            return False
        recent = self.fitness_history[-window:]
        improvement = max(recent) - min(recent)
        return improvement < 0.001

    def diversity_injection(self, n_random: int = 5) -> None:
        """Inject random individuals to escape stagnation."""
        self.population.sort(key=lambda x: x.fitness)
        for i in range(min(n_random, len(self.population))):
            genome = {k: random.uniform(lo, hi) for k, (lo, hi) in self.param_bounds.items()}
            self.population[i] = Individual(genome=genome)
        self.stagnation_counter = 0

    def evolve(self, eval_fn: Callable[[Dict[str, float]], float],
               generations: int = 50) -> Tuple[Dict[str, float], float]:
        """Run evolutionary optimization."""
        if not self.population:
            self.initialize()

        for gen in range(generations):
            # Evaluate
            for ind in self.population:
                if ind.fitness == 0.0:
                    ind.fitness = eval_fn(ind.genome)

            # Track best
            gen_best = max(self.population, key=lambda x: x.fitness)
            self.fitness_history.append(gen_best.fitness)

            if self.best_individual is None or gen_best.fitness > self.best_individual.fitness:
                self.best_individual = gen_best
                self.stagnation_counter = 0
            else:
                self.stagnation_counter += 1

            # Check stagnation
            if self.detect_stagnation():
                self.diversity_injection()

            # Create next generation
            new_pop = [self.best_individual]  # Elitism

            while len(new_pop) < self.population_size:
                if random.random() < self.crossover_rate:
                    p1 = self.tournament_select()
                    p2 = self.tournament_select()
                    child = self.crossover(p1, p2)
                else:
                    child = self.tournament_select()

                child = self.mutate(child)
                new_pop.append(child)

            self.population = new_pop
            self.generation += 1

            # Age population
            for ind in self.population:
                ind.age += 1

        return self.best_individual.genome, self.best_individual.fitness


# ==========================================================================
# Pareto-Integrated Search Operators (Phase 1/2 - preserved)
# ==========================================================================


class BaseOperator:
    """Base class for search operators."""

    name: str = "base"

    def generate_candidate(
        self,
        tree_id: int,
        archive: Optional[ParetoArchiveEngine] = None,
    ) -> Candidate:
        raise NotImplementedError


class MCTSSearchOperator(BaseOperator):
    """Operator that uses MCTS to generate candidates."""

    name: str = "mcts"

    def __init__(self, seed: Optional[int] = None):
        self.rng = random.Random(seed)

    def generate_candidate(
        self,
        tree_id: int,
        archive: Optional[ParetoArchiveEngine] = None,
    ) -> Candidate:
        """Generate a candidate using MCTS-like exploration."""
        config_patch = {
            "type": "mcts_generated",
            "temperature": round(self.rng.uniform(0.1, 1.0), 2),
            "model_variant": self.rng.choice(["base", "tuned", "distilled"]),
            "tree_id": tree_id,
        }
        return Candidate(config_patch=config_patch)


class BayesianOptOperator(BaseOperator):
    """Placeholder: Bayesian Optimization operator.

    In production, this would use a Gaussian Process surrogate model
    to propose candidates that maximize expected improvement.
    """

    name: str = "bayesian_opt"

    def __init__(self, seed: Optional[int] = None):
        self.rng = random.Random(seed)

    def generate_candidate(
        self,
        tree_id: int,
        archive: Optional[ParetoArchiveEngine] = None,
    ) -> Candidate:
        """Placeholder: generates random candidates.

        In production, would fit a GP to archive data and use
        expected improvement acquisition function.
        """
        config_patch = {
            "type": "bayesian_opt_generated",
            "temperature": round(self.rng.uniform(0.2, 0.8), 2),
            "top_p": round(self.rng.uniform(0.8, 1.0), 2),
            "tree_id": tree_id,
        }
        return Candidate(config_patch=config_patch)


class EvolutionaryOperator(BaseOperator):
    """Placeholder: Evolutionary strategy operator.

    In production, this would use crossover and mutation on
    Pareto front members to generate new candidates.
    """

    name: str = "evolutionary"

    def __init__(self, seed: Optional[int] = None):
        self.rng = random.Random(seed)

    def generate_candidate(
        self,
        tree_id: int,
        archive: Optional[ParetoArchiveEngine] = None,
    ) -> Candidate:
        """Placeholder: generates random candidates.

        In production, would select parents from archive front,
        apply crossover + mutation.
        """
        # If archive has members, "mutate" from a random front member
        base_config: dict[str, Any] = {}
        if archive and archive.feasible_front:
            parent = self.rng.choice(archive.feasible_front)
            base_config = parent.config_patch.copy()

        base_config.update(
            {
                "type": "evolutionary_generated",
                "mutation_rate": round(self.rng.uniform(0.01, 0.3), 3),
                "tree_id": tree_id,
            }
        )
        return Candidate(config_patch=base_config)


# Registry of available operators
OPERATOR_REGISTRY: dict[str, type[BaseOperator]] = {
    "mcts": MCTSSearchOperator,
    "bayesian_opt": BayesianOptOperator,
    "evolutionary": EvolutionaryOperator,
}
