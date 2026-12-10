"""Input validation helpers for the Spam Email Classifier API."""

from __future__ import annotations

from typing import Tuple

from backend.config import MAX_EMAIL_CHARS, MIN_EMAIL_CHARS
from backend.nlp.preprocessing import combine_subject_and_body


class ValidationError(ValueError):
    """Raised when incoming API payload fails validation."""


def validate_email_payload(payload: object) -> Tuple[str, str, str]:
    """
    Validate and normalize an email prediction request payload.

    Accepts either:
    - {"subject": "...", "body": "..."}
    - {"text": "..."}
    Returns (subject, body, combined_text).
    """
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")

    raw_subject = payload.get("subject", "")
    raw_body = payload.get("body", "")
    raw_text = payload.get("text", "")

    for field_name, val in [("subject", raw_subject), ("body", raw_body), ("text", raw_text)]:
        if val is not None and not isinstance(val, str):
            raise ValidationError(f"Field '{field_name}' must be a string.")

    subject = (raw_subject or "").strip()
    body = (raw_body or "").strip()
    text = (raw_text or "").strip()

    if text and not (subject or body):
        combined = text
    else:
        combined = combine_subject_and_body(subject, body)

    if not combined or len(combined.strip()) < MIN_EMAIL_CHARS:
        raise ValidationError(
            f"Please enter at least {MIN_EMAIL_CHARS} characters of email content to analyze."
        )

    if len(combined) > MAX_EMAIL_CHARS:
        raise ValidationError(
            f"Email content exceeds the maximum allowed length of {MAX_EMAIL_CHARS:,} characters."
        )

    return subject, body, combined
