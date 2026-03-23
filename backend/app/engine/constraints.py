"""Adaptive Constraint Manager with three policy profiles."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from app.engine.pareto import Candidate, ObjectiveVector


class PolicyProfile(Enum):
    STRICT_SAFETY_ENTERPRISE = "strict"
    LOW_LATENCY_INTERNAL = "low_latency"
    BALANCED_EXPERIMENTATION = "balanced"


@dataclass
class ConstraintResult:
    """Result of a constraint check."""

    feasible: bool
    violations: list[ConstraintViolationRecord]
    soft_penalty: float
    profile: PolicyProfile

    @property
    def violation_names(self) -> list[str]:
        return [v.description for v in self.violations]


@dataclass
class ConstraintViolationRecord:
    """Record of a single constraint violation."""

    violation_type: str  # "hard_bound" or "soft_target"
    objective_name: str
    value: float
    bound: float
    description: str


# Profile definitions
PROFILE_CONFIGS: dict[PolicyProfile, dict] = {
    PolicyProfile.STRICT_SAFETY_ENTERPRISE: {
        "hard_bounds": {
            "safety": (0.95, None),  # (min, max) - None means unbounded
            "latency": (None, 200),
        },
        "soft_targets": {"quality": 0.9, "cost": 0.3},
        "risk_tier": "low",
        "approval_required": True,
    },
    PolicyProfile.LOW_LATENCY_INTERNAL: {
        "hard_bounds": {
            "latency": (None, 100),
            "safety": (0.8, None),
        },
        "soft_targets": {"quality": 0.7},
        "risk_tier": "medium",
        "approval_required": False,
    },
    PolicyProfile.BALANCED_EXPERIMENTATION: {
        "hard_bounds": {
            "safety": (0.7, None),
        },
        "soft_targets": {"quality": 0.8, "latency": 300, "cost": 0.5},
        "risk_tier": "high",
        "approval_required": False,
    },
}


class AdaptiveConstraintManager:
    """Manages constraint checking across multiple policy profiles."""

    def __init__(
        self,
        custom_profiles: Optional[dict[PolicyProfile, dict]] = None,
    ):
        self.profiles = custom_profiles or PROFILE_CONFIGS
        self.violation_log: list[ConstraintViolationRecord] = []

    def is_feasible(
        self,
        candidate: Candidate,
        profile: PolicyProfile,
    ) -> tuple[bool, list[str]]:
        """Check hard bounds. Returns (feasible, list_of_violation_descriptions)."""
        config = self.profiles[profile]
        violations: list[str] = []

        for obj_name, (lower, upper) in config["hard_bounds"].items():
            value = candidate.objectives.values.get(obj_name)
            if value is None:
                continue

            if lower is not None and value < lower:
                violations.append(
                    f"{obj_name}={value:.4f} < min_bound={lower}"
                )
            if upper is not None and value > upper:
                violations.append(
                    f"{obj_name}={value:.4f} > max_bound={upper}"
                )

        return len(violations) == 0, violations

    def soft_penalty(
        self,
        candidate: Candidate,
        profile: PolicyProfile,
    ) -> float:
        """Compute penalty for soft target violations.

        Returns a non-negative penalty where 0 means all soft targets are met.
        """
        config = self.profiles[profile]
        penalty = 0.0

        for obj_name, target in config["soft_targets"].items():
            value = candidate.objectives.values.get(obj_name)
            if value is None:
                penalty += 1.0  # Missing value is a full penalty
                continue

            # Determine if this is a "higher is better" or "lower is better" target
            # For quality/safety: higher is better -> penalize if below target
            # For cost/latency: lower is better -> penalize if above target
            if obj_name in ("cost", "latency"):
                if value > target:
                    penalty += (value - target) / max(target, 1e-6)
            else:
                if value < target:
                    penalty += (target - value) / max(target, 1e-6)

        return penalty

    def check_and_log(
        self,
        candidate: Candidate,
        profile: PolicyProfile,
    ) -> ConstraintResult:
        """Full constraint check with audit logging."""
        config = self.profiles[profile]
        violations: list[ConstraintViolationRecord] = []

        # Check hard bounds
        for obj_name, (lower, upper) in config["hard_bounds"].items():
            value = candidate.objectives.values.get(obj_name)
            if value is None:
                continue

            if lower is not None and value < lower:
                record = ConstraintViolationRecord(
                    violation_type="hard_bound",
                    objective_name=obj_name,
                    value=value,
                    bound=lower,
                    description=f"Hard bound violated: {obj_name}={value:.4f} < min={lower}",
                )
                violations.append(record)
                self.violation_log.append(record)

            if upper is not None and value > upper:
                record = ConstraintViolationRecord(
                    violation_type="hard_bound",
                    objective_name=obj_name,
                    value=value,
                    bound=upper,
                    description=f"Hard bound violated: {obj_name}={value:.4f} > max={upper}",
                )
                violations.append(record)
                self.violation_log.append(record)

        # Check soft targets
        for obj_name, target in config["soft_targets"].items():
            value = candidate.objectives.values.get(obj_name)
            if value is None:
                continue

            missed = False
            if obj_name in ("cost", "latency"):
                missed = value > target
            else:
                missed = value < target

            if missed:
                record = ConstraintViolationRecord(
                    violation_type="soft_target",
                    objective_name=obj_name,
                    value=value,
                    bound=target,
                    description=f"Soft target missed: {obj_name}={value:.4f} vs target={target}",
                )
                violations.append(record)
                self.violation_log.append(record)

        feasible = not any(v.violation_type == "hard_bound" for v in violations)
        penalty = self.soft_penalty(candidate, profile)

        return ConstraintResult(
            feasible=feasible,
            violations=violations,
            soft_penalty=penalty,
            profile=profile,
        )

    def get_profile_config(self, profile: PolicyProfile) -> dict:
        """Get the configuration for a profile."""
        return self.profiles[profile].copy()

    def get_risk_tier(self, profile: PolicyProfile) -> str:
        """Get the risk tier for a profile."""
        return self.profiles[profile]["risk_tier"]

    def requires_approval(self, profile: PolicyProfile) -> bool:
        """Check if a profile requires approval for deployment."""
        return self.profiles[profile]["approval_required"]
