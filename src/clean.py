"""Cleaning rules for raw reviews (plan.md, Stage 1).

Order: duplicate review_id -> duplicate text -> too short / emoji-only -> not Turkish.
"""
from __future__ import annotations

import re
from functools import lru_cache

import pandas as pd
from lingua import Language, LanguageDetectorBuilder

MIN_WORDS = 4
WORD_RE = re.compile(r"[^\W\d_]+")  # runs of letters; emoji and digits do not count as words

# Candidate languages for detection. Play already filters by lang=tr, this catches the leftovers.
CANDIDATES = [
    Language.TURKISH, Language.ENGLISH, Language.GERMAN, Language.DUTCH, Language.FRENCH,
    Language.SPANISH, Language.ARABIC, Language.RUSSIAN, Language.AZERBAIJANI,
]


@lru_cache(maxsize=1)
def _detector():
    return LanguageDetectorBuilder.from_languages(*CANDIDATES).build()


def normalize_text(text: str) -> str:
    return " ".join(text.lower().split())


def word_count(text: str) -> int:
    return len(WORD_RE.findall(text))


def is_turkish(text: str) -> bool:
    return _detector().detect_language_of(text) == Language.TURKISH


def clean(df: pd.DataFrame, min_words: int = MIN_WORDS) -> tuple[pd.DataFrame, dict]:
    """Return the cleaned frame and a dict of how many rows each rule removed."""
    stats = {"raw": len(df)}

    out = df.drop_duplicates("review_id")
    stats["dup_id"] = len(df) - len(out)

    n = len(out)
    out = out.loc[~out["content"].map(normalize_text).duplicated()]
    stats["dup_text"] = n - len(out)

    n = len(out)
    out = out.loc[out["content"].map(word_count) >= min_words]
    stats["short"] = n - len(out)

    n = len(out)
    out = out.loc[out["content"].map(is_turkish)] if len(out) else out
    stats["not_turkish"] = n - len(out)

    stats["clean"] = len(out)
    return out.reset_index(drop=True), stats
