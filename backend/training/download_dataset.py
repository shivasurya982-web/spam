"""
Download, parse, clean, and deduplicate the Apache SpamAssassin Public Corpus.

Extracts strictly the email Subject and decoded Body (text/plain preferred,
fallback to BeautifulSoup-stripped text/html) so raw SMTP/mailing-list headers
do not leak label metadata into the NLP classifier.
"""

from __future__ import annotations

import hashlib
import tarfile
import urllib.request
from pathlib import Path
from typing import Dict, List

import pandas as pd

from backend.config import (
    PROCESSED_CSV_PATH,
    PROCESSED_DATASET_DIR,
    RAW_DATASET_DIR,
    SPAMASSASSIN_ARCHIVES,
    SPAMASSASSIN_BASE_URL,
)
from backend.nlp.preprocessing import combine_subject_and_body
from backend.utils.email_parser import extract_subject_and_body


def download_archive(filename: str, dest_dir: Path) -> Path:
    """Download a SpamAssassin tar.bz2 archive if not already cached locally."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    archive_path = dest_dir / filename
    if archive_path.exists() and archive_path.stat().st_size > 0:
        print(f"[cache] Using existing {filename}")
        return archive_path

    url = f"{SPAMASSASSIN_BASE_URL}{filename}"
    print(f"[download] Fetching {url} ...")
    urllib.request.urlretrieve(url, archive_path)
    print(f"[download] Saved {archive_path.name} ({archive_path.stat().st_size:,} bytes)")
    return archive_path


def extract_and_parse_corpus(force_download: bool = False) -> pd.DataFrame:
    """Download all configured SpamAssassin archives and build a clean DataFrame."""
    RAW_DATASET_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DATASET_DIR.mkdir(parents=True, exist_ok=True)

    records: List[Dict[str, object]] = []
    skipped_empty = 0

    for item in SPAMASSASSIN_ARCHIVES:
        filename = item["filename"]
        label = int(item["label"])
        category = item["category"]

        archive_path = RAW_DATASET_DIR / filename
        if force_download and archive_path.exists():
            archive_path.unlink()
        archive_path = download_archive(filename, RAW_DATASET_DIR)

        parsed_in_archive = 0
        with tarfile.open(archive_path, "r:bz2") as tar:
            for member in tar.getmembers():
                if not member.isfile():
                    continue
                member_name = Path(member.name).name
                if member_name == "cmds" or member_name.startswith("."):
                    continue
                extracted = tar.extractfile(member)
                if extracted is None:
                    continue
                raw_bytes = extracted.read()
                subject, body = extract_subject_and_body(raw_bytes)
                combined = combine_subject_and_body(subject, body)
                if len(combined.strip()) < 10:
                    skipped_empty += 1
                    continue

                text_hash = hashlib.sha256(combined.strip().lower().encode("utf-8")).hexdigest()
                records.append(
                    {
                        "subject": subject,
                        "body": body,
                        "text": combined,
                        "label": label,
                        "label_name": "spam" if label == 1 else "ham",
                        "category": category,
                        "text_hash": text_hash,
                    }
                )
                parsed_in_archive += 1

        print(f"[parse] {category} ({filename}): {parsed_in_archive} valid emails")

    df = pd.DataFrame(records)
    raw_count = len(df)
    df = df.drop_duplicates(subset=["text_hash"]).reset_index(drop=True)
    dedup_count = len(df)
    removed_dupes = raw_count - dedup_count

    # Also drop rows whose exact text collides across opposite labels if any
    df = df.drop(columns=["text_hash"])
    df.to_csv(PROCESSED_CSV_PATH, index=False, encoding="utf-8")

    ham_count = int((df["label"] == 0).sum())
    spam_count = int((df["label"] == 1).sum())
    print("\n=== Dataset Summary ===")
    print(f"Raw valid emails parsed : {raw_count:,}")
    print(f"Skipped empty/tiny      : {skipped_empty:,}")
    print(f"Exact duplicates removed: {removed_dupes:,}")
    print(f"Final clean dataset     : {dedup_count:,}")
    print(f"  Ham  (0)              : {ham_count:,} ({ham_count / dedup_count:.2%})")
    print(f"  Spam (1)              : {spam_count:,} ({spam_count / dedup_count:.2%})")
    print(f"Saved CSV to            : {PROCESSED_CSV_PATH}")
    return df


if __name__ == "__main__":
    extract_and_parse_corpus()
