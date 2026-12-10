"""
NLP Text Preprocessing Pipeline for Spam Email Classification.

Preserves key spam/ham signals (URLs, currency symbols, numbers, percentages,
and exclamation emphasis) as explicit semantic tokens before punctuation removal,
then applies NLTK tokenization, curated stopword filtering, and stemming/lemmatization.
"""

from __future__ import annotations

import re
from typing import Iterable, List, Optional

import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer, WordNetLemmatizer
from nltk.tokenize import word_tokenize
from sklearn.base import BaseEstimator, TransformerMixin

# Compiled regex patterns for fast, deterministic preprocessing
URL_PATTERN = re.compile(r"(https?://\S+|www\.\S+)", re.IGNORECASE)
EMAIL_PATTERN = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", re.IGNORECASE)
CURRENCY_PATTERN = re.compile(r"[$£€¥₹]")
PERCENT_PATTERN = re.compile(r"\b\d+(?:[.,]\d+)?\s*%")
NUMBER_PATTERN = re.compile(r"\b\d+(?:[.,]\d+)*\b")
EXCLAMATION_PATTERN = re.compile(r"!+")
NON_ALNUM_PATTERN = re.compile(r"[^a-z0-9_\s]")
WHITESPACE_PATTERN = re.compile(r"\s+")

# Words kept out of stopword removal because negation and urgency often distinguish
# legitimate correspondence from spam or phishing messages.
PRESERVED_WORDS = frozenset(
    {
        "not",
        "no",
        "nor",
        "never",
        "now",
        "only",
        "you",
        "your",
        "yours",
        "above",
        "below",
        "before",
        "after",
        "against",
    }
)


def ensure_nltk_resources() -> None:
    """Download required NLTK corpora quietly if not already present locally."""
    resources = [
        ("tokenizers/punkt", "punkt"),
        ("tokenizers/punkt_tab", "punkt_tab"),
        ("corpora/stopwords", "stopwords"),
        ("corpora/wordnet", "wordnet"),
        ("corpora/omw-1.4", "omw-1.4"),
    ]
    for resource_path, package_name in resources:
        try:
            nltk.data.find(resource_path)
        except LookupError:
            nltk.download(package_name, quiet=True)


def combine_subject_and_body(subject: str = "", body: str = "") -> str:
    """Combine optional subject and body into a single standardized text string."""
    clean_subject = (subject or "").strip()
    clean_body = (body or "").strip()
    if clean_subject and clean_body:
        return f"Subject: {clean_subject}\n{clean_body}"
    return clean_subject or clean_body


def tokenize_text(text: str) -> List[str]:
    """Tokenize cleaned lowercase text using NLTK word_tokenize with regex fallback."""
    if not text:
        return []
    try:
        return word_tokenize(text)
    except LookupError:
        ensure_nltk_resources()
        try:
            return word_tokenize(text)
        except LookupError:
            return re.findall(r"[a-z0-9_]+", text)


def extract_text_signals(raw_text: str) -> dict:
    """Extract interpretable surface statistics from raw email text without altering it."""
    text = raw_text or ""
    urls = URL_PATTERN.findall(text)
    currencies = CURRENCY_PATTERN.findall(text)
    numbers = NUMBER_PATTERN.findall(text)
    exclamations = text.count("!")
    uppercase_chars = sum(1 for ch in text if ch.isupper())
    alpha_chars = sum(1 for ch in text if ch.isalpha())
    uppercase_ratio = round(uppercase_chars / alpha_chars, 4) if alpha_chars > 0 else 0.0
    words = text.split()
    return {
        "char_count": len(text),
        "word_count": len(words),
        "url_count": len(urls),
        "currency_symbol_count": len(currencies),
        "number_count": len(numbers),
        "exclamation_count": exclamations,
        "uppercase_ratio": uppercase_ratio,
    }


class EmailTextPreprocessor(BaseEstimator, TransformerMixin):
    """
    Scikit-learn compatible transformer that cleans, tokenizes, removes stopwords,
    and stems/lemmatizes email text while keeping spam-relevant indicators.
    """

    def __init__(
        self,
        preserve_indicators: bool = True,
        remove_stopwords: bool = True,
        normalization: str = "stem",
        min_token_length: int = 2,
    ) -> None:
        self.preserve_indicators = preserve_indicators
        self.remove_stopwords = remove_stopwords
        self.normalization = normalization  # "stem", "lemma", or "none"
        self.min_token_length = min_token_length

    def _get_stopwords(self) -> frozenset:
        if not self.remove_stopwords:
            return frozenset()
        cached = getattr(self, "_cached_stopwords", None)
        if cached is not None:
            return cached
        try:
            base = set(stopwords.words("english"))
        except LookupError:
            ensure_nltk_resources()
            base = set(stopwords.words("english"))
        result = frozenset(base - PRESERVED_WORDS)
        self._cached_stopwords = result
        return result

    def _get_normalizer(self):
        if self.normalization == "stem":
            stemmer = getattr(self, "_cached_stemmer", None)
            if stemmer is None:
                stemmer = PorterStemmer()
                self._cached_stemmer = stemmer
            return stemmer.stem
        if self.normalization == "lemma":
            lemmatizer = getattr(self, "_cached_lemmatizer", None)
            if lemmatizer is None:
                ensure_nltk_resources()
                lemmatizer = WordNetLemmatizer()
                self._cached_lemmatizer = lemmatizer
            return lemmatizer.lemmatize
        return None

    def clean_and_tokenize(self, text: str) -> List[str]:
        """Preprocess a single email string into normalized tokens."""
        if not isinstance(text, str):
            text = "" if text is None else str(text)

        processed = text.lower()

        if self.preserve_indicators:
            processed = URL_PATTERN.sub(" urltoken ", processed)
            processed = EMAIL_PATTERN.sub(" emailtoken ", processed)
            processed = CURRENCY_PATTERN.sub(" currencytoken ", processed)
            processed = PERCENT_PATTERN.sub(" percenttoken ", processed)
            processed = NUMBER_PATTERN.sub(" numbertoken ", processed)
            processed = EXCLAMATION_PATTERN.sub(" exclamationtoken ", processed)
        else:
            processed = URL_PATTERN.sub(" ", processed)
            processed = EMAIL_PATTERN.sub(" ", processed)

        processed = NON_ALNUM_PATTERN.sub(" ", processed)
        processed = WHITESPACE_PATTERN.sub(" ", processed).strip()

        tokens = tokenize_text(processed)
        stop_words = self._get_stopwords()
        normalizer = self._get_normalizer()

        norm_cache = getattr(self, "_norm_cache", None)
        if norm_cache is None:
            norm_cache = {}
            self._norm_cache = norm_cache

        cleaned_tokens: List[str] = []
        for token in tokens:
            if len(token) < self.min_token_length:
                continue
            if token in stop_words:
                continue
            if normalizer is not None:
                mapped = norm_cache.get(token)
                if mapped is None:
                    mapped = normalizer(token)
                    if len(norm_cache) < 50000:
                        norm_cache[token] = mapped
                token = mapped
            cleaned_tokens.append(token)

        return cleaned_tokens

    def __getstate__(self):
        # Drop transient runtime caches before pickling with joblib
        state = self.__dict__.copy()
        for key in ("_cached_stopwords", "_cached_stemmer", "_cached_lemmatizer", "_norm_cache"):
            state.pop(key, None)
        return state

    def preprocess_text(self, text: str) -> str:
        """Return space-joined normalized tokens for vectorizers."""
        return " ".join(self.clean_and_tokenize(text))

    def fit(self, X: Iterable[str], y=None):
        """Stateless transformer; ensures NLTK corpora are ready."""
        ensure_nltk_resources()
        return self

    def transform(self, X: Iterable[str]) -> List[str]:
        """Transform an iterable of raw email strings into preprocessed strings."""
        return [self.preprocess_text(doc) for doc in X]
