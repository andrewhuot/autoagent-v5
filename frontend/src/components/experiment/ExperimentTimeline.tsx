import type { Experiment } from '../../types';
import type { WSMessage } from '../../types';

interface ExperimentTimelineProps {
  experiments: Experiment[];
  wsMessages: WSMessage[];
  connected: boolean;
  loading: boolean;
}

const mockExperiments: Experiment[] = [
  {
    id: 'exp-047', name: 'Latency Optimization #47', tree_id: 'tree-001', operator: 'bayesian_search',
    status: 'running', progress: 0.65, candidates_count: 18, best_hypervolume: 0.852,
    created_at: '2026-03-23T09:00:00Z', started_at: '2026-03-23T09:01:00Z', completed_at: null, config: {},
  },
  {
    id: 'exp-046', name: 'Safety Hardening #46', tree_id: 'tree-001', operator: 'genetic_algorithm',
    status: 'completed', progress: 1, candidates_count: 32, best_hypervolume: 0.841,
    created_at: '2026-03-23T06:00:00Z', started_at: '2026-03-23T06:02:00Z', completed_at: '2026-03-23T07:45:00Z', config: {},
  },
  {
    id: 'exp-045', name: 'Cost Reduction #45', tree_id: 'tree-001', operator: 'random_search',
    status: 'completed', progress: 1, candidates_count: 24, best_hypervolume: 0.838,
    created_at: '2026-03-22T22:00:00Z', started_at: '2026-03-22T22:05:00Z', completed_at: '2026-03-22T23:30:00Z', config: {},
  },
  {
    id: 'exp-044', name: 'Router Refactor #44', tree_id: 'tree-001', operator: 'nsga_ii',
    status: 'failed', progress: 0.42, candidates_count: 8, best_hypervolume: 0.812,
    created_at: '2026-03-22T18:00:00Z', started_at: '2026-03-22T18:01:00Z', completed_at: '2026-03-22T18:30:00Z', config: {},
  },
];

const statusIcons: Record<string, { color: string; icon: string }> = {
  running: { color: 'bg-indigo-500', icon: '' },
  completed: { color: 'bg-emerald-500', icon: '' },
  failed: { color: 'bg-red-500', icon: '' },
  pending: { color: 'bg-slate-500', icon: '' },
  cancelled: { color: 'bg-amber-500', icon: '' },
};

function formatTime(ts: string) {
  const d = new Date(ts);
  return d.toLocaleString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
}

export default function ExperimentTimeline({ experiments, wsMessages, connected, loading }: ExperimentTimelineProps) {
  const data = experiments.length > 0 ? experiments : mockExperiments;

  if (loading) {
    return (
      <div className="space-y-4">
        {[1, 2, 3].map((i) => (
          <div key={i} className="bg-slate-800 border border-slate-700 rounded-lg p-4 h-24 animate-pulse" />
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-1">
      {connected && (
        <div className="flex items-center gap-2 mb-4 px-2">
          <span className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse" />
          <span className="text-xs text-emerald-400">Live updates active</span>
          {wsMessages.length > 0 && (
            <span className="text-xs text-slate-500">({wsMessages.length} events)</span>
          )}
        </div>
      )}

      <div className="relative">
        {/* Timeline line */}
        <div className="absolute left-5 top-0 bottom-0 w-px bg-slate-700" />

        {data.map((exp) => {
          const si = statusIcons[exp.status] ?? statusIcons.pending;
          return (
            <div key={exp.id} className="relative flex gap-4 pb-6">
              {/* Timeline dot */}
              <div className="relative z-10 flex-shrink-0">
                <div className={`w-10 h-10 rounded-full border-2 border-slate-800 flex items-center justify-center ${si.color}`}>
                  {exp.status === 'running' && (
                    <svg className="w-4 h-4 text-white animate-spin" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                    </svg>
                  )}
                  {exp.status === 'completed' && (
                    <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 12.75l6 6 9-13.5" />
                    </svg>
                  )}
                  {exp.status === 'failed' && (
                    <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  )}
                </div>
              </div>

              {/* Content */}
              <div className="flex-1 bg-slate-800 border border-slate-700 rounded-lg p-4">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="text-sm font-medium text-slate-100">{exp.name}</h4>
                  <span className="text-xs text-slate-500">{formatTime(exp.created_at)}</span>
                </div>
                <div className="flex items-center gap-4 text-xs text-slate-400">
                  <span>Operator: <span className="text-slate-300 font-mono">{exp.operator}</span></span>
                  <span>Candidates: <span className="text-slate-300">{exp.candidates_count}</span></span>
                  <span>HV: <span className="text-slate-300 font-mono">{exp.best_hypervolume.toFixed(3)}</span></span>
                </div>
                {exp.status === 'running' && (
                  <div className="mt-3">
                    <div className="w-full bg-slate-700 rounded-full h-2">
                      <div
                        className="bg-indigo-500 h-2 rounded-full transition-all duration-1000 animate-pulse"
                        style={{ width: `${exp.progress * 100}%` }}
                      />
                    </div>
                    <div className="text-xs text-indigo-400 mt-1 font-mono">{Math.round(exp.progress * 100)}% complete</div>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
