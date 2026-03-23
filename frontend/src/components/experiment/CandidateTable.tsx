import { useState } from 'react';
import type { ExperimentCandidate } from '../../types';

interface CandidateTableProps {
  candidates: ExperimentCandidate[];
  loading: boolean;
}

type SortKey = 'quality' | 'safety' | 'latency' | 'cost' | 'pareto_rank';
type SortDir = 'asc' | 'desc';

const mockCandidates: ExperimentCandidate[] = Array.from({ length: 12 }, (_, i) => ({
  id: `C-${String(i + 1).padStart(3, '0')}`,
  experiment_id: 'exp-047',
  objectives: {
    quality: 0.75 + Math.random() * 0.2,
    safety: 0.8 + Math.random() * 0.18,
    latency: 80 + Math.random() * 300,
    cost: 0.2 + Math.random() * 0.6,
  },
  feasible: Math.random() > 0.2,
  pareto_rank: Math.ceil(Math.random() * 4),
  constraint_violations: Math.random() > 0.7
    ? [{ constraint_name: 'max_latency', value: 450, threshold: 400, severity: 'warning' as const }]
    : [],
  config_diff: { temperature: 0.7 + Math.random() * 0.3, max_tokens: Math.floor(500 + Math.random() * 1500) },
  created_at: new Date(Date.now() - Math.random() * 86400000).toISOString(),
  risk_level: Math.random() > 0.7 ? 'risky' : Math.random() > 0.4 ? 'review' : 'safe',
}));

const riskBadge: Record<string, { bg: string; text: string; label: string }> = {
  safe: { bg: 'bg-emerald-500/20', text: 'text-emerald-400', label: 'Safe' },
  review: { bg: 'bg-amber-500/20', text: 'text-amber-400', label: 'Review' },
  risky: { bg: 'bg-red-500/20', text: 'text-red-400', label: 'Risky' },
};

export default function CandidateTable({ candidates, loading }: CandidateTableProps) {
  const [sortKey, setSortKey] = useState<SortKey>('pareto_rank');
  const [sortDir, setSortDir] = useState<SortDir>('asc');
  const [expandedId, setExpandedId] = useState<string | null>(null);

  const data = candidates.length > 0 ? candidates : mockCandidates;

  const sorted = [...data].sort((a, b) => {
    let aVal: number, bVal: number;
    if (sortKey === 'pareto_rank') {
      aVal = a.pareto_rank;
      bVal = b.pareto_rank;
    } else {
      aVal = a.objectives[sortKey];
      bVal = b.objectives[sortKey];
    }
    return sortDir === 'asc' ? aVal - bVal : bVal - aVal;
  });

  function toggleSort(key: SortKey) {
    if (sortKey === key) {
      setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'));
    } else {
      setSortKey(key);
      setSortDir('asc');
    }
  }

  function SortHeader({ label, col }: { label: string; col: SortKey }) {
    const active = sortKey === col;
    return (
      <th
        className="px-3 py-3 text-left text-xs font-medium text-slate-400 cursor-pointer hover:text-slate-200 select-none"
        onClick={() => toggleSort(col)}
      >
        <span className="flex items-center gap-1">
          {label}
          {active && <span className="text-indigo-400">{sortDir === 'asc' ? '\u2191' : '\u2193'}</span>}
        </span>
      </th>
    );
  }

  if (loading) {
    return <div className="bg-slate-800 border border-slate-700 rounded-lg p-6 h-64 animate-pulse" />;
  }

  return (
    <div className="bg-slate-800 border border-slate-700 rounded-lg overflow-hidden">
      <div className="p-4 border-b border-slate-700">
        <h3 className="text-lg font-semibold text-slate-100">Candidates</h3>
        <p className="text-xs text-slate-500 mt-1">{data.length} candidates evaluated</p>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-slate-800/50 border-b border-slate-700">
            <tr>
              <th className="px-3 py-3 text-left text-xs font-medium text-slate-400">ID</th>
              <SortHeader label="Quality" col="quality" />
              <SortHeader label="Safety" col="safety" />
              <SortHeader label="Latency" col="latency" />
              <SortHeader label="Cost" col="cost" />
              <th className="px-3 py-3 text-left text-xs font-medium text-slate-400">Feasible</th>
              <SortHeader label="Rank" col="pareto_rank" />
              <th className="px-3 py-3 text-left text-xs font-medium text-slate-400">Risk</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-700/50">
            {sorted.map((c) => {
              const risk = riskBadge[c.risk_level] ?? riskBadge.safe;
              const expanded = expandedId === c.id;
              return (
                <tr key={c.id} className="group">
                  <td colSpan={8} className="p-0">
                    <button
                      onClick={() => setExpandedId(expanded ? null : c.id)}
                      className="w-full text-left"
                    >
                      <div className="flex hover:bg-slate-700/30 transition-colors">
                        <div className="px-3 py-3 text-sm font-mono text-slate-300 w-[80px]">{c.id}</div>
                        <div className="px-3 py-3 text-sm font-mono text-slate-200 w-[90px]">{c.objectives.quality.toFixed(3)}</div>
                        <div className="px-3 py-3 text-sm font-mono text-slate-200 w-[90px]">{c.objectives.safety.toFixed(3)}</div>
                        <div className="px-3 py-3 text-sm font-mono text-slate-200 w-[90px]">{c.objectives.latency.toFixed(0)}ms</div>
                        <div className="px-3 py-3 text-sm font-mono text-slate-200 w-[90px]">${c.objectives.cost.toFixed(3)}</div>
                        <div className="px-3 py-3 w-[80px]">
                          {c.feasible ? (
                            <span className="inline-flex items-center gap-1 text-xs text-emerald-400">
                              <span className="w-1.5 h-1.5 bg-emerald-400 rounded-full" /> Yes
                            </span>
                          ) : (
                            <span className="inline-flex items-center gap-1 text-xs text-red-400">
                              <span className="w-1.5 h-1.5 bg-red-400 rounded-full" /> No
                            </span>
                          )}
                        </div>
                        <div className="px-3 py-3 text-sm font-mono text-slate-300 w-[60px]">{c.pareto_rank}</div>
                        <div className="px-3 py-3 w-[80px]">
                          <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${risk.bg} ${risk.text}`}>
                            {risk.label}
                          </span>
                        </div>
                      </div>
                    </button>

                    {expanded && (
                      <div className="px-4 pb-4 bg-slate-750 border-t border-slate-700/50">
                        <div className="grid grid-cols-2 gap-4 pt-3">
                          <div>
                            <h5 className="text-xs font-medium text-slate-400 mb-2">Config Diff</h5>
                            <pre className="text-xs text-slate-300 bg-slate-900 rounded p-3 font-mono overflow-auto">
                              {JSON.stringify(c.config_diff, null, 2)}
                            </pre>
                          </div>
                          <div>
                            <h5 className="text-xs font-medium text-slate-400 mb-2">Constraint Violations</h5>
                            {c.constraint_violations.length === 0 ? (
                              <p className="text-xs text-slate-500">No violations</p>
                            ) : (
                              <div className="space-y-1">
                                {c.constraint_violations.map((v, i) => (
                                  <div key={i} className={`text-xs p-2 rounded ${
                                    v.severity === 'critical' ? 'bg-red-500/10 text-red-400' : 'bg-amber-500/10 text-amber-400'
                                  }`}>
                                    {v.constraint_name}: {v.value.toFixed(1)} (threshold: {v.threshold})
                                  </div>
                                ))}
                              </div>
                            )}
                          </div>
                        </div>
                      </div>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
