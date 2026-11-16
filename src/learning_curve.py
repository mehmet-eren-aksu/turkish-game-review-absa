"""Learning curve: validation scores of BERTurk trained on growing parts of the training set.

Reads the metrics written by `train_bert.py --train-size N` (model_berturk_curve_N.json) and by
the full run (model_berturk.json), writes data/aggregates/learning_curve.json (numbers only).
Every point is scored on the same frozen validation set and the same class list.

- micro_f1 / macro_f1: all classes, plain 0.5 threshold (no tuning on the validation set).
- macro_f1_supported: macro-F1 over classes with at least MIN_SUPPORT validation reviews; the
  plain macro-F1 is dominated by classes that have 0-3 validation reviews.
- *_tuned: per-label thresholds tuned on the validation set itself (optimistic).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGG = ROOT / "data" / "aggregates"
MIN_SUPPORT = 10


def point(path: Path, full: bool) -> dict:
    r = json.loads(path.read_text(encoding="utf-8"))
    out = {"train_size": r["train_size"], "full": full, "best_epoch": r["best_epoch"], "epochs_run": r["epochs_run"]}
    for key, suffix in (("val_at_0.5", ""), ("val_tuned_thresholds_optimistic", "_tuned")):
        s = r[key]
        sup = [v["f1"] for v in s["per_label"].values() if v["support"] >= MIN_SUPPORT]
        out["micro_f1" + suffix] = s["micro_f1"]
        out["macro_f1" + suffix] = s["macro_f1"]
        out["macro_f1_supported" + suffix] = round(sum(sup) / len(sup), 4)
    out["_classes"], out["_val"] = r["classes"], r["val_size"]
    return out


def main() -> None:
    files = sorted(AGG.glob("model_berturk_curve_*.json"), key=lambda p: int(p.stem.rsplit("_", 1)[1]))
    points = [point(p, False) for p in files] + [point(AGG / "model_berturk.json", True)]
    classes, val = points[-1]["_classes"], points[-1]["_val"]
    same = [(p.pop("_classes"), p.pop("_val")) == (classes, val) for p in points]
    if not all(same):
        sys.exit("the curve points do not share one class list and validation set: retrain them")
    result = {"val_size": val, "n_classes": len(classes), "min_support": MIN_SUPPORT,
              "reference": "Fable labels on the frozen validation set", "points": points}
    (AGG / "learning_curve.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("train | micro | macro | macro(support>=%d) | micro tuned | best epoch" % MIN_SUPPORT)
    for p in points:
        print(f"{p['train_size']} | {p['micro_f1']} | {p['macro_f1']} | {p['macro_f1_supported']} | "
              f"{p['micro_f1_tuned']} | {p['best_epoch']}/{p['epochs_run']}")


if __name__ == "__main__":
    main()
