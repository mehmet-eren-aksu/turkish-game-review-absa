"""Natural-distribution audit: how far are the model's category shares from Fable's on a plain
random sample of recent reviews (src/audit_sample.py, labels in data/labels/fable_audit.jsonl)?

Both sides are measured on the very same reviews, so every gap is model error, not sampling.
The reference is Fable (the teacher), not a human: this measures what the student loses, not
whether the teacher is right (that is what Eren's gold set is for).

Writes data/aggregates/audit_natural.json (numbers only):
- per class: Fable count, model count, their ratio (model / Fable, with a bootstrap interval),
  precision / recall / F1 of the model against Fable;
- per game: share of each class by Fable and by the model;
- Dream Games vs Peak (plain mean of each studio's games): the difference by Fable with a 95%
  interval and the difference the model gives on the same reviews.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, precision_recall_fscore_support

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aggregate import merged_columns, wilson  # noqa: E402
from dataset import SEED, to_matrix  # noqa: E402
from scrape import ROOT, load_config  # noqa: E402

LABELS = ROOT / "data" / "labels" / "fable_audit.jsonl"
PRED_DIR = ROOT / "data" / "predictions"
N_BOOT = 2000
MIN_RATIO_SUPPORT = 20  # classes rarer than this in the sample get no ratio interval


def interval(values: np.ndarray) -> list[float]:
    return [round(float(x), 3) for x in np.nanpercentile(values, [2.5, 97.5])]


def studio_diff(share: dict[str, np.ndarray], n: dict[str, int], studios: dict[str, list[str]]) -> np.ndarray:
    mean = {s: np.mean([share[g] for g in gs], axis=0) for s, gs in studios.items()}
    return mean["Dream Games"] - mean["Peak"]


def main() -> None:
    cfg = load_config()
    rows = [json.loads(line) for line in LABELS.read_text(encoding="utf-8").splitlines() if line.strip()]
    meta = json.loads((ROOT / "models" / "berturk" / "classes.json").read_text(encoding="utf-8"))
    classes = meta["classes"]
    examples = [{"review_id": r["review_id"], "game": r["game"],
                 "combos": sorted({f"{l['cat']}/{l['pol']}" for l in r["labels"]})} for r in rows]
    y = to_matrix(examples, classes).astype(bool)  # pairs outside the class list fold into "diger"
    games = sorted({e["game"] for e in examples}, key=list(cfg["games"]).index)
    pred = pd.concat([pd.read_parquet(PRED_DIR / f"{g}.parquet") for g in games]).set_index("review_id")
    ids = [e["review_id"] for e in examples]
    missing = [i for i in ids if i not in pred.index]
    if missing:
        sys.exit(f"{len(missing)} audit reviews have no model prediction: rerun src/infer.py")
    p = pred.loc[ids, classes].to_numpy(dtype=bool)
    game = np.array([e["game"] for e in examples])
    unsure = np.array([bool(r.get("unsure")) for r in rows])
    rng = np.random.default_rng(SEED)
    boot = [rng.integers(0, len(y), len(y)) for _ in range(N_BOOT)]

    f1 = precision_recall_fscore_support(y, p, average=None, zero_division=0)[2]  # model classes only
    supported = [j for j in range(len(classes)) if y[:, j].sum() >= MIN_RATIO_SUPPORT]
    scores = {
        "micro_f1": round(float(f1_score(y, p, average="micro", zero_division=0)), 4),
        "micro_f1_ci": interval(np.array([f1_score(y[b], p[b], average="micro", zero_division=0) for b in boot])),
        "macro_f1_all_classes": round(float(f1.mean()), 4),
        "macro_f1_supported": round(float(f1[supported].mean()), 4),
        "supported_classes": len(supported), "min_support": MIN_RATIO_SUPPORT,
        "exact_match": round(float((y == p).all(axis=1).mean()), 4),
        "micro_f1_without_unsure": round(float(f1_score(y[~unsure], p[~unsure], average="micro",
                                                        zero_division=0)), 4),
    }

    # Per-class numbers also cover the reporting-only merged classes (aggregate.MERGED).
    ym, ids = merged_columns(y, classes)
    pm, _ = merged_columns(p, classes)
    y, p, classes = np.hstack([y, ym]), np.hstack([p, pm]), classes + ids
    prec, rec, f1, _ = precision_recall_fscore_support(y, p, average=None, zero_division=0)
    per_class = {}
    for j, c in enumerate(classes):
        ny, npred = int(y[:, j].sum()), int(p[:, j].sum())
        entry = {"fable": ny, "model": npred, "ratio": round(npred / ny, 3) if ny else None,
                 "precision": round(float(prec[j]), 3), "recall": round(float(rec[j]), 3),
                 "f1": round(float(f1[j]), 3)}
        if ny >= MIN_RATIO_SUPPORT:
            entry["ratio_ci"] = interval(np.array(
                [p[b, j].sum() / y[b, j].sum() if y[b, j].sum() else np.nan for b in boot]))
        per_class[c] = entry

    n = {g: int((game == g).sum()) for g in games}
    share_f = {g: y[game == g].mean(axis=0) for g in games}
    share_m = {g: p[game == g].mean(axis=0) for g in games}
    per_game = {g: {"n": n[g], "shares": {c: {"fable": round(float(share_f[g][j]), 4),
                                               "model": round(float(share_m[g][j]), 4)}
                                          for j, c in enumerate(classes)}} for g in games}

    studios: dict[str, list[str]] = {}
    for g in games:
        studios.setdefault(cfg["games"][g]["studio"], []).append(g)
    d_f, d_m = studio_diff(share_f, n, studios), studio_diff(share_m, n, studios)
    studio = {}
    for j, c in enumerate(classes):
        # Standard error from each game's Wilson interval (same rule as aggregate.py), games independent.
        var = 0.0
        for gs in studios.values():
            for g in gs:
                lo, hi = wilson(float(share_f[g][j]), n[g])
                var += ((hi - lo) / (2 * 1.96)) ** 2 / len(gs) ** 2
        se = math.sqrt(var)
        studio[c] = {"diff_fable": round(float(d_f[j]), 4),
                     "diff_fable_ci": [round(float(d_f[j] - 1.96 * se), 4), round(float(d_f[j] + 1.96 * se), 4)],
                     "diff_model": round(float(d_m[j]), 4),
                     "fable_ci_excludes_zero": bool(abs(d_f[j]) > 1.96 * se),
                     "same_sign": bool(np.sign(d_f[j]) == np.sign(d_m[j]))}

    counts = json.loads((ROOT / "data" / "aggregates" / "audit_sample_counts.json").read_text(encoding="utf-8"))
    out = {"reference": "Fable 5.2 labels (teacher), not human labels",
           "sample": {"reviews": len(rows), "unsure": int(unsure.sum()), "window_days": counts["window_days"],
                      "ref_date": counts["ref_date"], "per_game": n,
                      "note": "random draw of recent reviews, not balanced by star; texts in the gold "
                              "pool or the Fable pool were skipped"},
           "labels_per_review": {"fable": round(float(y.sum(axis=1).mean()), 3),
                                 "model": round(float(p.sum(axis=1).mean()), 3)},
           "scores": scores, "classes": per_class, "games": per_game,
           "studios": {"members": studios, "dream_minus_peak": studio}}
    (ROOT / "data" / "aggregates" / "audit_natural.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"reviews={len(rows)} unsure={int(unsure.sum())} labels/review fable={out['labels_per_review']['fable']} "
          f"model={out['labels_per_review']['model']}")
    print(f"micro_f1={scores['micro_f1']} {scores['micro_f1_ci']} macro_f1(support>={MIN_RATIO_SUPPORT})="
          f"{scores['macro_f1_supported']} exact_match={scores['exact_match']}")
    print("class | fable | model | ratio [ci] | P | R | F1")
    for c, e in sorted(per_class.items(), key=lambda kv: -kv[1]["fable"]):
        print(f"{c} | {e['fable']} | {e['model']} | {e['ratio']} {e.get('ratio_ci', '')} | "
              f"{e['precision']} | {e['recall']} | {e['f1']}")
    print("Dream - Peak, percentage points: class | Fable [ci] | model")
    for c, e in sorted(studio.items(), key=lambda kv: -abs(kv[1]["diff_fable"])):
        lo, hi = e["diff_fable_ci"]
        print(f"{c} | {100 * e['diff_fable']:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}] | {100 * e['diff_model']:+.1f}"
              + ("  *" if e["fable_ci_excludes_zero"] else ""))


if __name__ == "__main__":
    main()
