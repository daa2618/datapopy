"""Fuzzy string matching using Snowball stemmer and SequenceMatcher.

Extracted from utils/strings_and_lists.py — keeps only the matching logic
needed by the core API client. NLTK is an optional dependency; if not
installed, stemmer-based search falls back to substring matching.
"""

from __future__ import annotations

from difflib import SequenceMatcher

try:
    from nltk.stem.snowball import SnowballStemmer

    _stemmer = SnowballStemmer("english")
except ImportError:
    _stemmer = None


def stem(word: str) -> str:
    """Stem a word using Snowball stemmer, or return lowercased word if nltk unavailable."""
    if _stemmer is not None:
        return _stemmer.stem(word)
    return word.lower()


def search_by_stem(search_list: list[str], query: str) -> list[str]:
    """Filter a list of strings by stemmed query match.

    Returns matching strings, or empty list if none match.
    """
    stemmed_query = stem(query)
    return [item for item in search_list if item and stemmed_query in stem(item)]


def best_match(search_list: list[str], query: str) -> str | None:
    """Find the string in search_list with highest similarity to query."""
    if not search_list:
        return None
    scores = [
        SequenceMatcher(None, item.lower(), query.lower()).ratio()
        for item in search_list
        if item
    ]
    if not scores:
        return None
    best_idx = scores.index(max(scores))
    return search_list[best_idx]


def search_by_similarity(
    search_list: list[str], query: str, threshold: float = 0.4
) -> list[str]:
    """Filter list by SequenceMatcher similarity score >= threshold."""
    results = []
    for item in search_list:
        if not item:
            continue
        score = SequenceMatcher(None, item.lower(), query.lower()).ratio()
        if score >= threshold:
            results.append(item)
    return results
