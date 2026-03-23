import { useState } from 'react';
import type { Deployment } from '../../types';

interface DeploymentPanelProps {
  deployments: Deployment[];
  loading: boolean;
  onDeploy?: (candidateId: string, type: 'canary' | 'full') => void;
  onRollback?: (deploymentId: string) => void;
}

const mockDeployments: Deployment[] = [
  {
    id: 'dep-005', candidate_id: 'C-003', experiment_id: 'exp-046', type: 'canary',
    status: 'active', traffic_percentage: 10, created_at: '2026-03-23T08:00:00Z', completed_at: null,
    metrics: { requests: 1243, error_rate: 0.005, p99_latency: 312 },
  },
  {
    id: 'dep-004', candidate_id: 'C-001', experiment_id: 'exp-045', type: 'full',
    status: 'completed', traffic_percentage: 100, created_at: '2026-03-22T14:00:00Z', completed_at: '2026-03-22T15:30:00Z',
    metrics: { requests: 45230, error_rate: 0.008, p99_latency: 289 },
  },
  {
    id: 'dep-003', candidate_id: 'C-012', experiment_id: 'exp-043', type: 'canary',
    status: 'rolled_back', traffic_percentage: 0, created_at: '2026-03-21T10:00:00Z', completed_at: '2026-03-21T10:45:00Z',
    metrics: { requests: 892, error_rate: 0.045, p99_latency: 560 },
  },
];

const mockParetoCandidate = [
  { id: 'C-003', quality: 0.91, safety: 0.97, latency: 185, cost: 0.42 },
  { id: 'C-007', quality: 0.88, safety: 0.99, latency: 210, cost: 0.38 },
  { id: 'C-011', quality: 0.93, safety: 0.94, latency: 165, cost: 0.55 },
];

const statusStyles: Record<string, { bg: string; text: string }> = {
  deploying: { bg: 'bg-indigo-500/20', text: 'text-indigo-400' },
  active: { bg: 'bg-emerald-500/20', text: 'text-emerald-400' },
  rolling_back: { bg: 'bg-amber-500/20', text: 'text-amber-400' },
  rolled_back: { bg: 'bg-red-500/20', text: 'text-red-400' },
  completed: { bg: 'bg-slate-500/20', text: 'text-slate-400' },
};

function formatTime(ts: string) {
  return new Date(ts).toLocaleString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
}

export default function DeploymentPanel({ deployments, loading, onDeploy, onRollback }: DeploymentPanelProps) {
  const [deployingId, setDeployingId] = useState<string | null>(null);
  const data = deployments.length > 0 ? deployments : mockDeployments;

  if (loading) {
    return <div className="bg-slate-800 border border-slate-700 rounded-lg p-6 h-64 animate-pulse" />;
  }

  return (
    <div className="space-y-6">
      {/* Deployable Candidates */}
      <div className="bg-slate-800 border border-slate-700 rounded-lg p-5">
        <h3 className="text-lg font-semibold text-slate-100 mb-4">Deployable Candidates</h3>
        <p className="text-xs text-slate-500 mb-4">Pareto-optimal candidates ready for deployment</p>
        <div className="space-y-3">
          {mockParetoCandidate.map((c) => (
            <div key={c.id} className="flex items-center justify-between p-3 bg-slate-900/50 rounded-lg border border-slate-700/50">
              <div className="flex items-center gap-4">
                <span className="text-sm font-mono text-slate-200">{c.id}</span>
                <div className="flex items-center gap-3 text-xs text-slate-400">
                  <span>Q: <span className="text-slate-300">{c.quality.toFixed(2)}</span></span>
                  <span>S: <span className="text-slate-300">{c.safety.toFixed(2)}</span></span>
                  <span>L: <span className="text-slate-300">{c.latency}ms</span></span>
                  <span>$: <span className="text-slate-300">{c.cost.toFixed(2)}</span></span>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => { setDeployingId(c.id); onDeploy?.(c.id, 'canary'); }}
                  disabled={deployingId === c.id}
                  className="px-3 py-1.5 text-xs bg-amber-600 hover:bg-amber-500 text-white rounded-lg font-medium transition-colors disabled:opacity-50"
                >
                  Canary Deploy
                </button>
                <button
                  onClick={() => { setDeployingId(c.id); onDeploy?.(c.id, 'full'); }}
                  disabled={deployingId === c.id}
                  className="px-3 py-1.5 text-xs bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg font-medium transition-colors disabled:opacity-50"
                >
                  Full Deploy
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Active Deployments */}
      <div className="bg-slate-800 border border-slate-700 rounded-lg p-5">
        <h3 className="text-lg font-semibold text-slate-100 mb-4">Deployment History</h3>
        <div className="space-y-3">
          {data.map((dep) => {
            const style = statusStyles[dep.status] ?? statusStyles.completed;
            return (
              <div key={dep.id} className="p-4 bg-slate-900/50 rounded-lg border border-slate-700/50">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-3">
                    <span className="text-sm font-mono text-slate-200">{dep.id}</span>
                    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${style.bg} ${style.text}`}>
                      {dep.status.replace('_', ' ')}
                    </span>
                    <span className="text-xs text-slate-500">{dep.type}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-slate-500">{formatTime(dep.created_at)}</span>
                    {(dep.status === 'active' || dep.status === 'deploying') && (
                      <button
                        onClick={() => onRollback?.(dep.id)}
                        className="px-3 py-1.5 text-xs bg-red-600 hover:bg-red-500 text-white rounded-lg font-medium transition-colors"
                      >
                        Rollback
                      </button>
                    )}
                  </div>
                </div>

                <div className="flex items-center gap-4 text-xs">
                  <span className="text-slate-500">Candidate: <span className="text-slate-300 font-mono">{dep.candidate_id}</span></span>
                  <span className="text-slate-500">Traffic: <span className="text-slate-300">{dep.traffic_percentage}%</span></span>
                </div>

                {dep.metrics && (
                  <div className="grid grid-cols-3 gap-4 mt-3 pt-3 border-t border-slate-700/50">
                    <div>
                      <div className="text-xs text-slate-500">Requests</div>
                      <div className="text-sm font-mono text-slate-200">{dep.metrics.requests.toLocaleString()}</div>
                    </div>
                    <div>
                      <div className="text-xs text-slate-500">Error Rate</div>
                      <div className={`text-sm font-mono ${dep.metrics.error_rate > 0.02 ? 'text-red-400' : 'text-emerald-400'}`}>
                        {(dep.metrics.error_rate * 100).toFixed(2)}%
                      </div>
                    </div>
                    <div>
                      <div className="text-xs text-slate-500">P99 Latency</div>
                      <div className="text-sm font-mono text-slate-200">{dep.metrics.p99_latency}ms</div>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
