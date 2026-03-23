import { useState, useEffect } from 'react';
import AgentTreeView from '../components/tree/AgentTreeView';
import type { AgentTree } from '../types';
import { api } from '../api/client';

export default function TreePage() {
  const [trees, setTrees] = useState<AgentTree[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    api.getTrees()
      .then((data) => {
        if (!cancelled) setTrees(data as AgentTree[]);
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof Error ? err.message : 'Failed to load trees');
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => { cancelled = true; };
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-100">Agent Trees</h2>
        <p className="text-sm text-slate-400 mt-1">Hierarchical agent architecture visualization</p>
      </div>

      {error && (
        <div className="bg-amber-500/10 border border-amber-500/30 rounded-lg p-3 text-sm text-amber-400">
          Backend unavailable -- showing mock data.
        </div>
      )}

      <AgentTreeView trees={trees} loading={loading} />
    </div>
  );
}
