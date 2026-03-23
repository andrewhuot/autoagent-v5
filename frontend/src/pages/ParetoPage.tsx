import { useState, useEffect } from 'react';
import ParetoScatter from '../components/pareto/ParetoScatter';
import TradeoffPlot from '../components/pareto/TradeoffPlot';
import type { ParetoEntry } from '../types';
import { api } from '../api/client';

export default function ParetoPage() {
  const [entries, setEntries] = useState<ParetoEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    api.getParetoFrontier('latest')
      .then((data) => {
        if (!cancelled) {
          const d = data as { entries?: ParetoEntry[] };
          setEntries(d.entries ?? []);
        }
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof Error ? err.message : 'Failed to load');
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => { cancelled = true; };
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-100">Pareto Archive</h2>
        <p className="text-sm text-slate-400 mt-1">Multi-objective optimization frontier analysis</p>
      </div>

      {error && (
        <div className="bg-amber-500/10 border border-amber-500/30 rounded-lg p-3 text-sm text-amber-400">
          Backend unavailable -- showing mock data.
        </div>
      )}

      <ParetoScatter entries={entries} loading={loading} />
      <TradeoffPlot entries={entries} loading={loading} />
    </div>
  );
}
