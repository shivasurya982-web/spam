import React from 'react';
import { Database, AlertTriangle, Layers, Shield } from 'lucide-react';

export default function About() {
  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6 lg:px-8 space-y-8 animate-fade-in">
      <div>
        <span className="text-xs font-semibold uppercase tracking-widest text-cyan-400">
          Project Documentation
        </span>
        <h1 className="mt-2 text-2xl sm:text-3xl font-bold text-white">
          About ShieldMail Spam Email Classifier
        </h1>
        <p className="mt-2 text-sm text-slate-400 leading-relaxed">
          An end-to-end Natural Language Processing and Machine Learning application built for
          email threat classification using genuine open-source corpora and transparent evaluation.
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-2xl border border-slate-800 bg-cyber-card/80 p-6 space-y-3">
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <Database className="h-5 w-5 text-cyan-400" />
            Dataset Provenance &amp; Licence
          </h2>
          <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
            Trained on the <strong>Apache SpamAssassin Public Corpus</strong> (
            <span className="font-mono text-cyan-300">easy_ham</span>,{' '}
            <span className="font-mono text-cyan-300">easy_ham_2</span>,{' '}
            <span className="font-mono text-cyan-300">hard_ham</span>,{' '}
            <span className="font-mono text-rose-300">spam</span>, and{' '}
            <span className="font-mono text-rose-300">spam_2</span>). These are real RFC 2822
            emails—not SMS text messages.
          </p>
          <p className="text-xs text-slate-400 leading-relaxed">
            To prevent data leakage, raw SMTP routing headers and SpamAssassin mailing-list metadata
            are excluded; only the decoded email <code className="text-slate-200">Subject</code> and
            message body are used, with exact duplicates removed prior to stratified splitting.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-cyber-card/80 p-6 space-y-3">
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <Layers className="h-5 w-5 text-emerald-400" />
            Technology Stack
          </h2>
          <ul className="space-y-2 text-xs sm:text-sm text-slate-300">
            <li>
              <strong className="text-white">ML &amp; NLP:</strong> Python 3, Scikit-learn, NLTK,
              Pandas, NumPy, Matplotlib, Seaborn, Joblib
            </li>
            <li>
              <strong className="text-white">Backend API:</strong> Flask REST API with input
              validation, CORS, and structured JSON telemetry
            </li>
            <li>
              <strong className="text-white">Frontend UI:</strong> React, Vite, Tailwind CSS,
              Lucide React Icons
            </li>
            <li>
              <strong className="text-white">Testing:</strong> Pytest automated suite for
              preprocessing, model inference, and API endpoints
            </li>
          </ul>
        </div>
      </div>

      <div className="rounded-2xl border border-amber-500/30 bg-amber-500/10 p-6 space-y-3">
        <h2 className="text-base font-semibold text-amber-200 flex items-center gap-2">
          <AlertTriangle className="h-5 w-5 text-amber-400" />
          Known Limitations &amp; Responsible Use
        </h2>
        <ul className="list-disc pl-5 space-y-1.5 text-xs sm:text-sm text-amber-100/90 leading-relaxed">
          <li>
            No statistical classifier is 100% accurate. Legitimate promotional newsletters or
            receipts can resemble spam (false positives), and clever phishing emails can evade
            keyword-based filters (false negatives).
          </li>
          <li>
            Naive Bayes evaluates word and bigram frequencies independently; it does not understand
            sarcasm, full semantic intent, or inspect external attachments/DNS SPF/DKIM records.
          </li>
          <li>
            The SpamAssassin corpus dates primarily from 2002–2005, so modern cryptocurrency, AI, or
            SMS-style phishing vocabulary may require periodic retraining on recent labelled mail.
          </li>
        </ul>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-cyber-card/60 p-5 flex items-center gap-3 text-xs text-slate-400">
        <Shield className="h-5 w-5 text-cyan-400 shrink-0" />
        <p>
          All metrics, confusion matrices, and prediction probabilities in this application are
          generated directly from the trained scikit-learn pipeline—zero hardcoded scores or
          external paid APIs.
        </p>
      </div>
    </div>
  );
}
