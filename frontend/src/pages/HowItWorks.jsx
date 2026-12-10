import React from 'react';
import {
  Cpu,
  Filter,
  Scissors,
  Binary,
  Calculator,
  ShieldCheck,
  ArrowRight,
} from 'lucide-react';
import { Link } from 'react-router-dom';

const steps = [
  {
    number: '01',
    title: 'Text Cleaning & Indicator Preservation',
    icon: Filter,
    description:
      'Raw email subject and body are lowercased. Before punctuation is stripped, high-signal patterns like URLs, email addresses, currency signs ($, £, €), percentages, numbers, and exclamation bursts are converted into semantic tokens (urltoken, currencytoken, numbertoken).',
  },
  {
    number: '02',
    title: 'NLTK Tokenization & Curated Stopwords',
    icon: Scissors,
    description:
      'Text is split into individual tokens with NLTK word_tokenize. Common filler words ("the", "is", "at") are removed while keeping negation and urgency words ("not", "never", "now", "only") that distinguish real messages from phishing.',
  },
  {
    number: '03',
    title: 'Porter Stemming',
    icon: Cpu,
    description:
      'Related word inflections ("claiming", "claimed", "claims") are reduced to a shared root ("claim") so the classifier generalizes cleanly across word variations.',
  },
  {
    number: '04',
    title: 'TF-IDF Feature Extraction',
    icon: Binary,
    description:
      'Unigrams and bigrams (1-2 word phrases) are converted into numerical TF-IDF vectors. Sublinear term frequency emphasizes words that appear frequently in an email while down-weighting ultra-common terms across the corpus.',
  },
  {
    number: '05',
    title: 'Multinomial Naive Bayes Inference',
    icon: Calculator,
    description:
      'Using Bayes’ theorem with Laplace smoothing, the classifier sums learned log-probabilities P(token | Spam) vs P(token | Ham) across all tokens in the email to compute calibrated class probabilities.',
  },
  {
    number: '06',
    title: 'Transparent Verdict & Indicators',
    icon: ShieldCheck,
    description:
      'The Flask API returns the predicted label, class probabilities, and exact token log-odds contributions so you can verify why the model flagged or cleared the email.',
  },
];

export default function HowItWorks() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8 space-y-10 animate-fade-in">
      <div className="max-w-3xl">
        <span className="text-xs font-semibold uppercase tracking-widest text-cyan-400">
          Architecture &amp; Math
        </span>
        <h1 className="mt-2 text-2xl sm:text-3xl font-bold text-white">
          How the NLP &amp; Naive Bayes Pipeline Works
        </h1>
        <p className="mt-2 text-sm text-slate-400 leading-relaxed">
          From raw email text to a probabilistic prediction—using the exact same scikit-learn
          Pipeline during training and live Flask API inference to prevent training-serving skew.
        </p>
      </div>

      <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
        {steps.map(({ number, title, icon: Icon, description }) => (
          <div
            key={number}
            className="rounded-2xl border border-slate-800 bg-cyber-card/80 p-6 flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between mb-4">
                <div className="h-10 w-10 rounded-xl border border-cyan-500/30 bg-cyan-500/10 flex items-center justify-center text-cyan-400">
                  <Icon className="h-5 w-5" />
                </div>
                <span className="font-mono text-xs font-bold text-slate-500">STEP {number}</span>
              </div>
              <h3 className="text-base font-semibold text-white">{title}</h3>
              <p className="mt-2 text-xs sm:text-sm text-slate-400 leading-relaxed">{description}</p>
            </div>
          </div>
        ))}
      </div>

      <div className="rounded-2xl border border-slate-800 bg-cyber-card/80 p-6 sm:p-8 flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div className="max-w-2xl">
          <h2 className="text-lg font-semibold text-white">Bayes’ Theorem in Plain English</h2>
          <p className="mt-2 text-sm text-slate-300 leading-relaxed">
            Naive Bayes estimates <code className="text-cyan-300">P(Spam | words)</code> by
            combining the baseline spam rate <code className="text-cyan-300">P(Spam)</code> with
            how likely each observed word or 2-word phrase is to appear in spam emails versus
            legitimate emails. Although it assumes words occur independently (“naive” assumption),
            in practice it is fast, interpretable, and highly accurate for email filtering.
          </p>
        </div>
        <Link
          to="/analyze"
          className="inline-flex items-center gap-2 rounded-xl bg-cyan-500 px-5 py-3 text-sm font-semibold text-slate-950 hover:bg-cyan-400 transition-colors shrink-0"
        >
          Try Live Analyzer
          <ArrowRight className="h-4 w-4" />
        </Link>
      </div>
    </div>
  );
}
