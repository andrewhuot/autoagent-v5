import { useState, useMemo } from 'react';
import {
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
  Line,
  ComposedChart,
} from 'recharts';
import type { ParetoEntry } from '../../types';

interface ParetoScatterProps {
  entries: ParetoEntry[];
  loading: boolean;
}

const objectives = ['quality', 'safety', 'latency', 'cost'];

const mockEntries: ParetoEntry[] = Array.from({ length: 40 }, (_, i) => ({
  id: `pe-${i}`,
  candidate_id: `c-${i}`,
  objectives: {
    quality: 0.6 + Math.random() * 0.35,
    safety: 0.7 + Math.random() * 0.28,
    latency: 50 + Math.random() * 450,
    cost: 0.1 + Math.random() * 0.85,
  },
  rank: Math.random() > 0.3 ? 1 : Math.floor(Math.random() * 4) + 1,
  crowding_distance: Math.random() * 2,
  feasible: Math.random() > 0.15,
}));

// Sort pareto front points for the line
function sortParetoFront(points: Array<{ x: number; y: number }>) {
  return [...points].sort((a, b) => a.x - b.x);
}

// Custom tooltip
function CustomTooltip({ active, payload }: { active?: boolean; payload?: Array<{ payload: ParetoEntry & { x: number; y: number } }> }) {
  if (!active || !payload?.[0]) return null;
  const entry = payload[0].payload;
  return (
    <div className="bg-slate-800 border border-slate-600 rounded-lg p-3 shadow-xl text-sm">
      <div className="text-slate-300 font-medium mb-2">Candidate {entry.candidate_id}</div>
      {Object.entries(entry.objectives).map(([key, val]) => (
        <div key={key} className="flex justify-between gap-4 text-xs">
          <span className="text-slate-400">{key}:</span>
          <span className="text-slate-200 font-mono">{typeof val === 'number' ? val.toFixed(3) : val}</span>
        </div>
      ))}
      <div className="mt-2 pt-2 border-t border-slate-700 text-xs">
        <span className={entry.feasible ? 'text-emerald-400' : 'text-red-400'}>
          {entry.feasible ? 'Feasible' : 'Infeasible'}
        </span>
        <span className="text-slate-500 ml-2">Rank {entry.rank}</span>
      </div>
    </div>
  );
}

export default function ParetoScatter({ entries, loading }: ParetoScatterProps) {
  const [xAxis, setXAxis] = useState('quality');
  const [yAxis, setYAxis] = useState('cost');

  const data = entries.length > 0 ? entries : mockEntries;

  const { feasibleData, infeasibleData, paretoFrontLine } = useMemo(() => {
    const feasible = data
      .filter((e) => e.feasible)
      .map((e) => ({ ...e, x: e.objectives[xAxis], y: e.objectives[yAxis] }));
    const infeasible = data
      .filter((e) => !e.feasible)
      .map((e) => ({ ...e, x: e.objectives[xAxis], y: e.objectives[yAxis] }));
    const frontPoints = feasible
      .filter((e) => e.rank === 1)
      .map((e) => ({ x: e.x, y: e.y }));
    return {
      feasibleData: feasible,
      infeasibleData: infeasible,
      paretoFrontLine: sortParetoFront(frontPoints),
    };
  }, [data, xAxis, yAxis]);

  if (loading) {
    return <div className="bg-slate-800 border border-slate-700 rounded-lg p-6 h-96 animate-pulse" />;
  }

  return (
    <div className="bg-slate-800 border border-slate-700 rounded-lg p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-slate-100">Pareto Frontier</h3>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <label className="text-xs text-slate-400">X:</label>
            <select
              value={xAxis}
              onChange={(e) => setXAxis(e.target.value)}
              className="bg-slate-700 border border-slate-600 rounded px-2 py-1 text-xs text-slate-200"
            >
              {objectives.map((o) => (
                <option key={o} value={o}>{o}</option>
              ))}
            </select>
          </div>
          <div className="flex items-center gap-2">
            <label className="text-xs text-slate-400">Y:</label>
            <select
              value={yAxis}
              onChange={(e) => setYAxis(e.target.value)}
              className="bg-slate-700 border border-slate-600 rounded px-2 py-1 text-xs text-slate-200"
            >
              {objectives.map((o) => (
                <option key={o} value={o}>{o}</option>
              ))}
            </select>
          </div>
        </div>
      </div>

      <ResponsiveContainer width="100%" height={400}>
        <ComposedChart margin={{ top: 10, right: 20, bottom: 20, left: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
          <XAxis
            type="number"
            dataKey="x"
            name={xAxis}
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 12 }}
            label={{ value: xAxis, position: 'bottom', fill: '#94a3b8', fontSize: 12 }}
          />
          <YAxis
            type="number"
            dataKey="y"
            name={yAxis}
            stroke="#64748b"
            tick={{ fill: '#94a3b8', fontSize: 12 }}
            label={{ value: yAxis, angle: -90, position: 'left', fill: '#94a3b8', fontSize: 12 }}
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend
            wrapperStyle={{ fontSize: 12, color: '#94a3b8' }}
          />
          <Line
            data={paretoFrontLine}
            type="monotone"
            dataKey="y"
            stroke="#818cf8"
            strokeWidth={2}
            strokeDasharray="6 3"
            dot={false}
            name="Pareto Front"
            legendType="line"
          />
          <Scatter
            data={feasibleData}
            name="Feasible"
            fill="#6366f1"
            fillOpacity={0.8}
            shape="circle"
          />
          <Scatter
            data={infeasibleData}
            name="Infeasible"
            fill="transparent"
            stroke="#ef4444"
            strokeWidth={2}
            shape="circle"
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
