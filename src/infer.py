"""Stage 6, step 1: label every clean review with the trained BERTurk model.

Reads data/clean/{game}.parquet, writes data/predictions/{game}.parquet (git-ignored):
review_id, game, score, at, thumbs_up, app_version and one boolean column per class.
No review text is written. Identical texts are predicted once.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scrape import ROOT, load_config  # noqa: E402
from train_bert import pick_device  # noqa: E402

MODEL_DIR = ROOT / "models" / "berturk"
CLEAN_DIR = ROOT / "data" / "clean"
PRED_DIR = ROOT / "data" / "predictions"
BATCH = 64


def load_model():
    meta = json.loads((MODEL_DIR / "classes.json").read_text(encoding="utf-8"))
    device = pick_device()
    tok = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR).to(device).eval()
    thresholds = np.array([meta["thresholds"][c] for c in meta["classes"]])
    return tok, model, device, meta["classes"], thresholds, meta.get("max_len", 128)


def predict_proba(texts: list[str], tok, model, device, max_len: int) -> np.ndarray:
    """Probabilities for each text. Sorted by length so each batch is padded only as far as needed."""
    order = np.argsort([len(t) for t in texts])
    out = np.zeros((len(texts), model.config.num_labels), dtype=np.float32)
    with torch.no_grad():
        for start in range(0, len(texts), BATCH):
            idx = order[start:start + BATCH]
            enc = tok([texts[i] for i in idx], truncation=True, max_length=max_len, padding=True,
                      return_tensors="pt").to(device)
            out[idx] = torch.sigmoid(model(**enc).logits).cpu().numpy()
    return out


def decide(prob: np.ndarray, thresholds: np.ndarray) -> np.ndarray:
    """Per-label thresholds; a review that clears none gets its single most likely label."""
    pred = prob >= thresholds
    empty = ~pred.any(axis=1)
    pred[empty, prob[empty].argmax(axis=1)] = True
    return pred


def main() -> None:
    cfg = load_config()
    tok, model, device, classes, thresholds, max_len = load_model()
    PRED_DIR.mkdir(parents=True, exist_ok=True)
    for game in cfg["games"]:
        df = pd.read_parquet(CLEAN_DIR / f"{game}.parquet")
        start = time.time()
        uniq = df["content"].drop_duplicates().tolist()
        prob = predict_proba(uniq, tok, model, device, max_len)
        pred = pd.DataFrame(decide(prob, thresholds), columns=classes, index=uniq)
        out = df[["review_id", "game", "score", "at", "thumbs_up", "app_version"]].reset_index(drop=True)
        out = pd.concat([out, pred.loc[df["content"]].reset_index(drop=True)], axis=1)
        out.to_parquet(PRED_DIR / f"{game}.parquet", index=False)
        secs = time.time() - start
        print(f"{game}: reviews={len(df)} unique_texts={len(uniq)} seconds={secs:.0f} "
              f"labels_per_review={out[classes].sum(axis=1).mean():.2f}", flush=True)


if __name__ == "__main__":
    main()
