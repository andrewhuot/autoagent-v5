import { useState, useEffect } from 'react';
import ExperimentTimeline from '../components/experiment/ExperimentTimeline';
import ExperimentCard from '../components/experiment/ExperimentCard';
import CandidateTable from '../components/experiment/CandidateTable';
import { useWebSocket } from '../hooks/useWebSocket';
import type { Experiment, ExperimentCandidate } from '../types';
import { api } from '../api/client';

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
];

export default function ExperimentsPage() {
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [candidates, setCandidates] = useState<ExperimentCandidate[]>([]);
  const [selectedExp, setSelectedExp] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [view, setView] = useState<'timeline' | 'grid'>('timeline');

  const runningExp = experiments.find((e) => e.status === 'running') ?? null;
  const { messages, connected } = useWebSocket(runningExp?.id ?? null);

  useEffect(() => {
    let cancelled = false;

    api.getExperiments()
      .then((data) => {
        if (!cancelled) setExperiments(data as Experiment[]);
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof Error ? err.message : 'Failed to load');
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => { cancelled = true; };
  }, []);

  useEffect(() => {
    if (!selectedExp) return;
    api.getCandidates(selectedExp)
      .then((data) => setCandidates(data as ExperimentCandidate[]))
      .catch(() => setCandidates([]));
  }, [selectedExp]);

  const displayExperiments = experiments.length > 0 ? experiments : mockExperiments;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-100">Experiments</h2>
          <p className="text-sm text-slate-400 mt-1">Track and manage optimization experiments</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setView('timeline')}
            className={`px-3 py-1.5 text-xs rounded-lg font-medium transition-colors ${
              view === 'timeline' ? 'bg-indigo-600 text-white' : 'bg-slate-700 text-slate-400 hover:text-slate-200'
            }`}
          >
            Timeline
          </button>
          <button
            onClick={() => setView('grid')}
            className={`px-3 py-1.5 text-xs rounded-lg font-medium transition-colors ${
              view === 'grid' ? 'bg-indigo-600 text-white' : 'bg-slate-700 text-slate-400 hover:text-slate-200'
            }`}
          >
            Grid
          </button>
        </div>
      </div>

      {error && (
        <div className="bg-amber-500/10 border border-amber-500/30 rounded-lg p-3 text-sm text-amber-400">
          Backend unavailable -- showing mock data.
        </div>
      )}

      {view === 'timeline' ? (
        <ExperimentTimeline
          experiments={displayExperiments}
          wsMessages={messages}
          connected={connected}
          loading={loading}
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {displayExperiments.map((exp) => (
            <ExperimentCard
              key={exp.id}
              experiment={exp}
              onClick={() => setSelectedExp(exp.id)}
            />
          ))}
        </div>
      )}

      {selectedExp && (
        <CandidateTable candidates={candidates} loading={false} />
      )}

      {!selectedExp && view === 'grid' && (
        <div className="bg-slate-800 border border-slate-700 rounded-lg p-8 text-center">
          <p className="text-slate-500 text-sm">Select an experiment to view its candidates</p>
        </div>
      )}
    </div>
  );
}
