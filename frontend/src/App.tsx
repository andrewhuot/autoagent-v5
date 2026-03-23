import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import DashboardPage from './pages/DashboardPage';
import TreePage from './pages/TreePage';
import ExperimentsPage from './pages/ExperimentsPage';
import ParetoPage from './pages/ParetoPage';
import DeploymentPage from './pages/DeploymentPage';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/trees" element={<TreePage />} />
          <Route path="/experiments" element={<ExperimentsPage />} />
          <Route path="/pareto" element={<ParetoPage />} />
          <Route path="/deployments" element={<DeploymentPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
