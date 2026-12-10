import React, { useState } from 'react';
import EmailInput from '../components/EmailInput';
import PredictionResult from '../components/PredictionResult';
import { predictEmail } from '../services/predictionService';

const MATRIX_GLYPHS = '0 A 1 E C 8 2 B 4 F 7 D 9 0 5 A 3 E 6 C 1 8 B 2 0 F';

export default function Analyzer() {
  const [subject, setSubject] = useState('');
  const [body, setBody] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  const handleAnalyze = async () => {
    const combined = [subject.trim(), body.trim()].filter(Boolean).join('\n');
    if (combined.length < 3) {
      setError('Please enter at least 3 characters in the subject or message before checking.');
      return;
    }
    if (combined.length > 50000) {
      setError('Email text exceeds the 50,000 character limit.');
      return;
    }

    setError('');
    setLoading(true);
    try {
      const response = await predictEmail({ subject, body });
      setResult(response);
    } catch (err) {
      setError(err.message || 'Could not reach the server.');
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setSubject('');
    setBody('');
    setError('');
    setResult(null);
  };

  const handleFileResult = (data, fileErr) => {
    if (fileErr) {
      setError(fileErr);
      return;
    }
    setError('');
    setResult(data);
  };

  return (
    <div className="relative overflow-hidden min-h-[calc(100vh-120px)]">
      {/* Subtle crimson hex-grid & alphanumeric backdrop */}
      <div className="pointer-events-none absolute inset-0 spam-hex-bg opacity-80" aria-hidden="true" />
      <div
        className="pointer-events-none absolute inset-x-0 top-0 flex justify-around overflow-hidden opacity-[0.07] select-none font-mono text-xs text-red-400 leading-7"
        aria-hidden="true"
      >
        {[0, 1, 2, 3, 4].map((col) => (
          <div key={col} className="w-24 text-center break-words tracking-[0.5em] py-4">
            {MATRIX_GLYPHS} {MATRIX_GLYPHS}
          </div>
        ))}
      </div>

      <div className="relative mx-auto max-w-6xl px-4 py-8 sm:px-6 sm:py-10 animate-fade-in">
        <div className="mb-7">
          <h1 className="font-display text-2xl sm:text-4xl font-black uppercase tracking-wider text-white">
            <span className="text-red-500 spam-title-3d">SPAM</span> EMAIL CHECKER
          </h1>
          <p className="mt-1.5 text-base text-stone-300">
            Paste an email below or upload an <code className="text-red-300 font-mono text-sm">.eml</code> file to check if it is{' '}
            <span className="text-red-400 font-semibold">Spam</span> or{' '}
            <span className="text-emerald-400 font-semibold">Safe</span> and see why.
          </p>
        </div>

        <div className="grid gap-6 lg:grid-cols-12 items-start">
          <div className="lg:col-span-7">
            <EmailInput
              subject={subject}
              body={body}
              onSubjectChange={setSubject}
              onBodyChange={setBody}
              onAnalyze={handleAnalyze}
              onClear={handleClear}
              onFileResult={handleFileResult}
              loading={loading}
              validationError={error}
            />
          </div>

          <div className="lg:col-span-5">
            <PredictionResult result={result} />
          </div>
        </div>
      </div>
    </div>
  );
}
