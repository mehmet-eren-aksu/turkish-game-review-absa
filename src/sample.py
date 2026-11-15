"""Stage 2/3 sampling: gold pool, Fable pool and discovery sample (seed=42).

Rules (plan.md):
- One review per text group everywhere, and a text never appears in both gold and Fable pool,
  also across games (so the same text cannot be in both training and test).
- Per puzzle game: first 20 reviews go to the gold pool, then the Fable pool takes
  min(200, what is left). The discovery sample is drawn from inside the Fable pool.
- Samples are balanced over star rating, and within each star over time quartiles. When a
  stratum runs out, the others fill the gap.

Outputs (git-ignored, contain review text): data/samples/gold_pool.jsonl,
data/samples/fable_pool.jsonl, data/samples/discovery_sample.jsonl.
Counts only: data/aggregates/sample_counts.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clean import text_key  # noqa: E402
from scrape import ROOT, load_config  # noqa: E402

SEED = 42
GOLD_PER_GAME = 20
POOL_PER_GAME = 200
DISCOVERY_PER_GAME = 57
OKEY_GOLD = 100
TIME_BINS = 4
FIELDS = ["review_id", "game", "score", "at", "thumbs_up", "app_version", "content"]

CLEAN_DIR = ROOT / "data" / "clean"
SAMPLE_DIR = ROOT / "data" / "samples"


def candidates(game: str) -> pd.DataFrame:
    """One review per text (the newest), in a deterministic order."""
    df = pd.read_parquet(CLEAN_DIR / f"{game}.parquet")
    df["key"] = df["content"].map(text_key)
    df = df.sort_values(["at", "review_id"], ascending=[False, True]).drop_duplicates("key")
    return df.sort_values("review_id").reset_index(drop=True)


def balanced_sample(df: pd.DataFrame, n: int, rng: np.random.Generator) -> pd.DataFrame:
    """Round-robin over (star, time quartile) strata so stars and periods are evenly covered."""
    if len(df) <= n:
        return df
    df = df.copy()
    df["tbin"] = df.groupby("score")["at"].transform(
        lambda s: (s.rank(method="first") * TIME_BINS / (len(s) + 1)).astype(int))
    strata = {k: list(rng.permutation(g.index.to_numpy()))
              for k, g in sorted(df.groupby(["tbin", "score"]), key=lambda kv: kv[0])}
    picked: list[int] = []
    while len(picked) < n:
        for idx in strata.values():
            if idx and len(picked) < n:
                picked.append(idx.pop())
    return df.loc[sorted(picked)].drop(columns="tbin")


def write_jsonl(df: pd.DataFrame, path: Path) -> None:
    out = df[FIELDS].copy()
    out["at"] = out["at"].astype(str)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out.to_dict("records")),
                    encoding="utf-8")


def main() -> None:
    cfg = load_config()
    games = [g for g, info in cfg["games"].items() if info["role"] == "main"]
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

    cands = {g: candidates(g) for g in games}
    used: set[str] = set()  # text keys already taken by any sample, across games
    gold, pool, disc, counts = [], [], [], {}

    # Gold first for every game, so no later pool can take a gold text.
    for i, g in enumerate(games):
        avail = cands[g][~cands[g]["key"].isin(used)]
        part = balanced_sample(avail, GOLD_PER_GAME, np.random.default_rng([SEED, i, 0]))
        used |= set(part["key"])
        gold.append(part)
        counts[g] = {"unique_texts": len(cands[g]), "gold": len(part)}

    for i, g in enumerate(games):
        avail = cands[g][~cands[g]["key"].isin(used)]
        part = balanced_sample(avail, min(POOL_PER_GAME, len(avail)), np.random.default_rng([SEED, i, 1]))
        used |= set(part["key"])
        pool.append(part)
        d = balanced_sample(part, DISCOVERY_PER_GAME, np.random.default_rng([SEED, i, 2]))
        disc.append(d)
        counts[g].update({
            "left_after_gold": len(avail), "fable_pool": len(part), "discovery": len(d),
            "pool_by_star": {str(k): int(v) for k, v in part["score"].value_counts().sort_index().items()},
        })

    # Generalization gold set (Okey), drawn last so the puzzle samples above never change.
    # It also skips every text already used, so no Okey test text is in the training pool.
    for j, g in enumerate(g for g, info in cfg["games"].items() if info["role"] == "generalization"):
        c = candidates(g)
        avail = c[~c["key"].isin(used)]
        part = balanced_sample(avail, OKEY_GOLD, np.random.default_rng([SEED, 100 + j, 0]))
        used |= set(part["key"])
        gold.append(part)
        counts[g] = {
            "unique_texts": len(c), "gold": len(part),
            "gold_by_star": {str(k): int(v) for k, v in part["score"].value_counts().sort_index().items()},
        }

    gold_df, pool_df, disc_df = (pd.concat(x, ignore_index=True) for x in (gold, pool, disc))
    # Mix games in the pool so every labeling batch of 100 covers all games.
    pool_df = pool_df.sample(frac=1, random_state=SEED).reset_index(drop=True)
    assert not set(gold_df["key"]) & set(pool_df["key"]), "a text is in both gold and Fable pool"
    assert gold_df["key"].is_unique and pool_df["key"].is_unique, "repeated text inside a sample"
    assert set(disc_df["review_id"]) <= set(pool_df["review_id"])

    write_jsonl(gold_df, SAMPLE_DIR / "gold_pool.jsonl")
    write_jsonl(pool_df, SAMPLE_DIR / "fable_pool.jsonl")
    write_jsonl(disc_df, SAMPLE_DIR / "discovery_sample.jsonl")
    (ROOT / "data" / "aggregates" / "sample_counts.json").write_text(
        json.dumps({"seed": SEED, "games": counts}, indent=2, ensure_ascii=False), encoding="utf-8")
    for g, c in counts.items():
        print(g, c)
    print(f"gold={len(gold_df)} fable_pool={len(pool_df)} discovery={len(disc_df)}")


if __name__ == "__main__":
    main()
