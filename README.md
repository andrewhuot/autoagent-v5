# AutoAgent v5

Multi-agent optimization platform. Takes an agent tree (e.g., an ADK orchestrator with specialist sub-agents) and automatically optimizes prompts, tools, routing, context policies, and topology — then deploys improvements safely.

## Architecture

### Backend (Python / FastAPI)
- **Hybrid Search Orchestrator (HSO)** — MCTS, Bayesian Optimization, Evolutionary operators with contextual bandit selection
- **Constrained Pareto Archive (CPA)** — Multi-objective optimization with feasibility filtering, crowding diversity, and hypervolume tracking
- **Adaptive Constraint Manager (ACM)** — Policy profiles (STRICT_SAFETY_ENTERPRISE, LOW_LATENCY_INTERNAL, BALANCED_EXPERIMENTATION)
- **Context Policy Optimizer (CPO)** — Optimizes session transforms, compaction intervals, retrieval gating
- **Safety Co-Evolution Loop (SCEL)** — Continuous adversarial red-team with severity scoring and auto-canary rollback
- **Research Memory Graph v2 (RMG2)** — Graph-based experiment/pattern memory with transfer learning

### Frontend (React 18 / TypeScript / Vite / Tailwind / Recharts)
Observatory Dashboard with:
- Agent tree visualization (interactive hierarchy with node metrics)
- Pareto frontier scatter plots + radar tradeoff charts
- Experiment timeline with WebSocket live progress
- Candidate comparison table (sortable, expandable, risk badges)
- Deployment control panel (canary/full deploy, rollback)
- Morning briefing page (sparklines, alerts, recommended actions)

### Optimization Dimensions
| Level | Target |
|-------|--------|
| L1 | Prompt/instruction optimization |
| L2 | Tool configuration |
| L3 | Routing/orchestration policy |
| L4 | Cross-tree shared-agent optimization |
| L5 | Structure/topology |
| D1 | Context policy (cross-cutting) |
| D2 | Governance policy (cross-cutting) |

### Experiment Lifecycle
Diagnose → Plan → Propose → Evaluate → Rank/Archive → Deploy → Learn Online

## Quick Start

### Docker Compose (recommended)

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

### Local Development

**Backend:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/trees` | List agent trees |
| POST | `/api/trees` | Create agent tree |
| GET | `/api/trees/{id}/nodes` | List nodes in tree |
| GET | `/api/experiments` | List experiments |
| POST | `/api/experiments` | Create experiment |
| POST | `/api/experiments/{id}/start` | Start optimization run |
| GET | `/api/experiments/{id}/status` | Get experiment progress |
| GET | `/api/experiments/{id}/candidates` | List generated candidates |
| GET | `/api/pareto/{experiment_id}` | Get Pareto front |
| GET | `/api/pareto/{experiment_id}/hypervolume` | Get hypervolume metrics |
| GET | `/api/dashboard/briefing` | Executive summary |
| GET | `/api/dashboard/stats` | System statistics |
| GET | `/api/deployments` | List deployments |
| POST | `/api/deployments` | Create deployment |
| GET | `/api/constraints/profiles` | List constraint profiles |
| WS | `/ws/experiments/{id}` | Live experiment progress |

## Tech Stack

- **Backend**: Python 3.11, FastAPI, SQLAlchemy (async), SQLite/PostgreSQL, Pydantic v2
- **Frontend**: React 19, Vite 8, TypeScript 5.9, Tailwind CSS 4, Recharts 3
- **Infrastructure**: Docker Compose, uvicorn
