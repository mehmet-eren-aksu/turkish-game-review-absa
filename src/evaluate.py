"""Stages 5 and 7: score the models against Eren's gold labels, with bootstrap confidence intervals.

  python src/evaluate.py         needs data/labels/gold_puzzle.jsonl (and gold_okey.jsonl for Stage 7)
  python src/evaluate.py --val   pipeline check: the validation split stands in for the gold set
                                 (reference = Fable labels, so this is NOT the real result)

Comparisons on each gold set (puzzle = Stage 5, okey = Stage 7):
  berturk_vs_eren   student accuracy          baseline_vs_eren   baseline accuracy
  fable_vs_eren     teacher accuracy          berturk_vs_fable   student-teacher agreement
The two Fable comparisons need data/labels/fable_gold.jsonl (Fable's own labels for the gold
reviews, written without seeing Eren's); they are skipped while that file is missing.

Definitions that are easy to get wrong:
- All scores above use the model's classes; a pair outside them is folded into "diger" on both
  sides, exactly as in training. Two different rare pairs therefore count as agreement, which
  flatters the teacher, so fable_vs_eren_all_pairs repeats that comparison without folding and
  reference_pairs_outside_classes says how many gold labels were folded (matters most on Okey).
- Distillation loss = F1(Fable vs Eren) - F1(BERTurk vs Eren): what the student loses against
  the human reference. berturk_vs_fable is an agreement score (higher = closer to the teacher),
  not a loss.
- Rows Eren marked unsure stay in the main scores; *_sure_only repeats them without those rows.
- A label that is absent from both reference and prediction has no F1 (null), and the Okey
  per-label drop is only reported for labels that occur in both gold sets.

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
OKEY = "okey_101_plus"


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def combos(row: dict) -> list[str]:
    return sorted({f"{l['cat']}/{l['pol']}" for l in row["labels"]})


def load_gold(path: Path, pool_game: dict[str, str], want_okey: bool) -> tuple[dict, set]:
    """Gold labels as {review_id: pairs} plus the ids marked unsure. Stops on anything that would
    silently distort the scores: unknown ids, repeated ids, a review in the wrong file, or a
    category/polarity outside the taxonomy (it would be folded into "diger" unnoticed)."""
    from aggregate import CAT_NAMES, POL_NAMES

    rows = read_jsonl(path)
    ids = [r["review_id"] for r in rows]
    problems = []
    if len(set(ids)) != len(ids):
        problems.append(f"{len(ids) - len(set(ids))} repeated review_id")
    unknown = [i for i in ids if i not in pool_game]
    if unknown:
        problems.append(f"{len(unknown)} review_id not in the gold pool")
    wrong = [i for i in ids if i in pool_game and (pool_game[i] == OKEY) != want_okey]
    if wrong:
        problems.append(f"{len(wrong)} reviews belong to the other gold file")
    bad = sorted({f"{l.get('cat')}/{l.get('pol')}" for r in rows for l in r["labels"]
                  if l.get("cat") not in CAT_NAMES or l.get("pol") not in POL_NAMES})
    if bad:
        problems.append(f"labels outside the taxonomy: {bad}")
    empty = sum(1 for r in rows if not r["labels"])
    if empty:
        problems.append(f"{empty} rows without any label")
    if problems:
        raise SystemExit(f"{path.name}: " + "; ".join(problems))
    return {r["review_id"]: combos(r) for r in rows}, {r["review_id"] for r in rows if r.get("unsure")}


def check_no_leak(pool: list[dict]) -> None:
    """The gold reviews (by id and by text) must not be among the reviews the models were trained on."""
    from clean import text_key
    from dataset import LABELS, POOL

    trained = {r["review_id"] for r in read_jsonl(LABELS)}
    train_text = {text_key(r["content"]) for r in read_jsonl(POOL) if r["review_id"] in trained}
    by_id = sum(1 for r in pool if r["review_id"] in trained)
    by_text = sum(1 for r in pool if text_key(r["content"]) in train_text)
    if by_id or by_text:
        raise SystemExit(f"gold set is not clean: {by_id} gold review ids and {by_text} gold texts "
                         "are also in the Fable-labeled training data")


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


def score(y: np.ndarray, p: np.ndarray, classes: list[str], seed: int = SEED, per_label: bool = True) -> dict:
    """F1 with a row bootstrap. Calls with the same seed and number of rows draw the same
    resamples, so the "_boot" arrays of two comparisons on one gold set are paired."""
    y, p = y.astype(bool), p.astype(bool)
    per, micro, macro = f1_scores(y, p)
    rng = np.random.default_rng(seed)
    boot = np.array([f1_scores(y[i], p[i])[1:] for i in
                     (rng.integers(0, len(y), len(y)) for _ in range(BOOTSTRAP))])
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    out = {
        "n": int(len(y)),
        "micro_f1": round(micro, 4), "micro_f1_ci": [round(float(lo[0]), 4), round(float(hi[0]), 4)],
        "macro_f1": round(macro, 4), "macro_f1_ci": [round(float(lo[1]), 4), round(float(hi[1]), 4)],
        "macro_f1_labels": int(((y | p).any(axis=0)).sum()),
        "_boot": boot,
    }
    if per_label:
        # Reporting-only merged classes (aggregate.MERGED) get a per-label row too; the overall
        # scores above stay on the model's own classes.
        from aggregate import merged_columns
        ym, ids = merged_columns(y, classes)
        pm, _ = merged_columns(p, classes)
        y, p, classes = np.hstack([y, ym]), np.hstack([p, pm]), classes + ids
        per = f1_scores(y, p)[0]
        # f1 is null when the label is in neither the reference nor the prediction (undefined).
        out["per_label"] = {c: {"f1": round(float(per[j]), 3) if (y[:, j].any() or p[:, j].any()) else None,
                                "support": int(y[:, j].sum()), "predicted": int(p[:, j].sum())}
                            for j, c in enumerate(classes)}
    return out


def diff_ci(a: np.ndarray, b: np.ndarray) -> list[list[float]]:
    """95% interval of a - b for [micro, macro] from two bootstrap arrays."""
    lo, hi = np.percentile(a - b, [2.5, 97.5], axis=0)
    return [[round(float(lo[k]), 4), round(float(hi[k]), 4)] for k in (0, 1)]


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
            ref_name: str, unsure: set | None = None, seed: int = SEED) -> dict:
    classes, preds = model_predictions(texts)
    as_matrix = lambda labels: to_matrix([{"combos": labels[i]} for i in ids], classes).astype(bool)  # noqa: E731
    y = as_matrix(reference)
    out = {"set": name, "reference": ref_name, "classes": classes,
           f"berturk_vs_{ref_name}": score(y, preds["berturk"], classes, seed),
           f"baseline_vs_{ref_name}": score(y, preds["baseline"], classes, seed)}
    if ref_name != "eren":   # validation check: the reference already is Fable
        return out

    known = set(classes)
    outside = [c for i in ids for c in reference[i] if c not in known]
    out["reference_pairs_outside_classes"] = {
        "labels": len(outside), "reviews": sum(1 for i in ids if any(c not in known for c in reference[i])),
        "reference_labels_total": sum(len(reference[i]) for i in ids),
        "pairs": dict(sorted(((c, outside.count(c)) for c in set(outside)), key=lambda kv: (-kv[1], kv[0]))),
    }
    sure = np.array([i not in (unsure or set()) for i in ids])
    out["eren_unsure_reviews"] = int((~sure).sum())
    partial = sure.any() and not sure.all()
    if partial:
        out["berturk_vs_eren_sure_only"] = score(y[sure], preds["berturk"][sure], classes, seed, per_label=False)

    missing = [i for i in ids if i not in (fable or {})]
    if fable is None or missing:
        out["missing"] = (f"Fable labels for {len(missing) if fable is not None else len(ids)} of these reviews "
                          "(data/labels/fable_gold.jsonl): teacher accuracy and distillation loss skipped")
        return out
    yf = as_matrix(fable)
    out["fable_vs_eren"] = score(y, yf, classes, seed)
    out["berturk_vs_fable"] = score(yf, preds["berturk"], classes, seed)
    if partial:
        out["fable_vs_eren_sure_only"] = score(y[sure], yf[sure], classes, seed, per_label=False)
    # Teacher accuracy without folding: every pair either labeler used is its own label.
    pairs = sorted({c for i in ids for c in reference[i] + fable[i]})
    full = lambda labels: np.array([[c in labels[i] for c in pairs] for i in ids], dtype=bool)  # noqa: E731
    out["fable_vs_eren_all_pairs"] = score(full(reference), full(fable), pairs, seed, per_label=False)
    # Distillation loss: what the student loses against Eren compared with its teacher (paired bootstrap).
    t, s_ = out["fable_vs_eren"], out["berturk_vs_eren"]
    ci = diff_ci(t["_boot"], s_["_boot"])
    out["distillation"] = {
        "definition": "F1(Fable vs Eren) - F1(BERTurk vs Eren), model classes; positive = student is worse",
        "micro_f1_loss": round(t["micro_f1"] - s_["micro_f1"], 4), "micro_f1_loss_ci": ci[0],
        "macro_f1_loss": round(t["macro_f1"] - s_["macro_f1"], 4), "macro_f1_loss_ci": ci[1],
        "agreement_with_teacher_micro_f1": out["berturk_vs_fable"]["micro_f1"],
        "agreement_with_teacher_macro_f1": out["berturk_vs_fable"]["macro_f1"],
    }
    return out


def strip_private(obj):
    if isinstance(obj, dict):
        return {k: strip_private(v) for k, v in obj.items() if not k.startswith("_")}
    return obj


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
        pool = read_jsonl(args.pool)
        check_no_leak(pool)
        text = {r["review_id"]: r["content"] for r in pool}
        pool_game = {r["review_id"]: r["game"] for r in pool}
        fable_path = args.gold_dir / "fable_gold.jsonl"
        fable = {r["review_id"]: combos(r) for r in read_jsonl(fable_path)} if fable_path.exists() else None
        for k, name in enumerate(("puzzle", "okey")):
            path = args.gold_dir / f"gold_{name}.jsonl"
            if not path.exists():
                results[name] = {"missing": f"{path.name} not found"}
                continue
            gold, unsure = load_gold(path, pool_game, want_okey=name == "okey")
            ids = [i for i in text if i in gold]   # pool order, independent of the export order
            # Different seeds per set: the two gold sets are independent samples.
            results[name] = compare(name, ids, [text[i] for i in ids], gold, fable, "eren", unsure, SEED + k)
            expected = sum(1 for g in pool_game.values() if (g == OKEY) == (name == "okey"))
            results[name]["gold_pool_reviews"] = expected
            results[name]["gold_pool_reviews_not_labeled"] = expected - len(ids)
            if expected != len(ids):
                results[name]["warning"] = (f"partial gold set: {len(ids)} of {expected} reviews labeled; "
                                            "the remaining reviews are not a random subset, do not publish")
        # Stage 7: how much does the student lose on the unseen genre?
        if all("berturk_vs_eren" in results.get(k, {}) for k in ("puzzle", "okey")):
            pz, ok = results["puzzle"]["berturk_vs_eren"], results["okey"]["berturk_vs_eren"]
            ci = diff_ci(pz["_boot"], ok["_boot"])
            # Per-label drop only where the label occurs in both gold sets; a label Okey reviewers
            # never raise is not a collapse.
            both = [c for c in pz["per_label"] if pz["per_label"][c]["support"] and ok["per_label"][c]["support"]]
            mean = lambda b: float(np.mean([b["per_label"][c]["f1"] for c in both])) if both else 0.0  # noqa: E731
            results["generalization"] = {
                "macro_f1_drop": round(pz["macro_f1"] - ok["macro_f1"], 4), "macro_f1_drop_ci": ci[1],
                "micro_f1_drop": round(pz["micro_f1"] - ok["micro_f1"], 4), "micro_f1_drop_ci": ci[0],
                "note": "macro_f1 of each set averages the labels present in that set; "
                        "macro_f1_common_labels uses the same labels on both sides",
                "macro_f1_common_labels": {"labels": len(both), "puzzle": round(mean(pz), 4), "okey": round(mean(ok), 4),
                                           "drop": round(mean(pz) - mean(ok), 4)},
                "per_label_f1_drop": {c: (round(pz["per_label"][c]["f1"] - ok["per_label"][c]["f1"], 3) if c in both else None)
                                      for c in pz["per_label"]},
                "per_label_support": {c: [pz["per_label"][c]["support"], ok["per_label"][c]["support"]]
                                      for c in pz["per_label"]},
            }
        out = args.out or ROOT / "data" / "aggregates" / "evaluation.json"

    results = strip_private(results)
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
        for key in ("missing", "warning"):
            if key in block:
                print(f"{name} | {key}: {block[key]}")
        if "reference_pairs_outside_classes" in block:
            o = block["reference_pairs_outside_classes"]
            print(f"{name} | gold labels outside the model classes (scored as diger): {o['labels']} of "
                  f"{o['reference_labels_total']}, in {o['reviews']} reviews | unsure rows: {block['eren_unsure_reviews']}")
        if "distillation" in block:
            d = block["distillation"]
            print(f"{name} | distillation loss: micro {d['micro_f1_loss']:.3f} {d['micro_f1_loss_ci']}, "
                  f"macro {d['macro_f1_loss']:.3f} {d['macro_f1_loss_ci']}")
    if "generalization" in results:
        g = results["generalization"]
        print(f"okey vs puzzle: macro-F1 drop {g['macro_f1_drop']:.3f} {g['macro_f1_drop_ci']}, micro-F1 drop "
              f"{g['micro_f1_drop']:.3f} {g['micro_f1_drop_ci']}, common-label macro drop "
              f"{g['macro_f1_common_labels']['drop']:.3f} ({g['macro_f1_common_labels']['labels']} labels)")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
