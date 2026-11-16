"""Helpers for Fable labeling batches (/etiketle). Never reads Eren's gold labels (gold_*.jsonl).

  python src/label_batch.py next              write the next 100 unlabeled Fable-pool reviews to
                                              data/samples/batch_view.txt (text only, no stars)
  python src/label_batch.py commit CODES.txt  turn compact codes into label rows, validate them
                                              against plan/taxonomy.md, append to fable_labels.jsonl

Add `--gold` as the last argument to label the gold-set reviews instead: reads
data/samples/gold_pool.jsonl (text only, no stars) and writes data/labels/fable_gold.jsonl, which
never enters training and is read only by src/evaluate.py.

Add `--audit` instead to label the natural-distribution audit sample (src/audit_sample.py):
reads data/samples/audit_pool.jsonl and writes data/labels/fable_audit.jsonl, which never enters
training either and is read only by src/audit.py.

Compact codes: whitespace-separated tokens `N:Xp[d],Xp[d]` where N is the number in the batch
view, X a category letter (LETTERS below), p the polarity (s/o/i) and d an optional 1-based index
into that category's sub list in plan/taxonomy.md. A `?` after N marks an unsure label.
Example: `12:Ts2,Ms1  13?:Go`
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POOL = ROOT / "data" / "samples" / "fable_pool.jsonl"
LABELS = ROOT / "data" / "labels" / "fable_labels.jsonl"
VIEW = ROOT / "data" / "samples" / "batch_view.txt"
STATE = ROOT / "data" / "samples" / "batch_state.json"
TMP = ROOT / "data" / "samples" / "batch_tmp.jsonl"
TAXONOMY = ROOT / "plan" / "taxonomy.md"
BATCH_SIZE = 100
LABELER = "fable-5.2"

LETTERS = {
    "T": "teknik", "O": "oynanis_icerik", "R": "reklam", "Y": "yaniltici_reklam",
    "Z": "zorluk_adalet", "M": "monetizasyon", "H": "hesap_destek", "C": "can_enerji",
    "E": "etkinlik_sosyal", "G": "genel", "D": "diger",
}
POLS = {"s": "sikayet", "o": "ovgu", "i": "istek"}
ALONE = {"genel", "diger"}


def load_schema() -> dict[str, dict]:
    """Parse the summary table of plan/taxonomy.md: id -> allowed polarities and subs."""
    schema = {}
    for line in TAXONOMY.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) >= 5 and re.fullmatch(r"`\w+`", cells[1]):
            schema[cells[1].strip("`")] = {
                "pols": [p.strip() for p in cells[2].split(",") if p.strip()],
                "subs": re.findall(r"`(\w+)`", cells[3]),
            }
    if not schema:
        raise SystemExit("plan/taxonomy.md has no summary table: Stage 2 is not finished")
    return schema


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def cmd_next() -> None:
    load_schema()
    done = read_jsonl(LABELS)
    labeled = {r["review_id"] for r in done}
    batch_no = max((r["batch"] for r in done), default=0) + 1
    todo = [r for r in read_jsonl(POOL) if r["review_id"] not in labeled][:BATCH_SIZE]
    VIEW.write_text("".join(f"{i}|{r['game']}|{' '.join(r['content'].split())}\n"
                            for i, r in enumerate(todo, 1)), encoding="utf-8")
    STATE.write_text(json.dumps({"batch": batch_no, "items": [[r["review_id"], r["game"]] for r in todo]}),
                     encoding="utf-8")
    print(f"batch={batch_no} reviews={len(todo)} already_labeled={len(labeled)} view={VIEW.relative_to(ROOT)}")


def cmd_commit(codes_path: Path) -> None:
    schema = load_schema()
    state = json.loads(STATE.read_text(encoding="utf-8"))
    items, batch_no = state["items"], state["batch"]
    errors, rows = [], {}

    for tok in codes_path.read_text(encoding="utf-8").split():
        m = re.fullmatch(r"(\d+)(\??):([A-Za-z0-9,]+)", tok)
        if not m:
            errors.append(f"bad token: {tok}")
            continue
        n, unsure = int(m.group(1)), bool(m.group(2))
        if n in rows or not 1 <= n <= len(items):
            errors.append(f"duplicate or out-of-range number: {n}")
            continue
        labels = []
        for code in m.group(3).split(","):
            c = re.fullmatch(r"([A-Z])([soi])(\d?)", code)
            if not c or c.group(1) not in LETTERS:
                errors.append(f"{n}: bad code {code}")
                continue
            cat, pol = LETTERS[c.group(1)], POLS[c.group(2)]
            if cat not in schema or pol not in schema[cat]["pols"]:
                errors.append(f"{n}: {cat}/{pol} not in schema")
                continue
            label = {"cat": cat, "pol": pol}
            if c.group(3):
                idx = int(c.group(3))
                if not 1 <= idx <= len(schema[cat]["subs"]):
                    errors.append(f"{n}: sub index {idx} not in schema for {cat}")
                    continue
                label["sub"] = schema[cat]["subs"][idx - 1]
            labels.append(label)
        cats = [l["cat"] for l in labels]
        if not labels:
            errors.append(f"{n}: no labels")
        if len(set(cats)) != len(cats):
            errors.append(f"{n}: a category is used twice")
        if len(cats) > 1 and ALONE & set(cats):
            errors.append(f"{n}: genel/diger must be the only label")
        row = {"review_id": items[n - 1][0], "game": items[n - 1][1], "labels": labels,
               "labeler": LABELER, "batch": batch_no}
        if unsure:
            row["unsure"] = True
        rows[n] = row

    missing = [n for n in range(1, len(items) + 1) if n not in rows]
    if missing:
        errors.append(f"missing numbers: {missing}")
    existing = {r["review_id"] for r in read_jsonl(LABELS)}
    ids = [r["review_id"] for r in rows.values()]
    if len(set(ids)) != len(ids) or existing & set(ids):
        errors.append("a review_id is repeated or already labeled")
    if errors:
        raise SystemExit("VALIDATION FAILED, nothing written:\n" + "\n".join(errors))

    ordered = [rows[n] for n in sorted(rows)]
    TMP.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ordered), encoding="utf-8")
    LABELS.parent.mkdir(parents=True, exist_ok=True)
    with open(LABELS, "a", encoding="utf-8") as f:
        f.write(TMP.read_text(encoding="utf-8"))

    dist = collections.Counter((l["cat"], l["pol"]) for r in ordered for l in r["labels"])
    print(f"batch={batch_no} added={len(ordered)} total_labeled={len(existing) + len(ordered)} "
          f"unsure={sum(1 for r in ordered if r.get('unsure'))} "
          f"labels_per_review={sum(dist.values()) / len(ordered):.2f}")
    print("games:", dict(collections.Counter(r["game"] for r in ordered)))
    print("category | sikayet | ovgu | istek | total")
    for cat in schema:
        s, o, i = (dist[(cat, p)] for p in ("sikayet", "ovgu", "istek"))
        print(f"{cat} | {s} | {o} | {i} | {s + o + i}")


if __name__ == "__main__":
    if sys.argv[-1] == "--gold":
        sys.argv.pop()
        POOL = ROOT / "data" / "samples" / "gold_pool.jsonl"
        LABELS = ROOT / "data" / "labels" / "fable_gold.jsonl"
        VIEW = ROOT / "data" / "samples" / "gold_batch_view.txt"
        STATE = ROOT / "data" / "samples" / "gold_batch_state.json"
        TMP = ROOT / "data" / "samples" / "gold_batch_tmp.jsonl"
    elif sys.argv[-1] == "--audit":
        sys.argv.pop()
        POOL = ROOT / "data" / "samples" / "audit_pool.jsonl"
        LABELS = ROOT / "data" / "labels" / "fable_audit.jsonl"
        VIEW = ROOT / "data" / "samples" / "audit_batch_view.txt"
        STATE = ROOT / "data" / "samples" / "audit_batch_state.json"
        TMP = ROOT / "data" / "samples" / "audit_batch_tmp.jsonl"
    if len(sys.argv) >= 2 and sys.argv[1] == "next":
        cmd_next()
    elif len(sys.argv) == 3 and sys.argv[1] == "commit":
        cmd_commit(Path(sys.argv[2]))
    else:
        raise SystemExit(__doc__)
