"""Cleaning rules for raw reviews (plan.md, Stage 1).

Order: duplicate review_id -> duplicate text -> too short / emoji-only -> not Turkish.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

import pandas as pd
from lingua import Language, LanguageDetectorBuilder

MIN_WORDS = 4
AZ_ONLY_LETTERS = set("əqx")
AZ_RESCUE_MIN_TR_CONF = 0.20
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


def _nfkc(text: str) -> str:
    """Fold styled unicode letters (bold/italic math alphabets etc.) to plain ones."""
    return unicodedata.normalize("NFKC", text)


def word_count(text: str) -> int:
    return len(WORD_RE.findall(_nfkc(text)))


def is_turkish(text: str) -> bool:
    text = _nfkc(text)
    det = _detector()
    lang = det.detect_language_of(text)
    if lang == Language.TURKISH:
        return True
    # Short or typo-heavy Turkish is often tagged Azerbaijani. Keep it when Turkish is still
    # plausible and the text has none of the letters Azerbaijani uses but Turkish does not.
    # Threshold chosen by reading all Azerbaijani-tagged reviews of the count run (2026-11-15).
    if lang == Language.AZERBAIJANI and not (AZ_ONLY_LETTERS & set(text.lower())):
        return det.compute_language_confidence(text, Language.TURKISH) >= AZ_RESCUE_MIN_TR_CONF
    return False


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


def main() -> None:
    """Clean data/raw/{game}__{country}.parquet into data/clean/{game}.parquet and record counts."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from scrape import RAW_DIR, ROOT, load_config

    cfg = load_config()
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", nargs="*", default=list(cfg["games"]))
    args = ap.parse_args()

    country, cap = cfg["scrape"]["country"], cfg["scrape"]["full_stage_max"]
    clean_dir = ROOT / "data" / "clean"
    clean_dir.mkdir(parents=True, exist_ok=True)
    out_path = ROOT / "data" / "aggregates" / "clean_counts.json"
    counts = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}

    for game in args.games:
        raw = pd.read_parquet(RAW_DIR / f"{game}__{country}.parquet")
        cleaned, stats = clean(raw, cfg["clean"]["min_words"])
        cleaned.to_parquet(clean_dir / f"{game}.parquet", index=False)
        stats["hit_cap"] = bool(stats["raw"] >= cap)
        stats["oldest"] = str(cleaned["at"].min())[:10] if len(cleaned) else None
        stats["newest"] = str(cleaned["at"].max())[:10] if len(cleaned) else None
        counts[game] = stats
        print(f"{game}: {stats}", flush=True)

    counts = {g: counts[g] for g in cfg["games"] if g in counts}  # drop games no longer in config
    out_path.write_text(json.dumps(counts, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
