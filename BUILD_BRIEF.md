# AutoAgent v5 — Build Brief

## What This Is
AutoAgent is a multi-agent optimization platform. It takes an agent tree (e.g., an ADK orchestrator with specialist sub-agents) and automatically optimizes prompts, tools, routing, context policies, and topology — then deploys improvements safely.

## What v5 Adds Over v3
v3 was a working prototype with BFS search, weighted scoring, and static constraints. v5 upgrades the algorithmic core to SOTA while preserving the platform shell.

## Architecture (from research)

### Core Components to Build

1. **Hybrid Search Orchestrator (HSO)** — Central controller replacing BFS
   - Three operator families: MCTS, Bayesian Optimization, Evolutionary
   - Contextual bandit for operator selection (Thompson/UCB)
   - Budget-aware, risk-adjusted experiment planning
   - Key loop: `select_operator → generate_candidate → precheck → evaluate → archive → learn`

2. **Constrained Pareto Archive (CPA)** — Replaces weighted scoring
   - Multi-objective vectors: quality, safety, latency, cost, routing accuracy, handoff fidelity
   - Hard constraint filtering + Pareto non-dominated set + crowding diversity
   - Explicit feasible/infeasible separation
   - Hypervolume indicator tracking

3. **Context Policy Optimizer (CPO)** — NEW, cross-cutting
   - Optimizes: session-to-working-context transforms, compaction intervals, retrieval gating, handoff payloads
   - Evaluation slices: retention quality, cost under history growth, hallucination drift

4. **Adaptive Constraint Manager (ACM)** — Replaces static floors
   - Policy profiles: STRICT_SAFETY_ENTERPRISE, LOW_LATENCY_INTERNAL, BALANCED_EXPERIMENTATION
   - Each profile defines hard bounds, soft targets, rollout risk tiers, approval paths
   - Versioned + auditable constraint changes

5. **Safety Co-Evolution Loop (SCEL)** — NEW
   - Continuous adversarial red-team against candidates
   - Attack strategy memory, severity scoring, auto-canary rollback
   - Runs in parallel with optimization, feeds back into CPA + ACM

6. **Research Memory Graph v2 (RMG2)** — Upgrade from flat memory
   - Graph-based: nodes = experiments/patterns/anti-patterns, edges = transferability/contradiction/confidence
   - Better transfer learning across trees

### Optimization Dimensions
- L1: Prompt/instruction optimization
- L2: Tool configuration
- L3: Routing/orchestration policy
- L4: Cross-tree shared-agent optimization
- L5: Structure/topology
- D1: Context policy (cross-cutting)
- D2: Governance policy (cross-cutting)

### Experiment Lifecycle (7 stages)
A. Diagnose → B. Plan → C. Propose → D. Evaluate → E. Rank/Archive → F. Deploy → G. Learn Online

### Proposal Ensemble (Stage C generators)
- OPRO-style generator
- Reflexion memory-conditioned generator
- TextGrad-guided mutator
- ADAS-style structural proposer

## Tech Stack
- **Backend**: Python, FastAPI, SQLAlchemy, SQLite (dev) / PostgreSQL (prod)
- **Frontend**: React 18, Vite, TypeScript, Tailwind CSS, Recharts
- **Engine**: Pure Python algorithmic core (no ML frameworks needed — this is search/optimization)
- **Task Queue**: Celery or async background tasks
- **WebSocket**: Real-time training progress

## What to Build (Prioritized)

### Phase 1 — Core Engine (MUST HAVE)
- [ ] HSO with MCTS operator (primary), placeholder BO + EVO operators
- [ ] CPA with multi-objective vectors, feasibility filtering, Pareto front computation
- [ ] ACM with 3 policy profiles and constraint checking
- [ ] Scoped evaluator (mock LLM eval — use scoring functions, not real API calls)
- [ ] Experiment lifecycle: diagnose → propose → evaluate → rank → archive
- [ ] SQLite data model: objective_profiles, pareto_archives, operator_stats, experiments, research_memory

### Phase 2 — Observatory Dashboard
- [ ] Tree visualization (agent hierarchy)
- [ ] Pareto frontier view (scatter plot, pairwise tradeoff planes)
- [ ] Experiment timeline with live progress
- [ ] Candidate comparison table with risk badges
- [ ] Deployment control panel (promote/canary/rollback)
- [ ] Morning briefing page

### Phase 3 — Advanced Features
- [ ] CPO (context policy optimization)
- [ ] SCEL (safety co-evolution loop)
- [ ] RMG2 (graph-based research memory)
- [ ] BO and EVO operator implementations
- [ ] Online scheduler adaptation (bandit learning)

## Quality Bar
- All engine modules must have unit tests
- Backend API must have integration tests
- Frontend must render and be navigable
- The MCTS + Pareto engine must actually work algorithmically (not just stubs)
- Docker-compose for local dev

## Reference Code
- v3 backend: `~/Desktop/AutoAgent-v3/backend/app/` (2,673 lines Python)
- v3 frontend: `~/Desktop/AutoAgent-v3/frontend/src/` (React + Vite)
- v5 research: `~/Desktop/AutoAgent-v4-Research/` (V4_PROPOSAL.md, ARCHITECTURE_ANALYSIS.md, SOTA_REVIEW.md, EVALUATION_FRAMEWORK.md)

## Non-Goals
- No real LLM API calls (mock/simulate evaluations)
- No real ADK integration (mock adapter interface)
- No production deployment infra
