// Agent Tree types
export interface AgentNode {
  id: string;
  name: string;
  type: 'orchestrator' | 'specialist' | 'router';
  status: 'active' | 'idle' | 'error' | 'disabled';
  parent_id: string | null;
  children: AgentNode[];
  config: Record<string, unknown>;
  metrics?: {
    requests_handled?: number;
    avg_latency_ms?: number;
    error_rate?: number;
  };
}

export interface AgentTree {
  id: string;
  name: string;
  description: string;
  root: AgentNode;
  created_at: string;
  updated_at: string;
  version: number;
}

// Experiment types
export interface ObjectiveVector {
  quality: number;
  safety: number;
  latency: number;
  cost: number;
  [key: string]: number;
}

export interface ConstraintViolation {
  constraint_name: string;
  value: number;
  threshold: number;
  severity: 'warning' | 'critical';
}

export interface ExperimentCandidate {
  id: string;
  experiment_id: string;
  objectives: ObjectiveVector;
  feasible: boolean;
  pareto_rank: number;
  constraint_violations: ConstraintViolation[];
  config_diff: Record<string, unknown>;
  created_at: string;
  risk_level: 'safe' | 'review' | 'risky';
}

export interface Experiment {
  id: string;
  name: string;
  tree_id: string;
  operator: string;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
  progress: number;
  candidates_count: number;
  best_hypervolume: number;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  config: Record<string, unknown>;
}

// Pareto types
export interface ParetoEntry {
  id: string;
  candidate_id: string;
  objectives: ObjectiveVector;
  rank: number;
  crowding_distance: number;
  feasible: boolean;
}

export interface ParetoArchiveData {
  experiment_id: string;
  entries: ParetoEntry[];
  hypervolume: number;
  reference_point: ObjectiveVector;
  generation: number;
}

// Objective & Constraint profiles
export interface ObjectiveProfile {
  name: string;
  direction: 'minimize' | 'maximize';
  weight: number;
  bounds: { min: number; max: number };
}

export interface ConstraintProfile {
  id: string;
  name: string;
  constraints: Array<{
    name: string;
    type: 'upper_bound' | 'lower_bound' | 'equality';
    threshold: number;
    penalty_weight: number;
  }>;
}

// Deployment types
export interface Deployment {
  id: string;
  candidate_id: string;
  experiment_id: string;
  type: 'canary' | 'full';
  status: 'deploying' | 'active' | 'rolling_back' | 'rolled_back' | 'completed';
  traffic_percentage: number;
  created_at: string;
  completed_at: string | null;
  metrics?: {
    requests: number;
    error_rate: number;
    p99_latency: number;
  };
}

// Dashboard types
export interface DashboardBriefing {
  total_experiments: number;
  active_experiments: number;
  pareto_front_size: number;
  best_hypervolume: number;
  recent_improvements: Array<{
    experiment_name: string;
    improvement_delta: number;
    objective: string;
    timestamp: string;
  }>;
  risk_alerts: Array<{
    message: string;
    severity: 'warning' | 'critical';
    experiment_id: string;
  }>;
  recommended_actions: string[];
}

export interface SystemStats {
  hypervolume_trend: Array<{ timestamp: string; value: number }>;
  experiment_throughput: Array<{ timestamp: string; value: number }>;
  safety_scores: Array<{ timestamp: string; value: number }>;
  cost_efficiency: Array<{ timestamp: string; value: number }>;
}

// WebSocket message types
export interface WSMessage {
  type: 'progress' | 'candidate_found' | 'experiment_complete' | 'error';
  experiment_id: string;
  data: Record<string, unknown>;
  timestamp: string;
}
