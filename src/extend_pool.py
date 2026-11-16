"""Upgrade 1: extend the Fable pool to TARGET reviews per puzzle game (seed=42).

Existing pool rows and their order are kept; new reviews are appended (shuffled, so every
labeling batch mixes games). Rules are the same as in sample.py: one review per text, and no
text that is in the gold pool or already in the Fable pool (across games) is taken.
Games without enough reviews get as many as are left.

  python src/extend_pool.py [TARGET]     default 400
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clean import text_key  # noqa: E402
from sample import SAMPLE_DIR, SEED, balanced_sample, candidates, write_jsonl  # noqa: E402
from scrape import ROOT, load_config  # noqa: E402


def read_jsonl(path: Path) -> pd.DataFrame:
    return pd.DataFrame([json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()])


def main() -> None:
    target = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    cfg = load_config()
    games = [g for g, info in cfg["games"].items() if info["role"] == "main"]
    pool_path = SAMPLE_DIR / "fable_pool.jsonl"
    gold, pool = read_jsonl(SAMPLE_DIR / "gold_pool.jsonl"), read_jsonl(pool_path)
    used = set(gold["content"].map(text_key)) | set(pool["content"].map(text_key))
    have = pool["game"].value_counts().to_dict()

    new, counts = [], {}
    for i, g in enumerate(games):
        c = candidates(g)
        avail = c[~c["key"].isin(used)]
        need = max(0, target - have.get(g, 0))
        part = balanced_sample(avail, min(need, len(avail)), np.random.default_rng([SEED, i, 3]))
        used |= set(part["key"])
        new.append(part)
        counts[g] = {"before": have.get(g, 0), "added": len(part), "fable_pool": have.get(g, 0) + len(part),
                     "left_unused": len(avail) - len(part)}
        print(g, counts[g])

    new_df = pd.concat(new, ignore_index=True).sample(frac=1, random_state=SEED).reset_index(drop=True)
    assert not set(new_df["review_id"]) & (set(pool["review_id"]) | set(gold["review_id"]))
    assert new_df["key"].is_unique
    tmp = SAMPLE_DIR / "fable_pool_new.jsonl"
    write_jsonl(new_df, tmp)
    with open(pool_path, "a", encoding="utf-8") as f:
        f.write(tmp.read_text(encoding="utf-8"))
    tmp.unlink()
    (ROOT / "data" / "aggregates" / "pool_upgrade1_counts.json").write_text(
        json.dumps({"seed": SEED, "target_per_game": target, "added": len(new_df), "games": counts},
                   indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"added={len(new_df)} pool_total={len(pool) + len(new_df)}")


if __name__ == "__main__":
    main()
