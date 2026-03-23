import { useState } from 'react';
import type { AgentNode, AgentTree } from '../../types';

interface AgentTreeViewProps {
  trees: AgentTree[];
  loading: boolean;
}

const mockTree: AgentTree = {
  id: 'tree-001',
  name: 'Production Pipeline v3',
  description: 'Main agent orchestration tree',
  version: 3,
  created_at: '2026-03-20T10:00:00Z',
  updated_at: '2026-03-23T08:00:00Z',
  root: {
    id: 'n-1',
    name: 'Orchestrator',
    type: 'orchestrator',
    status: 'active',
    parent_id: null,
    config: {},
    metrics: { requests_handled: 15420, avg_latency_ms: 245, error_rate: 0.012 },
    children: [
      {
        id: 'n-2',
        name: 'Query Router',
        type: 'router',
        status: 'active',
        parent_id: 'n-1',
        config: {},
        metrics: { requests_handled: 15420, avg_latency_ms: 12, error_rate: 0.001 },
        children: [
          {
            id: 'n-3',
            name: 'NLP Specialist',
            type: 'specialist',
            status: 'active',
            parent_id: 'n-2',
            config: {},
            metrics: { requests_handled: 8230, avg_latency_ms: 180, error_rate: 0.008 },
            children: [],
          },
          {
            id: 'n-4',
            name: 'Code Specialist',
            type: 'specialist',
            status: 'active',
            parent_id: 'n-2',
            config: {},
            metrics: { requests_handled: 5100, avg_latency_ms: 320, error_rate: 0.015 },
            children: [],
          },
          {
            id: 'n-5',
            name: 'Math Specialist',
            type: 'specialist',
            status: 'idle',
            parent_id: 'n-2',
            config: {},
            metrics: { requests_handled: 2090, avg_latency_ms: 410, error_rate: 0.022 },
            children: [],
          },
        ],
      },
      {
        id: 'n-6',
        name: 'Safety Guard',
        type: 'specialist',
        status: 'active',
        parent_id: 'n-1',
        config: {},
        metrics: { requests_handled: 15420, avg_latency_ms: 35, error_rate: 0.0 },
        children: [],
      },
    ],
  },
};

const typeColors: Record<string, { bg: string; border: string; text: string }> = {
  orchestrator: { bg: 'bg-indigo-500/20', border: 'border-indigo-500/50', text: 'text-indigo-400' },
  specialist: { bg: 'bg-emerald-500/20', border: 'border-emerald-500/50', text: 'text-emerald-400' },
  router: { bg: 'bg-amber-500/20', border: 'border-amber-500/50', text: 'text-amber-400' },
};

const statusColors: Record<string, string> = {
  active: 'bg-emerald-500',
  idle: 'bg-slate-500',
  error: 'bg-red-500',
  disabled: 'bg-slate-700',
};

function TreeNode({ node, selectedId, onSelect, depth = 0 }: {
  node: AgentNode;
  selectedId: string | null;
  onSelect: (node: AgentNode) => void;
  depth?: number;
}) {
  const colors = typeColors[node.type] ?? typeColors.specialist;
  const isSelected = selectedId === node.id;

  return (
    <div className="flex flex-col items-center">
      <button
        onClick={() => onSelect(node)}
        className={`relative px-4 py-3 rounded-lg border transition-all duration-150 min-w-[140px] ${colors.bg} ${colors.border} ${
          isSelected ? 'ring-2 ring-indigo-400 shadow-lg shadow-indigo-500/20' : 'hover:shadow-md'
        }`}
      >
        <div className="flex items-center gap-2 justify-center">
          <span className={`w-2 h-2 rounded-full ${statusColors[node.status]}`} />
          <span className="text-sm font-medium text-slate-100">{node.name}</span>
        </div>
        <div className={`text-xs mt-1 ${colors.text}`}>{node.type}</div>
      </button>

      {node.children.length > 0 && (
        <>
          <div className="w-px h-6 bg-slate-600" />
          <div className="flex items-start gap-4 relative">
            {node.children.length > 1 && (
              <div
                className="absolute top-0 h-px bg-slate-600"
                style={{
                  left: `calc(50% - ${(node.children.length - 1) * 50}% + 70px)`,
                  right: `calc(50% - ${(node.children.length - 1) * 50}% + 70px)`,
                }}
              />
            )}
            {node.children.map((child) => (
              <div key={child.id} className="flex flex-col items-center">
                <div className="w-px h-6 bg-slate-600" />
                <TreeNode node={child} selectedId={selectedId} onSelect={onSelect} depth={depth + 1} />
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

function NodeDetails({ node }: { node: AgentNode }) {
  const colors = typeColors[node.type] ?? typeColors.specialist;
  return (
    <div className="bg-slate-800 border border-slate-700 rounded-lg p-5">
      <div className="flex items-center gap-3 mb-4">
        <span className={`w-3 h-3 rounded-full ${statusColors[node.status]}`} />
        <h3 className="text-lg font-semibold text-slate-100">{node.name}</h3>
        <span className={`text-xs px-2 py-0.5 rounded-full ${colors.bg} ${colors.text}`}>{node.type}</span>
      </div>
      {node.metrics && (
        <div className="grid grid-cols-3 gap-4">
          <div>
            <div className="text-xs text-slate-500">Requests</div>
            <div className="text-sm font-mono text-slate-200">{node.metrics.requests_handled?.toLocaleString()}</div>
          </div>
          <div>
            <div className="text-xs text-slate-500">Avg Latency</div>
            <div className="text-sm font-mono text-slate-200">{node.metrics.avg_latency_ms}ms</div>
          </div>
          <div>
            <div className="text-xs text-slate-500">Error Rate</div>
            <div className="text-sm font-mono text-slate-200">{((node.metrics.error_rate ?? 0) * 100).toFixed(2)}%</div>
          </div>
        </div>
      )}
      <div className="mt-4 text-xs text-slate-500">
        Node ID: <span className="font-mono text-slate-400">{node.id}</span>
      </div>
    </div>
  );
}

export default function AgentTreeView({ trees, loading }: AgentTreeViewProps) {
  const [selectedNode, setSelectedNode] = useState<AgentNode | null>(null);

  if (loading) {
    return <div className="bg-slate-800 border border-slate-700 rounded-lg p-8 h-96 animate-pulse" />;
  }

  const tree = trees.length > 0 ? trees[0] : mockTree;

  return (
    <div className="space-y-6">
      <div className="bg-slate-800 border border-slate-700 rounded-lg p-6 overflow-x-auto">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className="text-lg font-semibold text-slate-100">{tree.name}</h3>
            <p className="text-sm text-slate-400">{tree.description} -- v{tree.version}</p>
          </div>
        </div>
        <div className="flex justify-center py-4 min-w-[600px]">
          <TreeNode node={tree.root} selectedId={selectedNode?.id ?? null} onSelect={setSelectedNode} />
        </div>
      </div>

      {selectedNode && <NodeDetails node={selectedNode} />}
    </div>
  );
}
