import { useState, useMemo } from 'react';
import {
  RadarChart,
  Radar,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  Legend,
  Tooltip,
} from 'recharts';
import type { ParetoEntry } from '../../types';

interface TradeoffPlotProps {
  entries: ParetoEntry[];
  loading: boolean;
}

const radarColors = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4'];

const mockEntries: ParetoEntry[] = [
  { id: 'p1', candidate_id: 'C-001', objectives: { quality: 0.92, safety: 0.98, latency: 0.7, cost: 0.6 }, rank: 1, crowding_distance: 1.2, feasible: true },
  { id: 'p2', candidate_id: 'C-002', objectives: { quality: 0.85, safety: 0.95, latency: 0.9, cost: 0.8 }, rank: 1, crowding_distance: 0.9, feasible: true },
  { id: 'p3', candidate_id: 'C-003', objectives: { quality: 0.88, safety: 0.92, latency: 0.85, cost: 0.45 }, rank: 1, crowding_distance: 1.1, feasible: true },
  { id: 'p4', candidate_id: 'C-004', objectives: { quality: 0.78, safety: 0.99, latency: 0.6, cost: 0.9 }, rank: 2, crowding_distance: 0.7, feasible: true },
];

export default function TradeoffPlot({ entries, loading }: TradeoffPlotProps) {
  const data = entries.length > 0 ? entries.filter((e) => e.rank <= 2) : mockEntries;
  const [selected, setSelected] = useState<Set<string>>(new Set(data.slice(0, 3).map((e) => e.candidate_id)));

  const objectives = useMemo(() => {
    if (data.length === 0) return [];
    return Object.keys(data[0].objectives);
  }, [data]);

  const radarData = useMemo(() => {
    return objectives.map((obj) => {
      const point: Record<string, unknown> = { objective: obj };
      data
        .filter((e) => selected.has(e.candidate_id))
        .forEach((e) => {
          // Normalize: for latency/cost, lower is better so invert
          let val = e.objectives[obj];
          if (obj === 'latency' || obj === 'cost') {
            val = 1 - Math.min(val, 1);
          }
          point[e.candidate_id] = Number((val * 100).toFixed(1));
        });
      return point;
    });
  }, [objectives, data, selected]);

  const selectedEntries = data.filter((e) => selected.has(e.candidate_id));

  if (loading) {
    return <div className="bg-slate-800 border border-slate-700 rounded-lg p-6 h-96 animate-pulse" />;
  }

  return (
    <div className="bg-slate-800 border border-slate-700 rounded-lg p-5">
      <h3 className="text-lg font-semibold text-slate-100 mb-4">Objective Tradeoffs</h3>

      <div className="flex flex-wrap gap-2 mb-4">
        {data.map((entry) => {
          const isSelected = selected.has(entry.candidate_id);
          return (
            <button
              key={entry.candidate_id}
              onClick={() => {
                const next = new Set(selected);
                if (isSelected) next.delete(entry.candidate_id);
                else next.add(entry.candidate_id);
                setSelected(next);
              }}
              className={`text-xs px-3 py-1.5 rounded-full border transition-colors ${
                isSelected
                  ? 'bg-indigo-500/20 border-indigo-500/50 text-indigo-300'
                  : 'bg-slate-700 border-slate-600 text-slate-400 hover:text-slate-300'
              }`}
            >
              {entry.candidate_id}
            </button>
          );
        })}
      </div>

      <ResponsiveContainer width="100%" height={380}>
        <RadarChart data={radarData}>
          <PolarGrid stroke="#334155" />
          <PolarAngleAxis dataKey="objective" tick={{ fill: '#94a3b8', fontSize: 12 }} />
          <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fill: '#64748b', fontSize: 10 }} />
          <Tooltip
            contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', borderRadius: 8, fontSize: 12 }}
            labelStyle={{ color: '#e2e8f0' }}
          />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          {selectedEntries.map((entry, i) => (
            <Radar
              key={entry.candidate_id}
              name={entry.candidate_id}
              dataKey={entry.candidate_id}
              stroke={radarColors[i % radarColors.length]}
              fill={radarColors[i % radarColors.length]}
              fillOpacity={0.15}
              strokeWidth={2}
            />
          ))}
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
