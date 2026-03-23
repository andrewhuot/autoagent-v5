import type { DashboardBriefing } from '../../types';

interface MorningBriefingProps {
  briefing: DashboardBriefing | null;
  loading: boolean;
}

const mockBriefing: DashboardBriefing = {
  total_experiments: 47,
  active_experiments: 3,
  pareto_front_size: 12,
  best_hypervolume: 0.847,
  recent_improvements: [
    { experiment_name: 'Router Optimization #23', improvement_delta: 0.034, objective: 'quality', timestamp: '2026-03-23T08:15:00Z' },
    { experiment_name: 'Cost Reduction #18', improvement_delta: -0.12, objective: 'cost', timestamp: '2026-03-23T06:42:00Z' },
    { experiment_name: 'Latency Tuning #41', improvement_delta: -15.2, objective: 'latency', timestamp: '2026-03-22T22:30:00Z' },
  ],
  risk_alerts: [
    { message: 'Safety score dropped below 95% in experiment #44', severity: 'warning', experiment_id: 'exp-044' },
    { message: 'Cost constraint violated in candidate C-189', severity: 'critical', experiment_id: 'exp-045' },
  ],
  recommended_actions: [
    'Review Pareto front for deployment candidates',
    'Investigate latency regression in specialist-nlp node',
    'Run safety evaluation on top 3 candidates',
  ],
};

export default function MorningBriefing({ briefing, loading }: MorningBriefingProps) {
  const b = briefing ?? mockBriefing;

  if (loading) {
    return <div className="bg-slate-800 border border-slate-700 rounded-lg p-6 h-64 animate-pulse" />;
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      {/* Summary Cards */}
      <div className="bg-slate-800 border border-slate-700 rounded-lg p-5">
        <h3 className="text-sm font-medium text-slate-400 mb-4">Overview</h3>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <div className="text-2xl font-bold text-slate-100">{b.total_experiments}</div>
            <div className="text-xs text-slate-500">Total Experiments</div>
          </div>
          <div>
            <div className="text-2xl font-bold text-emerald-400">{b.active_experiments}</div>
            <div className="text-xs text-slate-500">Active</div>
          </div>
          <div>
            <div className="text-2xl font-bold text-indigo-400">{b.pareto_front_size}</div>
            <div className="text-xs text-slate-500">Pareto Front Size</div>
          </div>
          <div>
            <div className="text-2xl font-bold text-purple-400">{b.best_hypervolume.toFixed(3)}</div>
            <div className="text-xs text-slate-500">Best Hypervolume</div>
          </div>
        </div>
      </div>

      {/* Recent Improvements */}
      <div className="bg-slate-800 border border-slate-700 rounded-lg p-5">
        <h3 className="text-sm font-medium text-slate-400 mb-4">Recent Improvements</h3>
        <div className="space-y-3">
          {b.recent_improvements.map((imp, i) => (
            <div key={i} className="flex items-center justify-between">
              <div>
                <div className="text-sm text-slate-200">{imp.experiment_name}</div>
                <div className="text-xs text-slate-500">{imp.objective}</div>
              </div>
              <span className={`text-sm font-mono font-medium ${imp.improvement_delta > 0 ? 'text-emerald-400' : 'text-amber-400'}`}>
                {imp.improvement_delta > 0 ? '+' : ''}{imp.improvement_delta.toFixed(3)}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Alerts & Actions */}
      <div className="space-y-4">
        <div className="bg-slate-800 border border-slate-700 rounded-lg p-5">
          <h3 className="text-sm font-medium text-slate-400 mb-3">Risk Alerts</h3>
          <div className="space-y-2">
            {b.risk_alerts.length === 0 && <p className="text-sm text-slate-500">No active alerts</p>}
            {b.risk_alerts.map((alert, i) => (
              <div
                key={i}
                className={`text-xs p-2 rounded border ${
                  alert.severity === 'critical'
                    ? 'bg-red-500/10 border-red-500/30 text-red-400'
                    : 'bg-amber-500/10 border-amber-500/30 text-amber-400'
                }`}
              >
                {alert.message}
              </div>
            ))}
          </div>
        </div>
        <div className="bg-slate-800 border border-slate-700 rounded-lg p-5">
          <h3 className="text-sm font-medium text-slate-400 mb-3">Recommended Actions</h3>
          <ul className="space-y-2">
            {b.recommended_actions.map((action, i) => (
              <li key={i} className="text-sm text-slate-300 flex items-start gap-2">
                <span className="text-indigo-400 mt-0.5">-</span>
                {action}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
