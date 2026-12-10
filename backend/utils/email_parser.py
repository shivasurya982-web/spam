"""Shared RFC 2822 email parsing utilities for dataset ingestion and inbox scanning."""

from __future__ import annotations

import email
from email import policy
from email.message import EmailMessage
from typing import Dict, List, Optional, Tuple

from bs4 import BeautifulSoup


def decode_bytes(payload: Optional[bytes], charset: Optional[str]) -> str:
    """Decode raw email payload bytes using declared charset with safe fallbacks."""
    if not payload:
        return ""
    for enc in [charset, "utf-8", "latin-1", "cp1252"]:
        if not enc:
            continue
        try:
            return payload.decode(enc, errors="replace")
        except (LookupError, UnicodeDecodeError):
            continue
    return payload.decode("utf-8", errors="replace")


def strip_html(html_text: str) -> str:
    """Extract readable plain text from HTML email bodies."""
    if not html_text:
        return ""
    soup = BeautifulSoup(html_text, "html.parser")
    for tag in soup(["script", "style", "head"]):
        tag.decompose()
    return soup.get_text(separator=" ", strip=True)


def _parse_message(raw_bytes: bytes):
    try:
        return email.message_from_bytes(raw_bytes, policy=policy.default)
    except Exception:
        return email.message_from_bytes(raw_bytes)


def extract_subject_and_body(raw_bytes: bytes) -> Tuple[str, str]:
    """Return (subject, body) from raw RFC 2822 email bytes."""
    msg = _parse_message(raw_bytes)
    raw_subject = msg.get("Subject", "")
    subject = str(raw_subject) if raw_subject is not None else ""

    plain_parts: List[str] = []
    html_parts: List[str] = []

    if isinstance(msg, EmailMessage) or msg.is_multipart():
        for part in msg.walk():
            if part.is_multipart():
                continue
            content_disposition = str(part.get("Content-Disposition") or "").lower()
            if "attachment" in content_disposition:
                continue
            content_type = (part.get_content_type() or "").lower()
            payload = part.get_payload(decode=True)
            if not isinstance(payload, bytes):
                continue
            decoded = decode_bytes(payload, part.get_content_charset())
            if content_type == "text/plain":
                plain_parts.append(decoded)
            elif content_type == "text/html":
                html_parts.append(decoded)
    else:
        payload = msg.get_payload(decode=True)
        if isinstance(payload, bytes):
            decoded = decode_bytes(payload, msg.get_content_charset())
        else:
            decoded = str(msg.get_payload() or "")
        ctype = (msg.get_content_type() or "text/plain").lower()
        if ctype == "text/html":
            html_parts.append(decoded)
        else:
            plain_parts.append(decoded)

    if plain_parts:
        body = "\n".join(p.strip() for p in plain_parts if p and p.strip())
    elif html_parts:
        body = "\n".join(strip_html(h) for h in html_parts if h and h.strip())
    else:
        body = ""

    return subject.strip(), body.strip()


def extract_email_envelope(raw_bytes: bytes) -> Dict[str, str]:
    """Extract sender, date, subject, and decoded body for inbox display and scanning."""
    msg = _parse_message(raw_bytes)
    subject, body = extract_subject_and_body(raw_bytes)
    sender = str(msg.get("From", "") or "").strip()
    date_str = str(msg.get("Date", "") or "").strip()
    return {
        "sender": sender,
        "date": date_str,
        "subject": subject,
        "body": body,
    }
