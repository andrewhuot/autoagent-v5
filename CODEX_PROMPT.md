# AutoAgent v5 Build Task

Read BUILD_BRIEF.md, V5_PROPOSAL.md, and ARCHITECTURE_ANALYSIS.md in this directory.

Build AutoAgent v5 — a multi-agent optimization platform with:

## Phase 1 (Core Engine — do this first)
1. Python backend (FastAPI + SQLAlchemy + SQLite)
2. Hybrid Search Orchestrator with working MCTS operator + bandit-based operator selection
3. Constrained Pareto Archive with real multi-objective dominance, feasibility filtering, hypervolume tracking
4. Adaptive Constraint Manager with 3 policy profiles
5. Scoped evaluator with mock scoring (no real LLM calls)
6. Full experiment lifecycle: diagnose → propose → evaluate → rank → archive
7. Data model: objective_profiles, pareto_archives, operator_stats, experiments, research_memory, context_policy_configs, safety_incidents
8. Unit tests for all engine modules

## Phase 2 (Observatory Dashboard)
1. React 18 + Vite + TypeScript + Tailwind CSS
2. Agent tree visualization
3. Pareto frontier scatter plot (Recharts)
4. Experiment timeline with live WebSocket progress
5. Candidate comparison with risk badges
6. Deployment control panel
7. Morning briefing page

## Phase 3 (Advanced)
1. Context Policy Optimizer
2. Safety Co-Evolution Loop (adversarial red-team)
3. BO and Evolutionary operator implementations
4. Research Memory Graph v2

## Key constraints
- Engine must be algorithmically real (MCTS with proper UCB selection, Pareto dominance, not stubs)
- Mock all LLM/external calls
- Docker-compose for local dev
- Tests required for engine modules

Reference: V5_PROPOSAL.md has full architecture. ARCHITECTURE_ANALYSIS.md has gap analysis. SOTA_REVIEW.md has literature.
