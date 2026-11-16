"""Training data for Stage 4: Fable labels + pool text -> multi-label targets.

- Target classes are (category, polarity) pairs, written "cat/pol".
- 80/20 train/validation split, seed 42, stratified by game.
- A pair with fewer than MIN_COMBO training examples is folded into the single class "diger".
- Gold files are never read here.
"""
from __future__ import annotations

import collections
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import precision_recall_fscore_support
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / "data" / "labels" / "fable_labels.jsonl"
POOL = ROOT / "data" / "samples" / "fable_pool.jsonl"
VAL_IDS = ROOT / "data" / "labels" / "val_ids.json"
SEED = 42
VAL_FRAC = 0.2
MIN_COMBO = 15
OTHER = "diger"


def _read(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_examples() -> list[dict]:
    text = {r["review_id"]: r["content"] for r in _read(POOL)}
    return [
        {"review_id": r["review_id"], "game": r["game"], "text": text[r["review_id"]],
         "combos": sorted({f"{l['cat']}/{l['pol']}" for l in r["labels"]})}
        for r in _read(LABELS)
    ]


def split(examples: list[dict]) -> tuple[list[dict], list[dict]]:
    """Validation ids are frozen in data/labels/val_ids.json the first time this runs.

    Reviews labeled later (pool upgrades) therefore always go to training and every model is
    scored on the same validation reviews.
    """
    if VAL_IDS.exists():
        val_ids = set(json.loads(VAL_IDS.read_text(encoding="utf-8")))
        return ([e for e in examples if e["review_id"] not in val_ids],
                [e for e in examples if e["review_id"] in val_ids])
    train, val = train_test_split(examples, test_size=VAL_FRAC, random_state=SEED,
                                  stratify=[e["game"] for e in examples])
    VAL_IDS.write_text(json.dumps(sorted(e["review_id"] for e in val)), encoding="utf-8")
    return train, val


def build_classes(train: list[dict]) -> list[str]:
    counts = collections.Counter(c for e in train for c in e["combos"])
    kept = sorted(c for c, n in counts.items() if n >= MIN_COMBO and not c.startswith(OTHER + "/"))
    return kept + [OTHER]


def to_matrix(examples: list[dict], classes: list[str]) -> np.ndarray:
    index = {c: i for i, c in enumerate(classes)}
    y = np.zeros((len(examples), len(classes)), dtype=np.float32)
    for row, e in enumerate(examples):
        for c in e["combos"]:
            y[row, index.get(c, index[OTHER])] = 1.0
    return y


def load_split(train_size: int | None = None) -> tuple[list[dict], list[dict], list[str], np.ndarray, np.ndarray]:
    """train_size keeps only the first N training reviews (learning curve).

    Training reviews are in labeling order and the pool was shuffled before labeling, so a prefix
    is a random, game-mixed subset and smaller prefixes are nested in larger ones (the first 1,120
    are the training set from before upgrade 1). The class list always comes from the full
    training set, so every point of the curve is scored on the same classes.
    """
    train, val = split(load_examples())
    classes = build_classes(train)
    if train_size is not None:
        train = train[:train_size]
    return train, val, classes, to_matrix(train, classes), to_matrix(val, classes)


MIN_TUNE_SUPPORT = 10


def tune_thresholds(y: np.ndarray, prob: np.ndarray) -> np.ndarray:
    """Best F1 threshold per label. Tuned on the same data it is scored on, so optimistic.

    Labels with fewer than MIN_TUNE_SUPPORT positive examples keep 0.5: a threshold fitted to a
    handful of reviews is noise and can flood the full dataset with false positives.
    """
    grid = np.arange(0.10, 0.91, 0.05)
    best = np.full(y.shape[1], 0.5)
    for j in range(y.shape[1]):
        if y[:, j].sum() < MIN_TUNE_SUPPORT:
            continue
        scores = [precision_recall_fscore_support(y[:, j], prob[:, j] >= t, average="binary",
                                                  zero_division=0)[2] for t in grid]
        best[j] = float(grid[int(np.argmax(scores))])
    return best


def evaluate(y: np.ndarray, pred: np.ndarray, classes: list[str]) -> dict:
    p, r, f, s = precision_recall_fscore_support(y, pred, average=None, zero_division=0)
    micro = precision_recall_fscore_support(y, pred, average="micro", zero_division=0)
    return {
        "micro_f1": round(float(micro[2]), 4),
        "macro_f1": round(float(np.mean(f)), 4),
        "per_label": {c: {"precision": round(float(p[i]), 3), "recall": round(float(r[i]), 3),
                          "f1": round(float(f[i]), 3), "support": int(s[i])}
                      for i, c in enumerate(classes)},
    }
