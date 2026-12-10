import React, { useEffect, useState } from 'react';
import {
  Activity,
  CheckCircle2,
  Target,
  ShieldAlert,
  Database,
  Loader2,
  AlertTriangle,
  Cpu,
} from 'lucide-react';
import { fetchMetrics } from '../services/predictionService';
import MetricCard from '../components/MetricCard';
import ConfusionMatrix from '../components/ConfusionMatrix';

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    fetchMetrics()
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err) => {
        if (active) setError(err.message || 'Unable to load evaluation metrics.');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-20 flex flex-col items-center justify-center text-slate-400">
        <Loader2 className="h-8 w-8 animate-spin text-cyan-400 mb-3" />
        <p className="text-sm">Loading live evaluation telemetry from backend...</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16">
        <div className="rounded-2xl border border-rose-500/40 bg-rose-500/10 p-6 text-rose-200 flex items-start gap-3">
          <AlertTriangle className="h-5 w-5 text-rose-400 shrink-0 mt-0.5" />
          <div>
            <h2 className="font-semibold">Metrics Unavailable</h2>
            <p className="text-sm text-rose-200/80 mt-1">{error}</p>
          </div>
        </div>
      </div>
    );
  }

  const { metrics, dataset, selected_model: selectedModel, model_comparison: comparisons = [], preprocessing_comparison: prepComparisons = [] } = data;

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8 space-y-8 animate-fade-in">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-cyan-400 mb-2">
            <Activity className="h-4 w-4" />
            Verified Test-Set Telemetry
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white">Model Performance Dashboard</h1>
          <p className="mt-1 text-sm text-slate-400">
            Selected Production Model: <span className="text-cyan-300 font-medium">{selectedModel?.name}</span>{' '}
            (alpha={selectedModel?.alpha}, vocab={selectedModel?.vocabulary_size?.toLocaleString()} features)
          </p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-cyber-card px-4 py-2 text-xs text-slate-300">
          Split: <strong className="text-white">{dataset?.split_ratio}</strong> ·{' '}
          Test Samples: <strong className="text-white">{dataset?.test_size?.toLocaleString()}</strong>
        </div>
      </div>

      {/* Top Metric Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <MetricCard
          title="Overall Accuracy"
          value={`${(metrics.accuracy * 100).toFixed(2)}%`}
          subtitle={`ROC-AUC: ${metrics.roc_auc ?? 'N/A'}`}
          accent="cyan"
          icon={CheckCircle2}
        />
        <MetricCard
          title="Spam Precision"
          value={`${(metrics.precision_spam * 100).toFixed(2)}%`}
          subtitle="Of predicted spam, % actually spam"
          accent="purple"
          icon={Target}
        />
        <MetricCard
          title="Spam Recall"
          value={`${(metrics.recall_spam * 100).toFixed(2)}%`}
          subtitle="Of actual spam, % caught by filter"
          accent="emerald"
          icon={ShieldAlert}
        />
        <MetricCard
          title="Spam F1-Score"
          value={`${(metrics.f1_spam * 100).toFixed(2)}%`}
          subtitle={`False Positive Rate: ${(metrics.false_positive_rate * 100).toFixed(2)}%`}
          accent="amber"
          icon={Cpu}
        />
      </div>

      {/* Confusion Matrix + Dataset Breakdown */}
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="lg:col-span-6">
          <ConfusionMatrix confusionMatrix={metrics.confusion_matrix} />
        </div>

        <div className="lg:col-span-6 rounded-2xl border border-slate-800 bg-cyber-card/80 p-5 sm:p-6 flex flex-col justify-between">
          <div>
            <h3 className="text-base font-semibold text-white flex items-center gap-2">
              <Database className="h-4 w-4 text-cyan-400" />
              Dataset Class Distribution ({dataset?.name})
            </h3>
            <p className="text-xs text-slate-400 mt-1">
              {dataset?.total_clean_emails?.toLocaleString()} deduplicated real emails ({dataset?.train_size?.toLocaleString()} train /{' '}
              {dataset?.test_size?.toLocaleString()} test)
            </p>

            <div className="mt-5 space-y-4">
              <div>
                <div className="flex justify-between text-xs mb-1.5">
                  <span className="text-emerald-300 font-medium">
                    Legitimate Ham ({dataset?.ham_count?.toLocaleString()})
                  </span>
                  <span className="font-mono text-slate-300">{dataset?.ham_percentage}%</span>
                </div>
                <div className="h-3 w-full rounded-full bg-slate-800 overflow-hidden">
                  <div
                    className="h-full rounded-full bg-emerald-500"
                    style={{ width: `${dataset?.ham_percentage || 0}%` }}
                  />
                </div>
              </div>

              <div>
                <div className="flex justify-between text-xs mb-1.5">
                  <span className="text-rose-300 font-medium">
                    Spam ({dataset?.spam_count?.toLocaleString()})
                  </span>
                  <span className="font-mono text-slate-300">{dataset?.spam_percentage}%</span>
                </div>
                <div className="h-3 w-full rounded-full bg-slate-800 overflow-hidden">
                  <div
                    className="h-full rounded-full bg-rose-500"
                    style={{ width: `${dataset?.spam_percentage || 0}%` }}
                  />
                </div>
              </div>
            </div>
          </div>

          <div className="mt-6">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2.5">
              Corpus Sub-Archive Breakdown
            </p>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 text-xs">
              {Object.entries(dataset?.category_breakdown || {}).map(([cat, count]) => (
                <div
                  key={cat}
                  className="rounded-lg border border-slate-800 bg-cyber-bg/70 px-3 py-2 flex items-center justify-between"
                >
                  <span className="font-mono text-slate-300">{cat}</span>
                  <span className="font-mono font-semibold text-white">{count}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Model Comparison Chart & Table */}
      <div className="rounded-2xl border border-slate-800 bg-cyber-card/80 p-5 sm:p-6">
        <h3 className="text-base font-semibold text-white">Model Comparison (Same Stratified Test Split)</h3>
        <p className="text-xs text-slate-400 mt-1 mb-5">
          Benchmarking Multinomial Naive Bayes (TF-IDF &amp; Bag-of-Words), Logistic Regression, and Linear SVM.
        </p>

        {/* Visual Bar Comparison */}
        <div className="space-y-4 mb-6">
          {comparisons.map((model) => (
            <div key={model.key} className="rounded-xl border border-slate-800/90 bg-cyber-bg/60 p-4">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                <span className="text-sm font-semibold text-white">
                  {model.name}
                  {model.key === selectedModel?.key && (
                    <span className="ml-2 rounded-full bg-cyan-500/15 border border-cyan-500/30 px-2 py-0.5 text-[10px] font-medium text-cyan-300">
                      Active Model
                    </span>
                  )}
                </span>
                <span className="text-xs font-mono text-slate-400">
                  Train time: {model.train_time_sec}s · FP: {model.false_positives} · FN: {model.false_negatives}
                </span>
              </div>

              <div className="grid gap-2 sm:grid-cols-4 text-xs">
                {[
                  { label: 'Accuracy', val: model.accuracy, color: 'bg-cyan-400' },
                  { label: 'Precision', val: model.precision_spam, color: 'bg-purple-400' },
                  { label: 'Recall', val: model.recall_spam, color: 'bg-amber-400' },
                  { label: 'F1-Score', val: model.f1_spam, color: 'bg-emerald-400' },
                ].map((metric) => (
                  <div key={metric.label}>
                    <div className="flex justify-between text-[11px] text-slate-400 mb-1">
                      <span>{metric.label}</span>
                      <span className="font-mono text-slate-200">{(metric.val * 100).toFixed(2)}%</span>
                    </div>
                    <div className="h-2 w-full rounded-full bg-slate-800 overflow-hidden">
                      <div
                        className={`h-full rounded-full ${metric.color}`}
                        style={{ width: `${(metric.val * 100).toFixed(1)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Classification Report & Preprocessing Comparison */}
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="lg:col-span-6 rounded-2xl border border-slate-800 bg-cyber-card/80 p-5 sm:p-6 overflow-x-auto">
          <h3 className="text-base font-semibold text-white mb-1">Classification Report</h3>
          <p className="text-xs text-slate-400 mb-4">Per-class precision, recall, F1-score, and support.</p>
          <table className="w-full text-left text-xs font-mono">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400">
                <th className="py-2 pr-3">Class</th>
                <th className="py-2 px-3">Precision</th>
                <th className="py-2 px-3">Recall</th>
                <th className="py-2 px-3">F1-Score</th>
                <th className="py-2 pl-3 text-right">Support</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70 text-slate-200">
              {['Ham', 'Spam', 'macro avg', 'weighted avg'].map((rowKey) => {
                const row = metrics.classification_report?.[rowKey];
                if (!row) return null;
                return (
                  <tr key={rowKey}>
                    <td className="py-2.5 pr-3 font-semibold text-cyan-300">{rowKey}</td>
                    <td className="py-2.5 px-3">{(row.precision * 100).toFixed(2)}%</td>
                    <td className="py-2.5 px-3">{(row.recall * 100).toFixed(2)}%</td>
                    <td className="py-2.5 px-3">{(row['f1-score'] * 100).toFixed(2)}%</td>
                    <td className="py-2.5 pl-3 text-right">{Math.round(row.support)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className="lg:col-span-6 rounded-2xl border border-slate-800 bg-cyber-card/80 p-5 sm:p-6 overflow-x-auto">
          <h3 className="text-base font-semibold text-white mb-1">
            Preprocessing Comparison (5-Fold CV on Train Split)
          </h3>
          <p className="text-xs text-slate-400 mb-4">
            5-fold cross-validation comparing indicator preservation, lemmatization, and stemming.
          </p>
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400">
                <th className="py-2 pr-3">Strategy</th>
                <th className="py-2 px-2">Accuracy</th>
                <th className="py-2 px-2">Recall</th>
                <th className="py-2 pl-2">F1</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70 text-slate-200">
              {prepComparisons.map((row) => (
                <tr key={row.key}>
                  <td className="py-2.5 pr-3 text-slate-200">{row.name}</td>
                  <td className="py-2.5 px-2 font-mono">{(row.cv_accuracy * 100).toFixed(2)}%</td>
                  <td className="py-2.5 px-2 font-mono">{(row.cv_recall_spam * 100).toFixed(2)}%</td>
                  <td className="py-2.5 pl-2 font-mono text-emerald-300">
                    {(row.cv_f1_spam * 100).toFixed(2)}%
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
