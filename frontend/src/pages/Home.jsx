import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ShieldCheck,
  ArrowRight,
  Cpu,
  BarChart3,
  Database,
  Sparkles,
  Lock,
} from 'lucide-react';
import { fetchMetrics } from '../services/predictionService';

export default function Home() {
  const [metricsData, setMetricsData] = useState(null);

  useEffect(() => {
    fetchMetrics()
      .then((data) => setMetricsData(data))
      .catch(() => setMetricsData(null));
  }, []);

  const accuracy = metricsData?.metrics?.accuracy
    ? `${(metricsData.metrics.accuracy * 100).toFixed(2)}%`
    : 'Live API';
  const totalEmails = metricsData?.dataset?.total_clean_emails
    ? metricsData.dataset.total_clean_emails.toLocaleString()
    : 'SpamAssassin';

  return (
    <div className="animate-fade-in">
      {/* Hero Section */}
      <section className="relative overflow-hidden border-b border-slate-800/80 cyber-grid">
        <div className="mx-auto max-w-7xl px-4 py-16 sm:px-6 sm:py-24 lg:px-8">
          <div className="grid gap-10 lg:grid-cols-12 items-center">
            <div className="lg:col-span-7 space-y-6">
              <div className="inline-flex items-center gap-2 rounded-full border border-cyan-500/30 bg-cyan-500/10 px-3.5 py-1 text-xs font-medium text-cyan-300">
                <Lock className="h-3.5 w-3.5" />
                NLP + Multinomial Naive Bayes · SpamAssassin Public Corpus
              </div>

              <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-white leading-tight">
                Intelligent Email Threat &{' '}
                <span className="bg-gradient-to-r from-cyan-400 to-emerald-400 bg-clip-text text-transparent">
                  Spam Classification
                </span>
              </h1>

              <p className="text-base sm:text-lg text-slate-300 max-w-2xl leading-relaxed">
                Analyze email subjects and bodies in real time using an end-to-end Natural Language
                Processing pipeline, indicator-preserving TF-IDF vectorization, and a trained
                Multinomial Naive Bayes classifier with transparent token-level log-odds explanations.
              </p>

              <div className="flex flex-wrap gap-3 pt-2">
                <Link
                  to="/analyze"
                  className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-cyan-500 to-emerald-500 px-6 py-3 text-sm font-semibold text-slate-950 shadow-lg shadow-cyan-500/20 hover:from-cyan-400 hover:to-emerald-400 transition-all"
                >
                  Launch Email Analyzer
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  to="/dashboard"
                  className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-cyber-card px-5 py-3 text-sm font-medium text-slate-200 hover:border-cyan-500/40 hover:text-white transition-colors"
                >
                  <BarChart3 className="h-4 w-4 text-cyan-400" />
                  View Model Metrics
                </Link>
              </div>
            </div>

            <div className="lg:col-span-5">
              <div className="rounded-2xl border border-slate-800 bg-cyber-card/90 p-6 shadow-2xl space-y-5">
                <div className="flex items-center justify-between border-b border-slate-800 pb-4">
                  <div className="flex items-center gap-3">
                    <img src="/logo.svg" alt="ShieldMail" className="h-10 w-10" />
                    <div>
                      <p className="text-sm font-semibold text-white">Production Pipeline</p>
                      <p className="text-xs text-slate-400">scikit-learn · NLTK · Flask</p>
                    </div>
                  </div>
                  <span className="rounded-full bg-emerald-500/15 border border-emerald-500/30 px-2.5 py-0.5 text-[11px] font-medium text-emerald-300">
                    Verified Model
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div className="rounded-xl border border-slate-800 bg-cyber-bg/80 p-3.5">
                    <p className="text-[11px] uppercase tracking-wider text-slate-400">
                      Test Accuracy
                    </p>
                    <p className="mt-1 text-xl font-bold text-cyan-300 font-mono">{accuracy}</p>
                  </div>
                  <div className="rounded-xl border border-slate-800 bg-cyber-bg/80 p-3.5">
                    <p className="text-[11px] uppercase tracking-wider text-slate-400">
                      Clean Emails
                    </p>
                    <p className="mt-1 text-xl font-bold text-emerald-300 font-mono">
                      {totalEmails}
                    </p>
                  </div>
                </div>

                <ul className="space-y-2.5 text-xs text-slate-300">
                  <li className="flex items-center gap-2">
                    <ShieldCheck className="h-4 w-4 text-emerald-400 shrink-0" />
                    Preserves URLs, currency symbols &amp; numeric spam signals
                  </li>
                  <li className="flex items-center gap-2">
                    <Cpu className="h-4 w-4 text-cyan-400 shrink-0" />
                    Compares Naive Bayes, Logistic Regression &amp; Linear SVM
                  </li>
                  <li className="flex items-center gap-2">
                    <Database className="h-4 w-4 text-purple-400 shrink-0" />
                    Trained on genuine RFC 2822 emails (including hard ham)
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Feature Grid */}
      <section className="mx-auto max-w-7xl px-4 py-14 sm:px-6 lg:px-8">
        <div className="grid gap-6 md:grid-cols-3">
          <div className="rounded-2xl border border-slate-800 bg-cyber-card/70 p-6">
            <div className="h-10 w-10 rounded-xl bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center text-cyan-400 mb-4">
              <Sparkles className="h-5 w-5" />
            </div>
            <h3 className="text-base font-semibold text-white">Signal-Aware NLP</h3>
            <p className="mt-2 text-sm text-slate-400 leading-relaxed">
              Instead of blindly stripping punctuation, our preprocessor converts URLs, emails,
              currency signs, percentages, numbers, and exclamation bursts into semantic tokens
              before stemming.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-cyber-card/70 p-6">
            <div className="h-10 w-10 rounded-xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400 mb-4">
              <BarChart3 className="h-5 w-5" />
            </div>
            <h3 className="text-base font-semibold text-white">Honest Model Telemetry</h3>
            <p className="mt-2 text-sm text-slate-400 leading-relaxed">
              Every metric on the dashboard—precision, spam recall, false positive rate, and
              confusion matrix—comes directly from stratified held-out test evaluation.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-cyber-card/70 p-6">
            <div className="h-10 w-10 rounded-xl bg-purple-500/10 border border-purple-500/20 flex items-center justify-center text-purple-400 mb-4">
              <Cpu className="h-5 w-5" />
            </div>
            <h3 className="text-base font-semibold text-white">Explainable Predictions</h3>
            <p className="mt-2 text-sm text-slate-400 leading-relaxed">
              Inspect exact token log-odds contributions from the trained Multinomial Naive Bayes
              classifier alongside conditional probabilities—never fabricated scores.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
