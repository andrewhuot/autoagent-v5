import { LineChart, Line, ResponsiveContainer } from 'recharts';
import type { SystemStats } from '../../types';

interface StatCardProps {
  label: string;
  value: string;
  change?: string;
  changeType?: 'positive' | 'negative' | 'neutral';
  sparklineData: Array<{ value: number }>;
  color: string;
}

function StatCard({ label, value, change, changeType = 'neutral', sparklineData, color }: StatCardProps) {
  const changeColor = changeType === 'positive' ? 'text-emerald-400' : changeType === 'negative' ? 'text-red-400' : 'text-slate-400';
  return (
    <div className="bg-slate-800 border border-slate-700 rounded-lg p-5 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <span className="text-sm text-slate-400">{label}</span>
        {change && <span className={`text-xs font-medium ${changeColor}`}>{change}</span>}
      </div>
      <div className="text-2xl font-bold text-slate-100">{value}</div>
      <div className="h-10">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={sparklineData}>
            <Line type="monotone" dataKey="value" stroke={color} strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

interface StatsOverviewProps {
  stats: SystemStats | null;
  loading: boolean;
}

const mockSparkline = (base: number, count: number) =>
  Array.from({ length: count }, (_, i) => ({ value: base + Math.sin(i * 0.5) * base * 0.1 + Math.random() * base * 0.05 }));

export default function StatsOverview({ stats, loading }: StatsOverviewProps) {
  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="bg-slate-800 border border-slate-700 rounded-lg p-5 h-32 animate-pulse" />
        ))}
      </div>
    );
  }

  const hvData = stats?.hypervolume_trend?.map((d) => ({ value: d.value })) ?? mockSparkline(0.85, 20);
  const throughputData = stats?.experiment_throughput?.map((d) => ({ value: d.value })) ?? mockSparkline(12, 20);
  const safetyData = stats?.safety_scores?.map((d) => ({ value: d.value })) ?? mockSparkline(0.95, 20);
  const costData = stats?.cost_efficiency?.map((d) => ({ value: d.value })) ?? mockSparkline(0.72, 20);

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <StatCard
        label="Hypervolume"
        value={stats ? `${stats.hypervolume_trend[stats.hypervolume_trend.length - 1]?.value.toFixed(3) ?? '---'}` : '0.847'}
        change="+2.3%"
        changeType="positive"
        sparklineData={hvData}
        color="#6366f1"
      />
      <StatCard
        label="Experiment Throughput"
        value={stats ? `${stats.experiment_throughput[stats.experiment_throughput.length - 1]?.value ?? 0}/day` : '12/day'}
        change="+5"
        changeType="positive"
        sparklineData={throughputData}
        color="#10b981"
      />
      <StatCard
        label="Safety Score"
        value={stats ? `${(stats.safety_scores[stats.safety_scores.length - 1]?.value * 100).toFixed(1)}%` : '96.2%'}
        change="-0.1%"
        changeType="negative"
        sparklineData={safetyData}
        color="#f59e0b"
      />
      <StatCard
        label="Cost Efficiency"
        value={stats ? `${(stats.cost_efficiency[stats.cost_efficiency.length - 1]?.value * 100).toFixed(1)}%` : '72.4%'}
        change="+1.8%"
        changeType="positive"
        sparklineData={costData}
        color="#8b5cf6"
      />
    </div>
  );
}
