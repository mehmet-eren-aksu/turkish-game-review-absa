"""Upgrade 2: how consistent is the teacher (Fable) with itself?

  python src/consistency.py select WORKDIR   pick 200 labeled reviews, balanced over games (seed 42),
                                             and write WORKDIR/reviews.txt (number|game|text) plus a
                                             copy of the taxonomy. No labels are written there.
  python src/consistency.py collect WORKDIR  turn WORKDIR/labels.jsonl (written by a separate,
                                             isolated labeling process) into data/labels/fable_relabel.jsonl
  python src/consistency.py score            compare the two rounds: Cohen's kappa per label,
                                             exact-match rate, most inconsistent categories

The second round is labeled by a fresh process that sees only the text and the taxonomy.
"""
from __future__ import annotations

import collections
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrape import ROOT, load_config  # noqa: E402

LABELS = ROOT / "data" / "labels" / "fable_labels.jsonl"
RELABEL = ROOT / "data" / "labels" / "fable_relabel.jsonl"
POOL = ROOT / "data" / "samples" / "fable_pool.jsonl"
PICK = ROOT / "data" / "samples" / "relabel_pool.jsonl"
OUT = ROOT / "data" / "aggregates" / "fable_consistency.json"
TAXONOMY = ROOT / "plan" / "taxonomy.md"
SEED = 42
N = 200


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def cmd_select(workdir: Path) -> None:
    games = [g for g, info in load_config()["games"].items() if info["role"] == "main"]
    by_game = collections.defaultdict(list)
    for r in read_jsonl(LABELS):
        by_game[r["game"]].append(r["review_id"])
    rng = np.random.default_rng(SEED)
    base, extra = divmod(N, len(games))
    picked = []
    for i, g in enumerate(games):
        ids = sorted(by_game[g])
        picked += [(g, rid) for rid in rng.choice(ids, size=base + (1 if i < extra else 0), replace=False)]
    order = rng.permutation(len(picked))  # mix games so the labeler does not see them in blocks
    picked = [picked[i] for i in order]
    text = {r["review_id"]: r["content"] for r in read_jsonl(POOL)}

    PICK.write_text("".join(json.dumps({"n": n, "review_id": rid, "game": g}) + "\n"
                            for n, (g, rid) in enumerate(picked, 1)), encoding="utf-8")
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / "reviews.txt").write_text(
        "".join(f"{n}|{g}|{' '.join(text[rid].split())}\n" for n, (g, rid) in enumerate(picked, 1)), encoding="utf-8")
    shutil.copy(TAXONOMY, workdir / "taxonomy.md")
    print(f"picked={len(picked)} per_game={dict(collections.Counter(g for g, _ in picked))}")
    print(f"workdir files: {sorted(p.name for p in workdir.iterdir())}")


def cmd_collect(workdir: Path) -> None:
    from label_batch import load_schema

    schema = load_schema()
    pick = {r["n"]: r for r in read_jsonl(PICK)}
    rows, errors = {}, []
    for r in read_jsonl(workdir / "labels.jsonl"):
        n = r.get("n")
        if n not in pick or n in rows:
            errors.append(f"unknown or repeated number: {n}")
            continue
        labels = []
        for l in r.get("labels", []):
            cat, pol, sub = l.get("cat"), l.get("pol"), l.get("sub")
            if cat not in schema or pol not in schema[cat]["pols"]:
                errors.append(f"{n}: {cat}/{pol} not in schema")
                continue
            label = {"cat": cat, "pol": pol}
            if sub and sub in schema[cat]["subs"]:
                label["sub"] = sub
            labels.append(label)
        if not labels:
            errors.append(f"{n}: no valid labels")
        rows[n] = {"review_id": pick[n]["review_id"], "game": pick[n]["game"], "labels": labels,
                   "labeler": "fable-5.2", "round": 2}
    missing = sorted(set(pick) - set(rows))
    if missing:
        errors.append(f"missing numbers: {missing}")
    if errors:
        raise SystemExit("VALIDATION FAILED, nothing written:\n" + "\n".join(errors[:30]))
    RELABEL.write_text("".join(json.dumps(rows[n], ensure_ascii=False) + "\n" for n in sorted(rows)), encoding="utf-8")
    print(f"wrote {RELABEL.relative_to(ROOT)}: {len(rows)} reviews")


def kappa(a: np.ndarray, b: np.ndarray) -> float | None:
    """Cohen's kappa for two boolean vectors; None when neither round ever used the label."""
    po = float((a == b).mean())
    pe = float(a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean()))
    return None if pe >= 1 else round((po - pe) / (1 - pe), 3)


def agreement(first: list[set], second: list[set]) -> dict:
    labels = sorted(set().union(*first, *second))
    a = np.array([[l in s for l in labels] for s in first])
    b = np.array([[l in s for l in labels] for s in second])
    per = {}
    for j, l in enumerate(labels):
        per[l] = {"round1": int(a[:, j].sum()), "round2": int(b[:, j].sum()),
                  "both": int((a[:, j] & b[:, j]).sum()), "disagree": int((a[:, j] != b[:, j]).sum()),
                  "kappa": kappa(a[:, j], b[:, j])}
    inter = (a & b).sum(axis=1)
    union = (a | b).sum(axis=1)
    return {
        "exact_match_rate": round(float((a == b).all(axis=1).mean()), 3),
        "at_least_one_shared_rate": round(float((inter > 0).mean()), 3),
        "mean_jaccard": round(float((inter / np.maximum(union, 1)).mean()), 3),
        "pooled_kappa": kappa(a.ravel(), b.ravel()),
        "labels_per_review": [round(float(a.sum(axis=1).mean()), 2), round(float(b.sum(axis=1).mean()), 2)],
        "per_label": per,
    }


def cmd_score() -> None:
    first = {r["review_id"]: r["labels"] for r in read_jsonl(LABELS)}
    second = read_jsonl(RELABEL)
    ids = [r["review_id"] for r in second]
    pairs = lambda labels: {f"{l['cat']}/{l['pol']}" for l in labels}  # noqa: E731
    cats = lambda labels: {l["cat"] for l in labels}  # noqa: E731
    r1, r2 = [first[i] for i in ids], [r["labels"] for r in second]

    by_pair = agreement([pairs(x) for x in r1], [pairs(x) for x in r2])
    by_cat = agreement([cats(x) for x in r1], [cats(x) for x in r2])
    # Which category replaced which, in reviews where the two rounds disagree.
    swaps = collections.Counter()
    for x, y in zip(r1, r2):
        only1, only2 = cats(x) - cats(y), cats(y) - cats(x)
        for c1 in only1:
            for c2 in only2:
                swaps[f"{c1} -> {c2}"] += 1
        if only1 and not only2:
            swaps[" + ".join(sorted(only1)) + " -> (dropped)"] += 1
        if only2 and not only1:
            swaps["(added) -> " + " + ".join(sorted(only2))] += 1
    result = {"n": len(ids), "seed": SEED, "games": dict(collections.Counter(r["game"] for r in second)),
              "category_and_polarity": by_pair, "category_only": by_cat,
              "most_common_changes": dict(swaps.most_common(12))}
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"n={len(ids)} games={result['games']}")
    for name, block in (("category+polarity", by_pair), ("category only", by_cat)):
        print(f"{name}: exact_match={block['exact_match_rate']} shared>=1={block['at_least_one_shared_rate']} "
              f"jaccard={block['mean_jaccard']} pooled_kappa={block['pooled_kappa']} labels/review={block['labels_per_review']}")
    print("category | round1 | round2 | both | disagree | kappa")
    for c, v in sorted(by_cat["per_label"].items(), key=lambda kv: (kv[1]["kappa"] is None, kv[1]["kappa"] or 0)):
        print(f"{c} | {v['round1']} | {v['round2']} | {v['both']} | {v['disagree']} | {v['kappa']}")
    print("label (cat/pol) with >=5 uses | round1 | round2 | both | kappa")
    for c, v in sorted(by_pair["per_label"].items(), key=lambda kv: (kv[1]["kappa"] or 0)):
        if max(v["round1"], v["round2"]) >= 5:
            print(f"{c} | {v['round1']} | {v['round2']} | {v['both']} | {v['kappa']}")
    print("most common changes:", result["most_common_changes"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "select" and len(sys.argv) == 3:
        cmd_select(Path(sys.argv[2]))
    elif cmd == "collect" and len(sys.argv) == 3:
        cmd_collect(Path(sys.argv[2]))
    elif cmd == "score":
        cmd_score()
    else:
        raise SystemExit(__doc__)
