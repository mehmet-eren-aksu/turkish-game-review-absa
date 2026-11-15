"""Cleaning rules for raw reviews (plan.md, Stage 1).

Rows removed: duplicate review_id -> too short / emoji-only -> not Turkish.

Reviews with identical text but different review_id are KEPT: they are separate reviews and
count in the analysis. They are marked with dup_text_group (same value = same text, across all
games) so that the gold set, the Fable pool and the training data take one review per text.
"""
from __future__ import annotations

import argparse
import hashlib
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


def _nfkc(text: str) -> str:
    """Fold styled unicode letters (bold/italic math alphabets etc.) to plain ones."""
    return unicodedata.normalize("NFKC", text)


def normalize_text(text: str) -> str:
    return " ".join(_nfkc(text).lower().split())


def text_key(text: str) -> str:
    """Stable id of a review text; identical texts get the same key in every game."""
    return hashlib.sha1(normalize_text(text).encode("utf-8")).hexdigest()[:12]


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
    out = out.loc[out["content"].map(word_count) >= min_words]
    stats["short"] = n - len(out)

    # Detect language once per distinct text.
    n = len(out)
    keys = out["content"].map(text_key)
    first = out.assign(_key=keys).drop_duplicates("_key")
    verdict = dict(zip(first["_key"], first["content"].map(is_turkish)))
    keep = keys.map(verdict).astype(bool)
    out, keys = out.loc[keep], keys.loc[keep]
    stats["not_turkish"] = n - len(out)

    out = out.assign(dup_text_group=keys.where(keys.duplicated(keep=False), None))
    stats["clean"] = len(out)
    stats["unique_texts"] = int(keys.nunique())
    stats["dup_text_extra"] = stats["clean"] - stats["unique_texts"]
    return out.reset_index(drop=True), stats


def mark_global_groups(clean_dir: Path, games: list[str]) -> int:
    """Set dup_text_group on texts repeated anywhere, also across games. Returns shared-key count."""
    frames = {g: pd.read_parquet(clean_dir / f"{g}.parquet") for g in games if (clean_dir / f"{g}.parquet").exists()}
    keys = {g: f["content"].map(text_key) for g, f in frames.items()}
    all_keys = pd.concat(keys.values())
    repeated = set(all_keys[all_keys.duplicated(keep=False)])
    games_per_key = pd.concat([k.drop_duplicates() for k in keys.values()]).value_counts()
    for g, f in frames.items():
        f["dup_text_group"] = keys[g].where(keys[g].isin(repeated), None)
        f.to_parquet(clean_dir / f"{g}.parquet", index=False)
    return int((games_per_key > 1).sum())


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
    counts = counts.get("games", counts)

    for game in args.games:
        raw = pd.read_parquet(RAW_DIR / f"{game}__{country}.parquet")
        cleaned, stats = clean(raw, cfg["clean"]["min_words"])
        cleaned.to_parquet(clean_dir / f"{game}.parquet", index=False)
        stats["hit_cap"] = bool(stats["raw"] >= cap)
        stats["oldest"] = str(cleaned["at"].min())[:10] if len(cleaned) else None
        stats["newest"] = str(cleaned["at"].max())[:10] if len(cleaned) else None
        counts[game] = stats
        print(f"{game}: {stats}", flush=True)

    shared = mark_global_groups(clean_dir, list(cfg["games"]))
    counts = {g: counts[g] for g in cfg["games"] if g in counts}  # drop games no longer in config
    out_path.write_text(json.dumps({"texts_shared_across_games": shared, "games": counts},
                                   indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"texts shared across games: {shared}")


if __name__ == "__main__":
    main()
