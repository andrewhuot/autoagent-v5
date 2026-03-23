import { useState, useEffect } from 'react';
import DeploymentPanel from '../components/deployment/DeploymentPanel';
import type { Deployment } from '../types';
import { api } from '../api/client';

export default function DeploymentPage() {
  const [deployments, setDeployments] = useState<Deployment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    api.getDeployments()
      .then((data) => {
        if (!cancelled) setDeployments(data as Deployment[]);
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof Error ? err.message : 'Failed to load');
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => { cancelled = true; };
  }, []);

  const handleDeploy = async (candidateId: string, type: 'canary' | 'full') => {
    try {
      await api.createDeployment({ candidate_id: candidateId, type });
      const data = await api.getDeployments();
      setDeployments(data as Deployment[]);
    } catch {
      // Deployment action failed - would show toast in production
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-100">Deployments</h2>
        <p className="text-sm text-slate-400 mt-1">Deploy, canary, and rollback agent configurations</p>
      </div>

      {error && (
        <div className="bg-amber-500/10 border border-amber-500/30 rounded-lg p-3 text-sm text-amber-400">
          Backend unavailable -- showing mock data.
        </div>
      )}

      <DeploymentPanel
        deployments={deployments}
        loading={loading}
        onDeploy={handleDeploy}
      />
    </div>
  );
}
