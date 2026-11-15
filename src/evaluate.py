"""Stages 5 and 7: score the models against Eren's gold labels, with bootstrap confidence intervals.

  python src/evaluate.py         needs data/labels/gold_puzzle.jsonl (and gold_okey.jsonl for Stage 7)
  python src/evaluate.py --val   pipeline check: the validation split stands in for the gold set
                                 (reference = Fable labels, so this is NOT the real result)

Comparisons on each gold set (puzzle = Stage 5, okey = Stage 7):
  berturk_vs_eren   student accuracy          baseline_vs_eren   baseline accuracy
  fable_vs_eren     teacher accuracy          berturk_vs_fable   distillation loss
The two Fable comparisons need data/labels/fable_gold.jsonl (Fable's own labels for the gold
reviews, written without seeing Eren's); they are skipped while that file is missing.

Output: data/aggregates/evaluation.json (or evaluation_val.json), numbers only.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dataset import ROOT, SEED, load_split, to_matrix  # noqa: E402

BOOTSTRAP = 1000


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def combos(row: dict) -> list[str]:
    return sorted({f"{l['cat']}/{l['pol']}" for l in row["labels"]})


def f1_scores(y: np.ndarray, p: np.ndarray) -> tuple[np.ndarray, float, float]:
    """Per-label F1, micro-F1 and macro-F1 for boolean matrices."""
    tp = (y & p).sum(axis=0).astype(float)
    fp = (~y & p).sum(axis=0).astype(float)
    fn = (y & ~p).sum(axis=0).astype(float)
    denom = 2 * tp + fp + fn
    per = np.divide(2 * tp, denom, out=np.zeros_like(tp), where=denom > 0)
    micro_den = 2 * tp.sum() + fp.sum() + fn.sum()
    # Macro-F1 averages only labels that occur in the reference or the prediction; a label that
    # is absent from both has no defined F1 and would otherwise count as a zero.
    seen = denom > 0
    return per, float(2 * tp.sum() / micro_den) if micro_den else 0.0, float(per[seen].mean()) if seen.any() else 0.0


def score(y: np.ndarray, p: np.ndarray, classes: list[str]) -> dict:
    y, p = y.astype(bool), p.astype(bool)
    per, micro, macro = f1_scores(y, p)
    rng = np.random.default_rng(SEED)
    boot = np.array([f1_scores(y[i], p[i])[1:] for i in
                     (rng.integers(0, len(y), len(y)) for _ in range(BOOTSTRAP))])
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    return {
        "n": int(len(y)),
        "micro_f1": round(micro, 4), "micro_f1_ci": [round(float(lo[0]), 4), round(float(hi[0]), 4)],
        "macro_f1": round(macro, 4), "macro_f1_ci": [round(float(lo[1]), 4), round(float(hi[1]), 4)],
        "per_label": {c: {"f1": round(float(per[j]), 3), "support": int(y[:, j].sum()),
                          "predicted": int(p[:, j].sum())} for j, c in enumerate(classes)},
    }


def model_predictions(texts: list[str]) -> tuple[list[str], dict[str, np.ndarray]]:
    """Predictions of BERTurk and the baseline in BERTurk's class order."""
    from infer import decide, load_model, predict_proba

    tok, model, device, classes, thresholds, max_len = load_model()
    preds = {"berturk": decide(predict_proba(texts, tok, model, device, max_len), thresholds)}
    base = joblib.load(ROOT / "models" / "baseline.joblib")
    if base["classes"] != classes:
        raise SystemExit("baseline and BERTurk were trained on different class lists; retrain the baseline")
    preds["baseline"] = decide(base["model"].predict_proba(texts), base["thresholds"])
    return classes, preds


def compare(name: str, ids: list[str], texts: list[str], reference: dict, fable: dict | None,
            ref_name: str) -> dict:
    classes, preds = model_predictions(texts)
    as_matrix = lambda labels: to_matrix([{"combos": labels[i]} for i in ids], classes).astype(bool)  # noqa: E731
    y = as_matrix(reference)
    out = {"set": name, "reference": ref_name, "classes": classes,
           f"berturk_vs_{ref_name}": score(y, preds["berturk"], classes),
           f"baseline_vs_{ref_name}": score(y, preds["baseline"], classes)}
    if fable is not None and all(i in fable for i in ids):
        yf = as_matrix(fable)
        out[f"fable_vs_{ref_name}"] = score(y, yf, classes)
        out["berturk_vs_fable"] = score(yf, preds["berturk"], classes)
    else:
        out["missing"] = "Fable labels for these reviews (data/labels/fable_gold.jsonl): teacher accuracy and distillation loss skipped"
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--val", action="store_true", help="use the validation split instead of the gold set")
    ap.add_argument("--gold-dir", type=Path, default=ROOT / "data" / "labels")
    ap.add_argument("--pool", type=Path, default=ROOT / "data" / "samples" / "gold_pool.jsonl")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    results = {}
    if args.val:
        _, val, _, _, _ = load_split()
        labels = {e["review_id"]: e["combos"] for e in val}
        results["val"] = compare("val", [e["review_id"] for e in val], [e["text"] for e in val],
                                 labels, None, "fable")
        results["note"] = ("Pipeline check on the validation split. Reference labels are Fable's, and the "
                           "thresholds and early stopping were tuned on these same reviews, so the scores are optimistic.")
        out = args.out or ROOT / "data" / "aggregates" / "evaluation_val.json"
    else:
        puzzle_path = args.gold_dir / "gold_puzzle.jsonl"
        if not puzzle_path.exists():
            raise SystemExit(f"{puzzle_path} is missing: Eren's gold labels are not here yet. "
                             "Use --val to test the pipeline.")
        text = {r["review_id"]: r["content"] for r in read_jsonl(args.pool)}
        fable_path = args.gold_dir / "fable_gold.jsonl"
        fable = {r["review_id"]: combos(r) for r in read_jsonl(fable_path)} if fable_path.exists() else None
        for name in ("puzzle", "okey"):
            path = args.gold_dir / f"gold_{name}.jsonl"
            if not path.exists():
                results[name] = {"missing": f"{path.name} not found"}
                continue
            gold = {r["review_id"]: combos(r) for r in read_jsonl(path)}
            ids = [i for i in gold if i in text]
            results[name] = compare(name, ids, [text[i] for i in ids], gold, fable, "eren")
            results[name]["gold_reviews_without_text"] = len(gold) - len(ids)
        # Stage 7: how much does the student lose on the unseen genre?
        if all("berturk_vs_eren" in results.get(k, {}) for k in ("puzzle", "okey")):
            pz, ok = results["puzzle"]["berturk_vs_eren"], results["okey"]["berturk_vs_eren"]
            results["generalization"] = {
                "macro_f1_drop": round(pz["macro_f1"] - ok["macro_f1"], 4),
                "micro_f1_drop": round(pz["micro_f1"] - ok["micro_f1"], 4),
                "per_label_f1_drop": {c: round(pz["per_label"][c]["f1"] - ok["per_label"][c]["f1"], 3)
                                      for c in pz["per_label"]},
            }
        out = args.out or ROOT / "data" / "aggregates" / "evaluation.json"

    out.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print("set | comparison | n | micro-F1 [95% CI] | macro-F1 [95% CI]")
    for name, block in results.items():
        if not isinstance(block, dict):
            continue
        for key, val in block.items():
            if isinstance(val, dict) and "micro_f1" in val:
                print(f"{name} | {key} | {val['n']} | {val['micro_f1']:.3f} [{val['micro_f1_ci'][0]:.3f}, "
                      f"{val['micro_f1_ci'][1]:.3f}] | {val['macro_f1']:.3f} [{val['macro_f1_ci'][0]:.3f}, "
                      f"{val['macro_f1_ci'][1]:.3f}]")
        if "missing" in block:
            print(f"{name} | skipped: {block['missing']}")
    if "generalization" in results:
        g = results["generalization"]
        print(f"okey vs puzzle: macro-F1 drop {g['macro_f1_drop']:.3f}, micro-F1 drop {g['micro_f1_drop']:.3f}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
