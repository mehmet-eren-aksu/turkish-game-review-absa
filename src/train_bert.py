"""Stage 4 main model: BERTurk with a multi-label head, evaluated on the validation split.

  python src/train_bert.py --trial        1 epoch, nothing saved: memory and speed check
  python src/train_bert.py                full run, saves models/berturk/ (git-ignored)
  python src/train_bert.py --train-size N learning-curve point, nothing saved but the metrics
                                          (data/aggregates/model_berturk_curve_N.json)

Built for a MacBook Air M3 with 8 GB RAM: MPS, max_len 128, small batches.
Metrics (numbers only) go to data/aggregates/model_berturk[_trial].json.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dataset import ROOT, SEED, evaluate, load_split, tune_thresholds  # noqa: E402

MODEL_NAME = "dbmdz/bert-base-turkish-cased"


def pick_device() -> torch.device:
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def memory_mb(device: torch.device) -> float | None:
    if device.type == "mps":
        return round(torch.mps.driver_allocated_memory() / 1e6, 1)
    if device.type == "cuda":
        return round(torch.cuda.max_memory_allocated() / 1e6, 1)
    return None


def batches(n: int, size: int, order: np.ndarray | None = None):
    idx = order if order is not None else np.arange(n)
    for start in range(0, n, size):
        yield idx[start:start + size]


def predict(model, enc: dict, device: torch.device, batch_size: int) -> np.ndarray:
    model.eval()
    out = []
    with torch.no_grad():
        for b in batches(enc["input_ids"].shape[0], batch_size):
            logits = model(input_ids=enc["input_ids"][b].to(device),
                           attention_mask=enc["attention_mask"][b].to(device)).logits
            out.append(torch.sigmoid(logits).cpu().numpy())
    return np.concatenate(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--trial", action="store_true", help="1 epoch, do not save the model")
    ap.add_argument("--epochs", type=int, default=10, help="maximum epochs")
    ap.add_argument("--patience", type=int, default=2, help="stop after this many epochs without improvement")
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--max-len", type=int, default=128)
    ap.add_argument("--lr", type=float, default=3e-5)
    ap.add_argument("--train-size", type=int, default=None,
                    help="learning-curve point: train on the first N training reviews, do not save the model")
    args = ap.parse_args()
    epochs = 1 if args.trial else args.epochs

    torch.manual_seed(SEED)
    rng = np.random.default_rng(SEED)
    device = pick_device()
    train, val, classes, y_train, y_val = load_split(args.train_size)
    save_model = not args.trial and args.train_size is None

    tok = AutoTokenizer.from_pretrained(MODEL_NAME)
    encode = lambda rows: tok([e["text"] for e in rows], truncation=True, max_length=args.max_len,  # noqa: E731
                              padding="max_length", return_tensors="pt")
    enc_train, enc_val = encode(train), encode(val)
    truncated = int((enc_train["attention_mask"].sum(dim=1) == args.max_len).sum())

    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME, num_labels=len(classes), problem_type="multi_label_classification").to(device)
    # Rare labels get a larger weight, capped so a handful of examples cannot dominate.
    pos = y_train.sum(axis=0)
    pos_weight = torch.tensor(np.clip((len(y_train) - pos) / np.maximum(pos, 1), 1.0, 10.0),
                              dtype=torch.float32, device=device)
    loss_fn = torch.nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    optim = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    steps = epochs * int(np.ceil(len(train) / args.batch_size))
    sched = torch.optim.lr_scheduler.LambdaLR(
        optim, lambda s: min((s + 1) / max(1, int(0.1 * steps)), max(0.0, (steps - s) / max(1, 0.9 * steps))))
    targets = torch.tensor(y_train)

    out_dir = ROOT / "models" / "berturk"
    epoch_seconds, losses, history = [], [], []
    best_macro, best_epoch, best_prob, stale = -1.0, 0, None, 0
    for epoch in range(epochs):
        model.train()
        start, total = time.time(), 0.0
        order = rng.permutation(len(train))
        for b in batches(len(train), args.batch_size, order):
            optim.zero_grad()
            logits = model(input_ids=enc_train["input_ids"][b].to(device),
                           attention_mask=enc_train["attention_mask"][b].to(device)).logits
            loss = loss_fn(logits, targets[b].to(device))
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optim.step()
            sched.step()
            total += loss.item() * len(b)
        epoch_seconds.append(round(time.time() - start, 1))
        losses.append(round(total / len(train), 4))
        # Early stopping on validation macro-F1 at the plain 0.5 threshold.
        start = time.time()
        prob = predict(model, enc_val, device, args.batch_size * 2)
        val_seconds = round(time.time() - start, 1)
        scores = evaluate(y_val, prob >= 0.5, classes)
        history.append({"epoch": epoch + 1, "loss": losses[-1], "val_macro_f1": scores["macro_f1"],
                        "val_micro_f1": scores["micro_f1"]})
        print(f"epoch {epoch + 1}/{epochs}: loss={losses[-1]} val_macro_f1={scores['macro_f1']} "
              f"val_micro_f1={scores['micro_f1']} seconds={epoch_seconds[-1]} memory_mb={memory_mb(device)}",
              flush=True)
        if scores["macro_f1"] > best_macro:
            best_macro, best_epoch, best_prob, stale = scores["macro_f1"], epoch + 1, prob, 0
            if save_model:
                out_dir.mkdir(parents=True, exist_ok=True)
                model.save_pretrained(out_dir)
                tok.save_pretrained(out_dir)
        else:
            stale += 1
            if stale >= args.patience:
                print(f"early stop: no improvement for {args.patience} epochs", flush=True)
                break

    prob = best_prob
    thresholds = tune_thresholds(y_val, prob)

    result = {
        "model": MODEL_NAME, "trial": args.trial, "device": device.type,
        "max_epochs": epochs, "epochs_run": len(history), "best_epoch": best_epoch, "history": history,
        "batch_size": args.batch_size, "max_len": args.max_len, "lr": args.lr,
        "train_size": len(train), "val_size": len(val), "classes": classes,
        "train_texts_truncated": truncated,
        "epoch_seconds": epoch_seconds, "train_loss": losses,
        "val_reviews_per_second": round(len(val) / max(val_seconds, 1e-6), 1),
        "memory_mb": memory_mb(device),
        "val_at_0.5": evaluate(y_val, prob >= 0.5, classes),
        "val_tuned_thresholds_optimistic": evaluate(y_val, prob >= thresholds, classes),
        "thresholds": {c: round(float(t), 2) for c, t in zip(classes, thresholds)},
    }
    name = "model_berturk_trial.json" if args.trial else "model_berturk.json"
    if args.train_size is not None:
        name = f"model_berturk_curve_{args.train_size}.json"
    (ROOT / "data" / "aggregates" / name).write_text(json.dumps(result, indent=2, ensure_ascii=False),
                                                     encoding="utf-8")
    if save_model:
        # The weights of the best epoch were saved during training.
        (out_dir / "classes.json").write_text(
            json.dumps({"classes": classes, "thresholds": result["thresholds"], "max_len": args.max_len}),
            encoding="utf-8")
        np.save(out_dir / "val_prob.npy", prob)

    print(f"device={device.type} train={len(train)} val={len(val)} classes={len(classes)} truncated={truncated}")
    for key in ("val_at_0.5", "val_tuned_thresholds_optimistic"):
        print(f"{key}: micro_f1={result[key]['micro_f1']} macro_f1={result[key]['macro_f1']}")
    print(f"val speed: {result['val_reviews_per_second']} reviews/s, memory_mb={result['memory_mb']}")


if __name__ == "__main__":
    main()
