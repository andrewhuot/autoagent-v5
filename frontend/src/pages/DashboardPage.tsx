import { useState, useEffect } from 'react';
import StatsOverview from '../components/dashboard/StatsOverview';
import MorningBriefing from '../components/dashboard/MorningBriefing';
import type { DashboardBriefing, SystemStats } from '../types';
import { api } from '../api/client';

export default function DashboardPage() {
  const [briefing, setBriefing] = useState<DashboardBriefing | null>(null);
  const [stats, setStats] = useState<SystemStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const [b, s] = await Promise.allSettled([
          api.getBriefing(),
          api.getStats(),
        ]);
        if (cancelled) return;
        if (b.status === 'fulfilled') setBriefing(b.value as DashboardBriefing);
        if (s.status === 'fulfilled') setStats(s.value as SystemStats);
      } catch (err) {
        if (!cancelled) setError(err instanceof Error ? err.message : 'Failed to load dashboard');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();
    return () => { cancelled = true; };
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-100">Dashboard</h2>
        <p className="text-sm text-slate-400 mt-1">Morning briefing and system overview</p>
      </div>

      {error && (
        <div className="bg-amber-500/10 border border-amber-500/30 rounded-lg p-3 text-sm text-amber-400">
          Backend unavailable -- showing mock data. {error}
        </div>
      )}

      <StatsOverview stats={stats} loading={loading} />
      <MorningBriefing briefing={briefing} loading={loading} />
    </div>
  );
}
