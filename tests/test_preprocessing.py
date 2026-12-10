"""Unit tests for NLP text preprocessing and signal extraction."""

import pytest

from backend.nlp.preprocessing import (
    EmailTextPreprocessor,
    combine_subject_and_body,
    extract_text_signals,
)


def test_preserves_urls_currency_numbers_and_exclamations():
    preprocessor = EmailTextPreprocessor(
        preserve_indicators=True, remove_stopwords=True, normalization="stem"
    )
    sample = "URGENT!! Claim $1,500 (50% bonus) now at https://claim-prize.example.com/offer!"
    tokens = preprocessor.clean_and_tokenize(sample)

    assert "urltoken" in tokens
    assert "currencytoken" in tokens
    assert "percenttoken" in tokens
    assert "exclamationtoken" in tokens
    assert "urgent" in tokens


def test_keeps_negation_words_when_removing_stopwords():
    preprocessor = EmailTextPreprocessor(
        preserve_indicators=True, remove_stopwords=True, normalization="none"
    )
    tokens = preprocessor.clean_and_tokenize("This is not a free offer and never will be")
    assert "not" in tokens
    assert "never" in tokens
    assert "this" not in tokens


def test_handles_special_characters_and_whitespace():
    preprocessor = EmailTextPreprocessor()
    sample = "   Hello***   ###team!!! \n\t Please\treview---report.   "
    cleaned = preprocessor.preprocess_text(sample)
    assert "hello" in cleaned
    assert "team" in cleaned
    assert "  " not in cleaned


def test_combine_subject_and_body():
    assert combine_subject_and_body("Meeting", "At 10 AM") == "Subject: Meeting\nAt 10 AM"
    assert combine_subject_and_body("", "Body only") == "Body only"
    assert combine_subject_and_body("Subject only", "") == "Subject only"


def test_extract_text_signals_counts():
    signals = extract_text_signals(
        "Win $500! Visit https://example.com and http://test.org for 2026!"
    )
    assert signals["url_count"] == 2
    assert signals["currency_symbol_count"] == 1
    assert signals["number_count"] >= 2
    assert signals["exclamation_count"] == 2
    assert signals["word_count"] > 5
