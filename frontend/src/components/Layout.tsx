import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';

export default function Layout() {
  return (
    <div className="flex min-h-screen bg-slate-900">
      <Sidebar />
      <div className="flex-1 flex flex-col">
        <header className="h-14 bg-slate-800/50 border-b border-slate-700 flex items-center px-6 backdrop-blur-sm">
          <div className="flex-1" />
          <div className="flex items-center gap-4">
            <span className="text-xs text-slate-500 font-mono">v5.0.0</span>
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center text-white text-xs font-bold">
              O
            </div>
          </div>
        </header>
        <main className="flex-1 p-6 overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
