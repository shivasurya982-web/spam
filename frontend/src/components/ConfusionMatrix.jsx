import React from 'react';
import { AlertTriangle } from 'lucide-react';

export default function ConfusionMatrix({ confusionMatrix }) {
  if (!confusionMatrix) return null;

  const {
    true_negatives: tn = 0,
    false_positives: fp = 0,
    false_negatives: fn = 0,
    true_positives: tp = 0,
  } = confusionMatrix;

  return (
    <div className="rounded-2xl border border-slate-800 bg-cyber-card/80 p-5 sm:p-6">
      <h3 className="text-base font-semibold text-white">Confusion Matrix (Held-Out Test Set)</h3>
      <p className="text-xs text-slate-400 mt-1 mb-5">
        Evaluated on unseen emails after stratified 80/20 splitting.
      </p>

      <div className="grid grid-cols-3 gap-2.5 text-center text-xs">
        <div />
        <div className="font-semibold text-slate-300 py-1.5">Predicted Ham</div>
        <div className="font-semibold text-slate-300 py-1.5">Predicted Spam</div>

        <div className="flex items-center justify-end pr-2 font-semibold text-slate-300">
          Actual Ham
        </div>
        <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-4">
          <div className="text-2xl font-bold text-emerald-300 font-mono">{tn}</div>
          <div className="text-[11px] text-emerald-400/90 mt-1">True Negative (TN)</div>
          <div className="text-[10px] text-slate-400 mt-0.5">Legitimate kept safe</div>
        </div>
        <div className="rounded-xl border border-amber-500/40 bg-amber-500/10 p-4">
          <div className="text-2xl font-bold text-amber-300 font-mono">{fp}</div>
          <div className="text-[11px] text-amber-400/90 mt-1">False Positive (FP)</div>
          <div className="text-[10px] text-slate-400 mt-0.5">Ham flagged as Spam</div>
        </div>

        <div className="flex items-center justify-end pr-2 font-semibold text-slate-300">
          Actual Spam
        </div>
        <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-4">
          <div className="text-2xl font-bold text-rose-300 font-mono">{fn}</div>
          <div className="text-[11px] text-rose-400/90 mt-1">False Negative (FN)</div>
          <div className="text-[10px] text-slate-400 mt-0.5">Spam missed</div>
        </div>
        <div className="rounded-xl border border-cyan-500/30 bg-cyan-500/10 p-4">
          <div className="text-2xl font-bold text-cyan-300 font-mono">{tp}</div>
          <div className="text-[11px] text-cyan-400/90 mt-1">True Positive (TP)</div>
          <div className="text-[10px] text-slate-400 mt-0.5">Spam caught</div>
        </div>
      </div>

      <div className="mt-5 rounded-xl border border-amber-500/30 bg-amber-500/10 p-3.5 text-xs text-amber-200/90 flex gap-2.5">
        <AlertTriangle className="h-4 w-4 text-amber-400 shrink-0 mt-0.5" />
        <p>
          <strong>Why False Positives ({fp}) Matter:</strong> Marking a legitimate email as spam
          can hide critical invoices, job interview replies, banking alerts, or password resets.
          High <strong>Ham Recall / Spam Precision</strong> is just as important as catching spam.
        </p>
      </div>
    </div>
  );
}
