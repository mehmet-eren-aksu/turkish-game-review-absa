"""Stage 6, step 2: turn model predictions into aggregate counts (numbers only, no text).

Rules (plan.md, Stage 6):
- Recency weight w = 0.5 ** (age_days / half_life), default half-life 365 days (180 until 2026-12-07). Applied per month
  (age measured from mid-month) so the dashboard can recompute it for any half-life.
- Optional helpful-vote multiplier (1 + ln(1 + thumbs_up)), off by default.
- Monthly trends are unweighted.
- Studio value = plain mean of its games' shares, so every game counts equally.
- Every share comes with the sample size (n), the effective sample size under weighting and a
  95% Wilson interval.
- All data is Android (Google Play, lang=tr); iOS reviews are not covered.
- Reporting merge: general praise and gameplay praise are shown as one class (MERGED below). The
  model still predicts the two separately; a review counts once if it has either.

Outputs: data/aggregates/monthly_counts.json, star_by_category.json, versions.json,
category_shares.json and the dashboard bundle docs/data/dashboard.js.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrape import ROOT, load_config  # noqa: E402

PRED_DIR = ROOT / "data" / "predictions"
AGG_DIR = ROOT / "data" / "aggregates"
DOCS_DATA = ROOT / "docs" / "data"
HALF_LIFE = 365
MIN_VERSION_REVIEWS = 20
MAX_VERSIONS = 60
PLATFORM = "Android (Google Play, lang=tr)"

CAT_NAMES = {
    "teknik": "Teknik", "oynanis_icerik": "Oynanış ve içerik", "reklam": "Reklam",
    "yaniltici_reklam": "Yanıltıcı reklam", "zorluk_adalet": "Zorluk ve adalet",
    "monetizasyon": "Monetizasyon", "hesap_destek": "Hesap ve destek", "can_enerji": "Can ve bekleme",
    "etkinlik_sosyal": "Etkinlik ve sosyal", "genel": "Genel", "diger": "Diğer",
    "genel_oynanis": "Genel ve oynanış",
}
POL_NAMES = {"sikayet": "şikâyet", "ovgu": "övgü", "istek": "istek"}
# English names for the English dashboard (docs/index.html?lang=en).
CAT_NAMES_EN = {
    "teknik": "Technical", "oynanis_icerik": "Gameplay and content", "reklam": "Ads",
    "yaniltici_reklam": "Misleading ads", "zorluk_adalet": "Difficulty and fairness",
    "monetizasyon": "Monetisation", "hesap_destek": "Account and support", "can_enerji": "Lives and waiting",
    "etkinlik_sosyal": "Events and social", "genel": "General", "diger": "Other",
    "genel_oynanis": "General and gameplay",
}
POL_NAMES_EN = {"sikayet": "complaint", "ovgu": "praise", "istek": "request"}
# Reporting-only merge (Eren, 2026-12-07): where praise is about the game as a whole or about its
# gameplay is unclear even for a human labeler, so the reports show one praise class.
MERGED = {"genel_oynanis/ovgu": ("genel/ovgu", "oynanis_icerik/ovgu")}


def report_classes(classes: list[str]) -> list[str]:
    """Model classes with each merged group replaced by its merged class (at the first member's place)."""
    out = []
    for c in classes:
        for new, parts in MERGED.items():
            if c in parts:
                c = new if c == parts[0] else None
                break
        if c:
            out.append(c)
    return out


def merged_columns(y: np.ndarray, classes: list[str]) -> tuple[np.ndarray, list[str]]:
    """Boolean matrix of the merged classes (a row is true if any member is true)."""
    ids = [new for new, parts in MERGED.items() if all(p in classes for p in parts)]
    cols = [np.any([y[:, classes.index(p)] for p in MERGED[new]], axis=0) for new in ids]
    return (np.stack(cols, axis=1) if cols else np.zeros((len(y), 0), dtype=bool)), ids


def wilson(p: float, n: float, z: float = 1.96) -> tuple[float, float]:
    if n <= 0:
        return 0.0, 1.0
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def class_meta(classes: list[str]) -> list[dict]:
    meta = []
    for c in classes:
        cat, _, pol = c.partition("/")
        label = CAT_NAMES.get(cat, cat) + (f" · {POL_NAMES[pol]}" if pol else "")
        label_en = CAT_NAMES_EN.get(cat, cat) + (f" · {POL_NAMES_EN[pol]}" if pol else "")
        meta.append({"id": c, "cat": cat, "pol": pol or None, "label": label, "label_en": label_en})
    return meta


def monthly(df: pd.DataFrame, classes: list[str]) -> dict:
    df = df.assign(month=df["at"].dt.strftime("%Y-%m"),
                   t=1 + np.log1p(df["thumbs_up"].fillna(0).clip(lower=0)))
    months = sorted(df["month"].unique())
    g = df.groupby("month")
    out = {
        "months": months,
        "n": g.size().reindex(months).astype(int).tolist(),
        # Sums needed for the helpful-vote option: sum(t) and sum(t^2) per month.
        "t1": [round(float(x), 3) for x in g["t"].sum().reindex(months)],
        "t2": [round(float(x), 3) for x in (df["t"] ** 2).groupby(df["month"]).sum().reindex(months)],
        "counts": {}, "tcounts": {},
    }
    for c in classes:
        sub = df[df[c]]
        out["counts"][c] = sub.groupby("month").size().reindex(months, fill_value=0).astype(int).tolist()
        out["tcounts"][c] = [round(float(x), 3) for x in sub.groupby("month")["t"].sum().reindex(months, fill_value=0)]
    return out


def weighted_shares(m: dict, classes: list[str], ref: pd.Timestamp, half_life: float) -> dict:
    """Default-setting shares for one game: same formula the dashboard applies in the browser."""
    mid = [pd.Timestamp(mo + "-15") for mo in m["months"]]
    w = np.array([0.5 ** (max((ref - d).days, 0) / half_life) for d in mid])
    n = np.array(m["n"], dtype=float)
    sw, sw2 = float((w * n).sum()), float((w * w * n).sum())
    n_eff = sw * sw / sw2 if sw2 else 0.0
    shares = {}
    for c in classes:
        p = float((w * np.array(m["counts"][c])).sum() / sw) if sw else 0.0
        lo, hi = wilson(p, n_eff)
        shares[c] = {"share": round(p, 4), "ci_low": round(lo, 4), "ci_high": round(hi, 4)}
    return {"n": int(n.sum()), "n_eff": round(n_eff, 1), "shares": shares}


def main() -> None:
    cfg = load_config()
    games = list(cfg["games"])
    frames = {g: pd.read_parquet(PRED_DIR / f"{g}.parquet") for g in games}
    meta_cols = {"review_id", "game", "score", "at", "thumbs_up", "app_version"}
    classes = [c for c in next(iter(frames.values())).columns if c not in meta_cols]
    for df in frames.values():
        for new, parts in MERGED.items():
            df[new] = df[list(parts)].any(axis=1)
    model_classes, classes = classes, report_classes(classes)
    ref = max(f["at"].max() for f in frames.values()).normalize()

    game_meta, month_out, star_out, version_out, share_out = [], {}, {}, {}, {"games": {}, "studios": {}}
    for g, df in frames.items():
        info = cfg["games"][g]
        game_meta.append({"id": g, "title": info["title"], "studio": info["studio"], "role": info["role"],
                          "n": len(df), "first": str(df["at"].min())[:10], "last": str(df["at"].max())[:10]})
        month_out[g] = monthly(df, classes)

        by_star = df.groupby("score")
        star_out[g] = {"n": [int(by_star.size().get(s, 0)) for s in range(1, 6)],
                       "counts": {c: [int(df[(df["score"] == s) & df[c]].shape[0]) for s in range(1, 6)]
                                  for c in classes}}

        v = df.dropna(subset=["app_version"]).groupby("app_version")["at"].agg(n="size", date=lambda s: s.quantile(0.05))
        v = v[v["n"] >= MIN_VERSION_REVIEWS].sort_values("n", ascending=False).head(MAX_VERSIONS).sort_values("date")
        version_out[g] = [{"v": ver, "date": str(r["date"])[:10], "n": int(r["n"])} for ver, r in v.iterrows()]

        share_out["games"][g] = weighted_shares(month_out[g], classes, ref, HALF_LIFE)

    # Studio value: plain mean of the games' shares (main-analysis games only). Games are independent
    # samples, so the standard error of the mean is sqrt(sum(se^2)) / k.
    studios: dict[str, list[str]] = {}
    for gm in game_meta:
        if gm["role"] == "main":
            studios.setdefault(gm["studio"], []).append(gm["id"])
    for studio, members in studios.items():
        entry = {"games": members, "shares": {}}
        for c in classes:
            cells = [share_out["games"][g]["shares"][c] for g in members]
            ps = [x["share"] for x in cells]
            # Standard error from each game's Wilson interval, so a share of 0 or 1 still carries
            # uncertainty (p * (1 - p) / n would give a zero-width interval there).
            ses = [(x["ci_high"] - x["ci_low"]) / (2 * 1.96) for x in cells]
            mean, se = float(np.mean(ps)), math.sqrt(sum(s * s for s in ses)) / len(members)
            entry["shares"][c] = {"share": round(mean, 4), "ci_low": round(max(0.0, mean - 1.96 * se), 4),
                                  "ci_high": round(min(1.0, mean + 1.96 * se), 4)}
        share_out["studios"][studio] = entry

    header = {"platform": PLATFORM, "ref_date": str(ref)[:10], "half_life_days": HALF_LIFE,
              "labeled_by": "BERTurk predictions with per-label thresholds; not corrected for model error"}
    AGG_DIR.mkdir(parents=True, exist_ok=True)
    dump = lambda name, obj: (AGG_DIR / name).write_text(  # noqa: E731
        json.dumps({**header, **obj}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    dump("monthly_counts.json", {"classes": classes, "games": month_out})
    dump("star_by_category.json", {"classes": classes, "games": star_out})
    dump("versions.json", {"games": version_out})
    dump("category_shares.json", {"classes": classes, **share_out})

    models = {}
    for key, name in (("baseline", "model_baseline.json"), ("berturk", "model_berturk.json"),
                      ("evaluation", "evaluation.json"), ("evaluation_val", "evaluation_val.json"),
                      ("learning_curve", "learning_curve.json"), ("audit", "audit_natural.json")):
        path = AGG_DIR / name
        if path.exists():
            models[key] = json.loads(path.read_text(encoding="utf-8"))
    # An evaluation made with another model (different class list) must not sit next to these predictions.
    for key in ("evaluation", "evaluation_val"):
        blocks = [b for b in models.get(key, {}).values() if isinstance(b, dict) and "classes" in b]
        if any(b["classes"] != model_classes for b in blocks):
            print(f"WARNING: {key}.json was made with a different class list than the predictions; "
                  "left out of the dashboard. Rerun src/evaluate.py.")
            del models[key]
    # Same rule for the natural-distribution audit (src/audit.py): it describes one specific model.
    if "audit" in models and [c for c in models["audit"]["classes"] if c not in MERGED] != model_classes:
        print("WARNING: audit_natural.json was made with a different class list; left out. Rerun src/audit.py.")
        del models["audit"]
    if any(isinstance(b, dict) and "warning" in b for b in models.get("evaluation", {}).values()):
        print("WARNING: evaluation.json covers only part of the gold set; left out of the dashboard.")
        del models["evaluation"]

    bundle = {**header, "classes": class_meta(classes), "model_classes": class_meta(model_classes), "games": game_meta, "monthly": month_out,
              "stars": star_out, "versions": version_out, "models": models}
    DOCS_DATA.mkdir(parents=True, exist_ok=True)
    # A .js file (not .json) so docs/index.html also works when opened straight from disk.
    (DOCS_DATA / "dashboard.js").write_text(
        "window.DASHBOARD = " + json.dumps(bundle, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8")

    print(f"ref_date={header['ref_date']} classes={len(classes)}")
    print("game | n | n_eff(180d) | top classes (weighted share)")
    for g in games:
        s = share_out["games"][g]
        top = sorted(s["shares"].items(), key=lambda kv: -kv[1]["share"])[:3]
        print(f"{g} | {s['n']} | {s['n_eff']} | " + ", ".join(f"{c} {v['share']:.0%}" for c, v in top))
    size = (DOCS_DATA / "dashboard.js").stat().st_size
    print(f"docs/data/dashboard.js: {size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
