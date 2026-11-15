"""Stage 4 baseline: TF-IDF + one-vs-rest logistic regression, evaluated on the validation split.

Writes metrics (numbers only) to data/aggregates/model_baseline.json and the fitted model to
models/baseline.joblib (git-ignored).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import FeatureUnion, Pipeline

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dataset import ROOT, SEED, evaluate, load_split, tune_thresholds  # noqa: E402


def build_model() -> Pipeline:
    features = FeatureUnion([
        ("word", TfidfVectorizer(analyzer="word", ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
        # Character n-grams cope with typos and Turkish suffixes.
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True)),
    ])
    clf = OneVsRestClassifier(LogisticRegression(C=4.0, class_weight="balanced", max_iter=2000,
                                                 random_state=SEED))
    return Pipeline([("tfidf", features), ("clf", clf)])


def main() -> None:
    train, val, classes, y_train, y_val = load_split()
    model = build_model()
    model.fit([e["text"] for e in train], y_train)
    prob = model.predict_proba([e["text"] for e in val])
    thresholds = tune_thresholds(y_val, prob)

    result = {
        "model": "tfidf_logreg",
        "train_size": len(train), "val_size": len(val), "classes": classes,
        "val_at_0.5": evaluate(y_val, prob >= 0.5, classes),
        "val_tuned_thresholds_optimistic": evaluate(y_val, prob >= thresholds, classes),
        "thresholds": {c: round(float(t), 2) for c, t in zip(classes, thresholds)},
    }
    (ROOT / "models").mkdir(exist_ok=True)
    joblib.dump({"model": model, "classes": classes, "thresholds": thresholds}, ROOT / "models" / "baseline.joblib")
    out = ROOT / "data" / "aggregates" / "model_baseline.json"
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"train={len(train)} val={len(val)} classes={len(classes)}")
    for name in ("val_at_0.5", "val_tuned_thresholds_optimistic"):
        print(f"{name}: micro_f1={result[name]['micro_f1']} macro_f1={result[name]['macro_f1']}")
    print("label | support | f1@0.5")
    for c in classes:
        m = result["val_at_0.5"]["per_label"][c]
        print(f"{c} | {m['support']} | {m['f1']}")


if __name__ == "__main__":
    main()
