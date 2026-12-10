import React from 'react';
import { ShieldAlert, ShieldCheck, Info } from 'lucide-react';

export default function PredictionResult({ result }) {
  if (!result) {
    return (
      <div className="rounded-2xl border border-dashed border-red-900/50 bg-[#120609]/60 backdrop-blur-md p-8 text-center flex flex-col items-center justify-center min-h-[380px] spam-card-glow">
        <div className="h-14 w-14 rounded-2xl bg-red-950/60 border border-red-800/60 flex items-center justify-center mb-4 text-red-400 shadow-[0_0_25px_-5px_rgba(220,38,38,0.5)]">
          <ShieldAlert className="h-7 w-7" />
        </div>
        <h3 className="font-display text-base font-bold uppercase tracking-wider text-white">
          Ready to Check
        </h3>
        <p className="text-sm text-stone-400 max-w-xs mt-2 leading-relaxed">
          Paste your email on the left and click{' '}
          <span className="text-red-400 font-semibold">Check Email</span> to see if it is Spam or Safe and why.
        </p>
      </div>
    );
  }

  const isSpam = result.is_spam;
  const spamPct = ((result.probabilities?.spam ?? 0) * 100).toFixed(1);
  const hamPct = ((result.probabilities?.ham ?? 0) * 100).toFixed(1);
  const confidencePct = ((result.confidence ?? 0) * 100).toFixed(1);

  const rawWords = isSpam
    ? result.indicators?.spam_indicators || []
    : result.indicators?.ham_indicators || [];

  // Deduplicate display labels so the reason tags stay clean and readable
  const reasonWords = Array.from(new Set(rawWords.map((item) => item.term))).slice(0, 6);

  return (
    <div
      className={`rounded-2xl border p-5 sm:p-6 space-y-5 animate-fade-in backdrop-blur-md ${
        isSpam
          ? 'border-red-500/60 bg-gradient-to-br from-red-950/80 via-[#120609] to-[#040203] shadow-[0_0_45px_-10px_rgba(239,68,68,0.5)]'
          : 'border-emerald-500/45 bg-gradient-to-br from-emerald-950/40 via-[#120609] to-[#040203] shadow-[0_0_40px_-12px_rgba(16,185,129,0.35)]'
      }`}
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div
            className={`flex h-12 w-12 items-center justify-center rounded-xl border ${
              isSpam
                ? 'border-red-500/60 bg-red-600/20 text-red-400 shadow-[0_0_20px_-4px_rgba(239,68,68,0.6)]'
                : 'border-emerald-500/50 bg-emerald-500/15 text-emerald-400'
            }`}
          >
            {isSpam ? <ShieldAlert className="h-6 w-6" /> : <ShieldCheck className="h-6 w-6" />}
          </div>
          <div>
            <span className="font-mono text-[11px] uppercase tracking-widest text-stone-400">
              Result
            </span>
            <h3
              className={`font-display text-xl sm:text-2xl font-extrabold uppercase tracking-wide ${
                isSpam ? 'text-red-400 spam-title-3d' : 'text-emerald-300'
              }`}
            >
              {isSpam ? 'Spam' : 'Not Spam (Safe)'}
            </h3>
          </div>
        </div>

        <div className="text-right">
          <span className="font-mono text-[11px] uppercase tracking-widest text-stone-400 block">
            Confidence
          </span>
          <span className="font-mono text-2xl font-bold text-white">{confidencePct}%</span>
        </div>
      </div>

      <div className="space-y-3">
        <div>
          <div className="flex justify-between font-mono text-xs mb-1">
            <span className="text-red-300">SPAM LIKELIHOOD</span>
            <span className="text-stone-100">{spamPct}%</span>
          </div>
          <div className="h-2.5 w-full rounded-full bg-black/70 border border-red-950/60 overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-red-700 via-red-500 to-rose-400 transition-all duration-500"
              style={{ width: `${Math.min(100, Number(spamPct))}%` }}
            />
          </div>
        </div>

        <div>
          <div className="flex justify-between font-mono text-xs mb-1">
            <span className="text-emerald-300">SAFE EMAIL</span>
            <span className="text-stone-100">{hamPct}%</span>
          </div>
          <div className="h-2.5 w-full rounded-full bg-black/70 border border-emerald-950/60 overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-emerald-600 to-emerald-400 transition-all duration-500"
              style={{ width: `${Math.min(100, Number(hamPct))}%` }}
            />
          </div>
        </div>
      </div>

      <div className="rounded-xl border border-red-950/80 bg-black/50 p-3.5 text-sm leading-relaxed text-stone-200 flex gap-2.5">
        <Info className="h-4 w-4 text-red-400 shrink-0 mt-1" />
        <p>{result.explanation}</p>
      </div>

      {reasonWords.length > 0 && (
        <div>
          <p className="font-mono text-xs uppercase tracking-wider text-stone-400 mb-2">
            Words That Triggered This Result
          </p>
          <div className="flex flex-wrap gap-1.5">
            {reasonWords.map((word, idx) => (
              <span
                key={`${word}-${idx}`}
                className={`rounded-lg border px-2.5 py-1 font-mono text-xs ${
                  isSpam
                    ? 'border-red-500/40 bg-red-950/60 text-red-200'
                    : 'border-emerald-500/35 bg-emerald-950/40 text-emerald-200'
                }`}
              >
                {word}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
