"""Context Policy Optimizer - optimizes context engineering policies."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import random

@dataclass
class ContextPolicy:
    """Defines how context is assembled and managed."""
    compaction_interval: int = 10  # messages before compaction
    overlap_window: int = 2       # messages kept across compaction
    retrieval_threshold: float = 0.7  # relevance threshold for retrieval
    max_context_tokens: int = 4096
    handoff_payload_fields: List[str] = field(default_factory=lambda: ["summary", "key_facts", "active_tools"])

@dataclass
class ContextEvalResult:
    retention_quality: float    # 0-1: how well key info is preserved
    cost_efficiency: float      # 0-1: inverse of token usage
    handoff_fidelity: float     # 0-1: info preserved across handoffs
    hallucination_risk: float   # 0-1: risk of hallucination from bad context

class ContextPolicyOptimizer:
    """Optimizes context policies using evolutionary parameter search."""

    def __init__(self, population_size: int = 20):
        self.population_size = population_size
        self.population: List[ContextPolicy] = []
        self.eval_history: List[Tuple[ContextPolicy, ContextEvalResult]] = []

    def initialize_population(self) -> List[ContextPolicy]:
        """Create diverse initial population of context policies."""
        self.population = []
        for _ in range(self.population_size):
            policy = ContextPolicy(
                compaction_interval=random.randint(5, 30),
                overlap_window=random.randint(1, 5),
                retrieval_threshold=random.uniform(0.5, 0.95),
                max_context_tokens=random.choice([2048, 4096, 8192, 16384]),
                handoff_payload_fields=random.sample(
                    ["summary", "key_facts", "active_tools", "recent_actions", "user_preferences", "error_context"],
                    k=random.randint(2, 5)
                )
            )
            self.population.append(policy)
        return self.population

    def evaluate_policy(self, policy: ContextPolicy) -> ContextEvalResult:
        """Mock evaluation of a context policy."""
        # Simulate realistic tradeoffs
        base_retention = min(1.0, policy.overlap_window / 5 + policy.retrieval_threshold * 0.5)
        cost_eff = 1.0 - (policy.max_context_tokens / 16384) * 0.7
        handoff = len(policy.handoff_payload_fields) / 6.0
        hallucination = max(0, 1.0 - policy.retrieval_threshold - policy.overlap_window * 0.05)

        noise = lambda: random.gauss(0, 0.03)
        return ContextEvalResult(
            retention_quality=max(0, min(1, base_retention + noise())),
            cost_efficiency=max(0, min(1, cost_eff + noise())),
            handoff_fidelity=max(0, min(1, handoff + noise())),
            hallucination_risk=max(0, min(1, hallucination + noise()))
        )

    def mutate(self, policy: ContextPolicy) -> ContextPolicy:
        """Mutate a context policy."""
        import copy
        new = copy.deepcopy(policy)
        mutation = random.choice(["compaction", "overlap", "threshold", "tokens", "fields"])
        if mutation == "compaction":
            new.compaction_interval = max(3, new.compaction_interval + random.randint(-3, 3))
        elif mutation == "overlap":
            new.overlap_window = max(1, min(10, new.overlap_window + random.randint(-1, 1)))
        elif mutation == "threshold":
            new.retrieval_threshold = max(0.3, min(0.99, new.retrieval_threshold + random.uniform(-0.1, 0.1)))
        elif mutation == "tokens":
            new.max_context_tokens = random.choice([2048, 4096, 8192, 16384])
        elif mutation == "fields":
            all_fields = ["summary", "key_facts", "active_tools", "recent_actions", "user_preferences", "error_context"]
            new.handoff_payload_fields = random.sample(all_fields, k=random.randint(2, 5))
        return new

    def crossover(self, p1: ContextPolicy, p2: ContextPolicy) -> ContextPolicy:
        """Crossover two policies."""
        return ContextPolicy(
            compaction_interval=random.choice([p1.compaction_interval, p2.compaction_interval]),
            overlap_window=random.choice([p1.overlap_window, p2.overlap_window]),
            retrieval_threshold=random.choice([p1.retrieval_threshold, p2.retrieval_threshold]),
            max_context_tokens=random.choice([p1.max_context_tokens, p2.max_context_tokens]),
            handoff_payload_fields=random.choice([p1.handoff_payload_fields, p2.handoff_payload_fields])
        )

    def optimize(self, generations: int = 50) -> Tuple[ContextPolicy, ContextEvalResult]:
        """Run evolutionary optimization loop."""
        if not self.population:
            self.initialize_population()

        best_policy = None
        best_score = -float('inf')

        for gen in range(generations):
            # Evaluate all
            results = [(p, self.evaluate_policy(p)) for p in self.population]
            self.eval_history.extend(results)

            # Score: weighted combination (maximize retention+handoff+cost, minimize hallucination)
            scored = [(p, r, r.retention_quality + r.cost_efficiency + r.handoff_fidelity - r.hallucination_risk) for p, r in results]
            scored.sort(key=lambda x: x[2], reverse=True)

            if scored[0][2] > best_score:
                best_score = scored[0][2]
                best_policy = scored[0][0]

            # Selection: top half survives
            survivors = [p for p, r, s in scored[:self.population_size // 2]]

            # Breed new population
            new_pop = list(survivors)
            while len(new_pop) < self.population_size:
                if random.random() < 0.7:
                    parent = random.choice(survivors)
                    new_pop.append(self.mutate(parent))
                else:
                    p1, p2 = random.sample(survivors, 2)
                    new_pop.append(self.crossover(p1, p2))

            self.population = new_pop

        best_result = self.evaluate_policy(best_policy)
        return best_policy, best_result
