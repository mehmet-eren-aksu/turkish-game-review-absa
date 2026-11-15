"""Stage 1 count run: how many clean Turkish reviews does each game have, per store country?

1. Fetch up to count_stage_max newest reviews from the primary country (lang=tr).
2. For games below min_clean_reviews after cleaning, also try the fallback countries.
3. Report clean counts per country and the unique total (deduplicated by review_id).

Writes counts only (no text) to data/aggregates/scrape_counts.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clean import clean  # noqa: E402
from scrape import ROOT, load_config, scrape_game  # noqa: E402

OUT_PATH = ROOT / "data" / "aggregates" / "scrape_counts.json"


def main() -> None:
    cfg = load_config()
    sc = cfg["scrape"]
    lang, primary, cap = sc["lang"], sc["country"], sc["count_stage_max"]
    threshold, min_words = sc["min_clean_reviews"], cfg["clean"]["min_words"]

    ap = argparse.ArgumentParser()
    ap.add_argument("--games", nargs="*", default=list(cfg["games"]))
    args = ap.parse_args()

    # Merge into the existing report so a single-game run does not erase the others.
    report = json.loads(OUT_PATH.read_text(encoding="utf-8"))["games"] if OUT_PATH.exists() else {}
    for game in args.games:
        info = cfg["games"][game]
        frames = {primary: scrape_game(game, info["app_id"], lang, primary, cap)}
        _, stats = clean(frames[primary], min_words)
        per_country = {primary: stats}
        print(f"{game} [{primary}]: raw={stats['raw']} clean={stats['clean']}", flush=True)

        if stats["clean"] < threshold:
            for country in sc["fallback_countries"]:
                frames[country] = scrape_game(game, info["app_id"], lang, country, cap)
                _, st = clean(frames[country], min_words)
                per_country[country] = st
                print(f"{game} [{country}]: raw={st['raw']} clean={st['clean']}", flush=True)

        # Union across countries: the same review can be served by several stores.
        union = pd.concat(frames.values(), ignore_index=True)
        raw_unique_ids = union["review_id"].nunique()
        union_clean, union_stats = clean(union, min_words)
        primary_ids = set(frames[primary]["review_id"])
        report[game] = {
            "countries": per_country,
            "union": union_stats,
            "raw_unique_ids": raw_unique_ids,
            "clean_not_in_primary": int((~union_clean["review_id"].isin(primary_ids)).sum()),
            "oldest_primary": str(frames[primary]["at"].min()) if len(frames[primary]) else None,
        }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(
        {"lang": lang, "cap_per_country": cap, "threshold": threshold, "games": report},
        indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {OUT_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
