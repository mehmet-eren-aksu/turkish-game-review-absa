"""Natural-distribution audit sample (seed=42): recent reviews drawn at random, NOT balanced by star.

Why: the gold set, the Fable pool and the validation set are balanced over star ratings, so they
cannot tell how far the model's category shares are off on the reviews the dashboard actually
counts. This sample is a plain random draw from the last WINDOW_DAYS days of the four games in the
Dream Games vs Peak comparison. Fable labels it (label_batch.py ... --audit) and src/audit.py
compares the model's shares with Fable's on the very same reviews.

Rules:
- One review per text. Texts in the gold pool or the Fable pool are skipped: gold must stay
  untouched, and pool reviews were used to train or tune the model, so its predictions on them
  would look better than they are.
- Up to PER_GAME reviews per game; a game with fewer eligible reviews gives all of them.
- The labels never enter training (dataset.py reads fable_labels.jsonl only).

Outputs: data/samples/audit_pool.jsonl (git-ignored, has text) and counts only in
data/aggregates/audit_sample_counts.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clean import text_key  # noqa: E402
from extend_pool import read_jsonl  # noqa: E402
from sample import CLEAN_DIR, SAMPLE_DIR, SEED, write_jsonl  # noqa: E402
from scrape import ROOT, load_config  # noqa: E402

STUDIOS = ("Dream Games", "Peak")
WINDOW_DAYS = 365
PER_GAME = 150


def main() -> None:
    cfg = load_config()
    games = [g for g, info in cfg["games"].items() if info["role"] == "main" and info["studio"] in STUDIOS]
    out_path = SAMPLE_DIR / "audit_pool.jsonl"
    if out_path.exists():
        sys.exit(f"{out_path} already exists; labels may refer to it. Not overwritten.")
    frames = {g: pd.read_parquet(CLEAN_DIR / f"{g}.parquet") for g in cfg["games"]}
    ref = max(f["at"].max() for f in frames.values()).normalize()  # same reference day as aggregate.py
    used = set()
    for name in ("gold_pool.jsonl", "fable_pool.jsonl"):
        used |= set(read_jsonl(SAMPLE_DIR / name)["content"].map(text_key))

    parts, counts = [], {}
    for i, g in enumerate(games):
        df = frames[g]
        recent = df[(ref - df["at"]).dt.days <= WINDOW_DAYS].copy()
        recent["key"] = recent["content"].map(text_key)
        uniq = recent.sort_values(["at", "review_id"], ascending=[False, True]).drop_duplicates("key")
        avail = uniq[~uniq["key"].isin(used)].sort_values("review_id")
        part = avail.sample(n=min(PER_GAME, len(avail)), random_state=SEED + i)
        used |= set(part["key"])
        parts.append(part)
        counts[g] = {"recent_reviews": len(recent), "recent_unique_texts": len(uniq),
                     "skipped_in_gold_or_pool": len(uniq) - len(avail), "eligible": len(avail),
                     "sampled": len(part),
                     "sampled_by_star": {str(k): int(v) for k, v in part["score"].value_counts().sort_index().items()},
                     "eligible_by_star": {str(k): int(v) for k, v in avail["score"].value_counts().sort_index().items()}}
        print(g, counts[g])

    # Mix games so every labeling batch covers all four.
    pool = pd.concat(parts, ignore_index=True).sample(frac=1, random_state=SEED).reset_index(drop=True)
    assert pool["key"].is_unique and pool["review_id"].is_unique
    write_jsonl(pool, out_path)
    (ROOT / "data" / "aggregates" / "audit_sample_counts.json").write_text(
        json.dumps({"seed": SEED, "ref_date": str(ref)[:10], "window_days": WINDOW_DAYS,
                    "per_game": PER_GAME, "total": len(pool), "games": counts}, indent=2), encoding="utf-8")
    print(f"audit_pool={len(pool)}")


if __name__ == "__main__":
    main()
