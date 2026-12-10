import React, { useRef } from 'react';
import { Send, Trash2, AlertTriangle, MailCheck, Loader2, Shield, Upload } from 'lucide-react';
import { predictEmlFile } from '../services/predictionService';

const EXAMPLE_SPAM = {
  subject: 'URGENT: Claim Your $1,500.00 Cash Reward Before Midnight!',
  body: `Congratulations! Your email address has been selected to receive an exclusive $1,500.00 promotional reward.\n\nClick here immediately to verify your account and claim your prize before this limited-time offer expires:\nhttp://rewards-verify-claim-now.example.com/redeem\n\nAct NOW! 100% FREE gift card waiting for you!`,
};

const EXAMPLE_HAM = {
  subject: 'Project Review Meeting — Thursday 10:30 AM',
  body: `Hi team,\n\nPlease find the agenda for Thursday's project review attached. We will cover database updates, API testing, and next week's release schedule.\n\nLet me know if you need anything added before Wednesday.\n\nBest regards,\nAlex`,
};

const MAX_CHARS = 50000;

export default function EmailInput({
  subject,
  body,
  onSubjectChange,
  onBodyChange,
  onAnalyze,
  onClear,
  onFileResult,
  loading,
  validationError,
}) {
  const fileInputRef = useRef(null);
  const combined = [subject.trim(), body.trim()].filter(Boolean).join('\n');
  const charCount = combined.length;
  const wordCount = combined ? combined.split(/\s+/).filter(Boolean).length : 0;

  const loadPreset = (preset) => {
    onSubjectChange(preset.subject);
    onBodyChange(preset.body);
  };

  const handleFileChange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const data = await predictEmlFile(file);
      onSubjectChange(data.subject || '');
      onBodyChange(data.body || '');
      if (onFileResult) onFileResult(data, '');
    } catch (err) {
      if (onFileResult) onFileResult(null, err.message || 'Could not read that .eml file.');
    } finally {
      e.target.value = '';
    }
  };

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        onAnalyze();
      }}
      className="rounded-2xl border border-red-900/50 bg-[#120609]/90 backdrop-blur-md p-5 sm:p-6 spam-card-glow"
    >
      <div className="flex flex-wrap items-center justify-between gap-2 mb-5 pb-3 border-b border-red-950/80">
        <span className="font-display text-sm font-bold uppercase tracking-wider text-white flex items-center gap-2">
          <Shield className="h-4 w-4 text-red-500" />
          Your Email
        </span>
        <div className="flex flex-wrap gap-2">
          <input
            ref={fileInputRef}
            type="file"
            accept=".eml,.txt"
            onChange={handleFileChange}
            className="hidden"
          />
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="inline-flex items-center gap-1.5 rounded-lg border border-red-800/60 bg-black/50 px-3 py-1.5 font-mono text-xs uppercase tracking-wide text-stone-200 hover:border-red-500 hover:text-white transition-all"
          >
            <Upload className="h-3.5 w-3.5 text-red-400" />
            Upload .eml
          </button>
          <button
            type="button"
            onClick={() => loadPreset(EXAMPLE_SPAM)}
            className="inline-flex items-center gap-1.5 rounded-lg border border-red-500/40 bg-red-950/60 px-3 py-1.5 font-mono text-xs uppercase tracking-wide text-red-200 hover:bg-red-900/60 hover:border-red-400 transition-all"
          >
            <AlertTriangle className="h-3.5 w-3.5 text-red-400" />
            Sample Spam
          </button>
          <button
            type="button"
            onClick={() => loadPreset(EXAMPLE_HAM)}
            className="inline-flex items-center gap-1.5 rounded-lg border border-emerald-500/35 bg-emerald-950/40 px-3 py-1.5 font-mono text-xs uppercase tracking-wide text-emerald-200 hover:bg-emerald-900/50 hover:border-emerald-400 transition-all"
          >
            <MailCheck className="h-3.5 w-3.5 text-emerald-400" />
            Sample Safe
          </button>
        </div>
      </div>

      <div className="space-y-4">
        <div>
          <label
            htmlFor="email-subject"
            className="block font-mono text-xs uppercase tracking-wider text-red-200/80 mb-1.5"
          >
            Subject (Optional)
          </label>
          <input
            id="email-subject"
            type="text"
            value={subject}
            onChange={(e) => onSubjectChange(e.target.value)}
            placeholder="Enter email subject..."
            className="w-full rounded-xl border border-red-900/70 bg-[#070304] px-4 py-2.5 text-base font-medium text-stone-100 placeholder-stone-400 focus:border-red-500 focus:outline-none focus:ring-1 focus:ring-red-500/60 transition-colors"
          />
        </div>

        <div>
          <label
            htmlFor="email-body"
            className="block font-mono text-xs uppercase tracking-wider text-red-200/80 mb-1.5"
          >
            Email Message
          </label>
          <textarea
            id="email-body"
            rows={9}
            value={body}
            onChange={(e) => onBodyChange(e.target.value)}
            placeholder="Paste or type the email message here..."
            className="w-full rounded-xl border border-red-900/70 bg-[#070304] px-4 py-3 text-base leading-relaxed text-stone-100 placeholder-stone-400 focus:border-red-500 focus:outline-none focus:ring-1 focus:ring-red-500/60 transition-colors resize-y"
          />
        </div>
      </div>

      <div className="mt-3 flex items-center justify-between font-mono text-xs text-stone-400">
        <div className="flex items-center gap-5">
          <span>
            WORDS: <strong className="text-red-200">{wordCount.toLocaleString()}</strong>
          </span>
          <span>
            CHARS:{' '}
            <strong className={charCount > MAX_CHARS ? 'text-red-400' : 'text-red-200'}>
              {charCount.toLocaleString()}
            </strong>
          </span>
        </div>
        <span className="text-stone-500 hidden sm:inline">MAX 50,000</span>
      </div>

      {validationError && (
        <div className="mt-4 rounded-xl border border-red-500/50 bg-red-950/70 px-4 py-2.5 text-sm text-red-200 flex items-center gap-2">
          <AlertTriangle className="h-4 w-4 text-red-400 shrink-0" />
          <span>{validationError}</span>
        </div>
      )}

      <div className="mt-5 flex flex-wrap items-center gap-3">
        <button
          type="submit"
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-red-700 via-red-600 to-rose-600 px-6 py-2.5 font-display text-xs sm:text-sm font-bold uppercase tracking-wider text-white shadow-lg shadow-red-600/35 hover:from-red-600 hover:to-rose-500 hover:shadow-red-500/50 disabled:opacity-60 disabled:cursor-not-allowed transition-all"
        >
          {loading ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              Checking...
            </>
          ) : (
            <>
              <Send className="h-4 w-4" />
              Check Email
            </>
          )}
        </button>

        <button
          type="button"
          onClick={onClear}
          disabled={loading || (!subject && !body)}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-red-900/50 bg-[#0b0406] px-4 py-2.5 font-mono text-xs uppercase tracking-wider text-stone-300 hover:bg-red-950/50 hover:text-white disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
        >
          <Trash2 className="h-4 w-4" />
          Clear
        </button>
      </div>
    </form>
  );
}
