import React from 'react';
import { Link } from 'react-router-dom';

export default function Navbar({ apiStatus }) {
  return (
    <header className="sticky top-0 z-40 border-b border-red-950/70 bg-[#040203]/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3.5 sm:px-6">
        <Link to="/" className="flex items-center gap-3 group">
          <img
            src="/logo.svg"
            alt="Spam Detector Logo"
            className="h-10 w-10 drop-shadow-[0_0_10px_rgba(220,38,38,0.5)] transition-transform group-hover:scale-105"
          />
          <div>
            <span className="font-display text-base sm:text-lg font-extrabold tracking-wider text-white">
              SPAM <span className="text-red-500 spam-title-3d">DETECTOR</span>
            </span>
          </div>
        </Link>

        <div
          className={`flex items-center gap-2 rounded-full px-3.5 py-1 font-mono text-xs uppercase tracking-wider border ${
            apiStatus === 'healthy'
              ? 'border-emerald-500/40 bg-emerald-950/40 text-emerald-300 shadow-[0_0_15px_-4px_rgba(16,185,129,0.45)]'
              : apiStatus === 'checking'
              ? 'border-red-900/50 bg-red-950/40 text-stone-300'
              : 'border-red-500/50 bg-red-950/60 text-red-300 shadow-[0_0_15px_-4px_rgba(239,68,68,0.5)]'
          }`}
        >
          <span
            className={`h-2 w-2 rounded-full ${
              apiStatus === 'healthy'
                ? 'bg-emerald-400 animate-pulse'
                : apiStatus === 'checking'
                ? 'bg-stone-400'
                : 'bg-red-500 animate-pulse'
            }`}
          />
          {apiStatus === 'healthy'
            ? 'Ready'
            : apiStatus === 'checking'
            ? 'Connecting'
            : 'Offline'}
        </div>
      </div>
    </header>
  );
}
