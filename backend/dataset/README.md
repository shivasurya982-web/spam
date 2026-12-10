# Dataset Documentation — Apache SpamAssassin Public Corpus

## Source & Attribution

- **Dataset Name:** Apache SpamAssassin Public Corpus
- **Official URL:** https://spamassassin.apache.org/old/publiccorpus/
- **Content Type:** Real email messages (RFC 2822 raw email files containing headers, subject, and body) — **genuine emails, not SMS messages**.
- **Licence / Usage Terms:** Publicly released by the Apache SpamAssassin project as a public mail corpus for anti-spam research, evaluation, and training. Individual messages were donated or collected from public mailing lists and spam traps for non-commercial/research/educational anti-spam benchmarking. See the official SpamAssassin Public Corpus page and `readme.html` inside the corpus for full terms.

## Archives Used

We download and parse five official archives directly from `https://spamassassin.apache.org/old/publiccorpus/`:

1. `20030228_easy_ham.tar.bz2` — Standard legitimate emails (Ham, label `0`)
2. `20030228_easy_ham_2.tar.bz2` — Additional standard legitimate emails (Ham, label `0`)
3. `20030228_hard_ham.tar.bz2` — Legitimate emails closer in style to newsletters/promotional HTML mail (Ham, label `0`)
4. `20030228_spam.tar.bz2` — Verified spam emails (Spam, label `1`)
5. `20050311_spam_2.tar.bz2` — Additional verified spam emails (Spam, label `1`)

Including `hard_ham` is essential because real-world legitimate newsletters, order receipts, and HTML emails often contain URLs, formatting, and promotional phrasing—preventing the model from naively flagging every HTML or promotional-looking email as spam.

## Data Cleaning Pipeline

When `backend/training/download_dataset.py` processes the raw RFC 2822 emails:

1. Excludes SpamAssassin index metadata files (`cmds`).
2. Parses `Subject` and message payload using Python's standard `email` library (`policy.default`).
3. Extracts `text/plain` parts preferentially, and strips HTML tags cleanly via `BeautifulSoup` when only `text/html` is present (while preserving visible anchor text and URLs).
4. Removes empty or malformed entries (< 3 non-whitespace characters).
5. Deduplicates exact normalized `(subject, body)` pairs so duplicate emails do not leak across train/test splits.
6. Stores the cleaned dataset locally in `backend/dataset/processed/spamassassin_emails.csv` (gitignored to keep the GitHub repository lightweight and reproducible).

## Reproducing the Dataset Locally

```bash
python -m backend.training.download_dataset
```
