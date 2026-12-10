import React from 'react';

export default function MetricCard({ title, value, subtitle, accent = 'cyan', icon: Icon }) {
  const accentStyles = {
    cyan: 'border-cyan-500/30 text-cyan-400 bg-cyan-500/10',
    emerald: 'border-emerald-500/30 text-emerald-400 bg-emerald-500/10',
    amber: 'border-amber-500/30 text-amber-400 bg-amber-500/10',
    rose: 'border-rose-500/30 text-rose-400 bg-rose-500/10',
    purple: 'border-purple-500/30 text-purple-400 bg-purple-500/10',
  };

  return (
    <div className="rounded-2xl border border-slate-800 bg-cyber-card/80 p-5 shadow-lg hover:border-slate-700 transition-colors">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-medium uppercase tracking-wider text-slate-400">{title}</p>
          <p className="mt-2 text-2xl sm:text-3xl font-bold text-white font-mono">{value}</p>
        </div>
        {Icon && (
          <div className={`rounded-xl border p-2.5 ${accentStyles[accent] || accentStyles.cyan}`}>
            <Icon className="h-5 w-5" />
          </div>
        )}
      </div>
      {subtitle && <p className="mt-2 text-xs text-slate-400">{subtitle}</p>}
    </div>
  );
}
