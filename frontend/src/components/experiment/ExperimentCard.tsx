import type { Experiment } from '../../types';

interface ExperimentCardProps {
  experiment: Experiment;
  onClick?: () => void;
}

const statusStyles: Record<string, { bg: string; text: string; dot: string }> = {
  pending: { bg: 'bg-slate-500/20', text: 'text-slate-400', dot: 'bg-slate-400' },
  running: { bg: 'bg-indigo-500/20', text: 'text-indigo-400', dot: 'bg-indigo-400 animate-pulse' },
  completed: { bg: 'bg-emerald-500/20', text: 'text-emerald-400', dot: 'bg-emerald-400' },
  failed: { bg: 'bg-red-500/20', text: 'text-red-400', dot: 'bg-red-400' },
  cancelled: { bg: 'bg-amber-500/20', text: 'text-amber-400', dot: 'bg-amber-400' },
};

export default function ExperimentCard({ experiment, onClick }: ExperimentCardProps) {
  const style = statusStyles[experiment.status] ?? statusStyles.pending;

  return (
    <button
      onClick={onClick}
      className="w-full text-left bg-slate-800 border border-slate-700 rounded-lg p-4 hover:border-slate-600 transition-colors"
    >
      <div className="flex items-center justify-between mb-3">
        <h4 className="text-sm font-medium text-slate-100">{experiment.name}</h4>
        <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium ${style.bg} ${style.text}`}>
          <span className={`w-1.5 h-1.5 rounded-full ${style.dot}`} />
          {experiment.status}
        </span>
      </div>

      <div className="grid grid-cols-3 gap-3 text-xs">
        <div>
          <span className="text-slate-500">Operator</span>
          <div className="text-slate-300 font-mono mt-0.5">{experiment.operator}</div>
        </div>
        <div>
          <span className="text-slate-500">Candidates</span>
          <div className="text-slate-300 font-mono mt-0.5">{experiment.candidates_count}</div>
        </div>
        <div>
          <span className="text-slate-500">Hypervolume</span>
          <div className="text-slate-300 font-mono mt-0.5">{experiment.best_hypervolume.toFixed(3)}</div>
        </div>
      </div>

      {experiment.status === 'running' && (
        <div className="mt-3">
          <div className="flex items-center justify-between text-xs mb-1">
            <span className="text-slate-500">Progress</span>
            <span className="text-indigo-400 font-mono">{Math.round(experiment.progress * 100)}%</span>
          </div>
          <div className="w-full bg-slate-700 rounded-full h-1.5">
            <div
              className="bg-indigo-500 h-1.5 rounded-full transition-all duration-500"
              style={{ width: `${experiment.progress * 100}%` }}
            />
          </div>
        </div>
      )}
    </button>
  );
}
