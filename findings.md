# Findings & Decisions

## Requirements
- Build AutoAgent v5 from provided docs (`CODEX_PROMPT.md`, `BUILD_BRIEF.md`, `V5_PROPOSAL.md`, `ARCHITECTURE_ANALYSIS.md`).
- Complete all three phases:
  - Phase 1: Core Engine (backend + optimization core + tests).
  - Phase 2: Observatory Dashboard (React + Tailwind + Recharts + WS progress UI).
  - Phase 3: Advanced features (CPO, SCEL, BO/EVO, RMG2).
- MCTS and Pareto must be algorithmically real, not placeholders.
- Use mock/scoped evaluator (no real LLM API calls).
- Use Python backend stack: FastAPI + SQLAlchemy + SQLite (dev).
- Include Docker-compose for local development.
- On completion run: `openclaw system event --text 'Done: AutoAgent v5 Codex build complete' --mode now`.

## Acceptance Criteria (Extracted)
- Core lifecycle exists and runs end-to-end:
  - diagnose -> propose -> evaluate -> rank/archive -> (deploy hooks) -> learn
- HSO loop uses:
  - contextual operator selection (bandit-style) across MCTS/BO/EVO families
  - feasibility precheck
  - scoped evaluation
  - archive update
  - scheduler learning update
- MCTS operator includes:
  - tree nodes with visit counts and value estimates
  - UCB-based child selection
  - expansion and rollout/simulation
  - backpropagation of reward signal
  - reward tied to feasible multi-objective gain / risk penalty
- CPA includes:
  - objective vectors (quality, safety, latency, cost, routing accuracy, handoff fidelity)
  - hard constraint feasibility filtering
  - feasible/infeasible partitions
  - Pareto non-dominated frontier maintenance
  - diversity mechanism (crowding distance or equivalent)
  - hypervolume tracking over feasible frontier
- ACM includes exactly three policy profiles:
  - `STRICT_SAFETY_ENTERPRISE`
  - `LOW_LATENCY_INTERNAL`
  - `BALANCED_EXPERIMENTATION`
  with hard bounds, soft targets, risk tiers, and approval path metadata.
- Data model coverage includes (minimum):
  - `objective_profiles`
  - `pareto_archives`
  - `operator_stats`
  - `experiments`
  - `research_memory`
  - `context_policy_configs`
  - `safety_incidents`
- Phase 2 frontend includes:
  - agent tree visualization
  - Pareto frontier scatter plot
  - experiment timeline with live WS progress
  - candidate comparison table with risk badges
  - deployment control panel
  - morning briefing page
- Phase 3 advanced includes:
  - Context Policy Optimizer (CPO)
  - Safety Co-Evolution Loop (SCEL)
  - real BO and EVO operator implementations (not stubs)
  - Research Memory Graph v2
  - online scheduler adaptation hooks
- Test bar:
  - unit tests for all engine modules
  - backend API integration tests
  - frontend should build/render/navigate

## Research Findings
- Repository currently contains specification docs only; no implementation code yet.
- Session catch-up indicates prior unsynced context but no substantive code changes in current git diff.
- Proposal details required operator families and reward target:
  - risk-adjusted feasible hypervolume gain per cost unit.
- Architecture analysis explicitly calls out priority sequence:
  - search backbone -> constrained Pareto -> context policy -> safety stress -> proposal calibration.
- BFS can exist as fallback diagnostic primitive but not primary search backbone.
- CPO and governance are cross-cutting dimensions (D1/D2) in addition to L1-L5 optimization levels.

## Technical Decisions
| Decision | Rationale |
|----------|-----------|
| Defer architecture-level decisions until full doc extraction | Avoid building against incomplete assumptions |
| Build monorepo with `backend/` + `frontend/` from scratch | Current repository is docs-only |
| Implement mathematically real MCTS/UCB and Pareto dominance first | This is the critical user constraint and Phase 1 blocker |
| Use deterministic mock evaluators with seeded randomness | Preserves testability and avoids external dependencies |

## Issues Encountered
| Issue | Resolution |
|-------|------------|
| Unsynced previous session context detected | Used catchup script + git diff to confirm current workspace state |

## Resources
- `CODEX_PROMPT.md`
- `BUILD_BRIEF.md`
- `V5_PROPOSAL.md`
- `ARCHITECTURE_ANALYSIS.md`
- `EVALUATION_FRAMEWORK.md`
- `SOTA_REVIEW.md`

## Visual/Browser Findings
- None.
