"""Fetch Google Play reviews for the games in config/games.yaml.

Reviewer identity fields (userName, userImage) are dropped before anything is stored.
Raw output goes to data/raw/{game}__{country}.parquet (git-ignored).
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd
import yaml
from google_play_scraper import Sort, reviews

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "games.yaml"
RAW_DIR = ROOT / "data" / "raw"

COLUMNS = [
    "review_id", "game", "country", "content", "score", "thumbs_up", "at",
    "review_created_version", "app_version", "has_reply",
]


def load_config() -> dict:
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)


def fetch_reviews(app_id: str, lang: str, country: str, max_count: int,
                  page_size: int = 200, pause: float = 0.4, retries: int = 3) -> list[dict]:
    """Page through the newest reviews until max_count or the end of the list."""
    rows: list[dict] = []
    token = None
    while len(rows) < max_count:
        for attempt in range(retries):
            try:
                batch, token = reviews(
                    app_id, lang=lang, country=country, sort=Sort.NEWEST,
                    count=page_size, continuation_token=token,
                )
                break
            except Exception:
                if attempt == retries - 1:
                    raise
                time.sleep(2 * (attempt + 1))
        if not batch:
            break
        rows.extend(batch)
        if token is None or token.token is None:
            break
        time.sleep(pause)
    return rows[:max_count]


def to_frame(rows: list[dict], game: str, country: str) -> pd.DataFrame:
    """Keep only the allowed fields. userName is never copied."""
    records = [
        {
            "review_id": r.get("reviewId"),
            "game": game,
            "country": country,
            "content": r.get("content") or "",
            "score": r.get("score"),
            "thumbs_up": r.get("thumbsUpCount"),
            "at": r.get("at"),
            "review_created_version": r.get("reviewCreatedVersion"),
            "app_version": r.get("appVersion"),
            "has_reply": bool(r.get("replyContent")),
        }
        for r in rows
    ]
    df = pd.DataFrame.from_records(records, columns=COLUMNS)
    return df.drop_duplicates("review_id").reset_index(drop=True)


def scrape_game(game: str, app_id: str, lang: str, country: str, max_count: int) -> pd.DataFrame:
    rows = fetch_reviews(app_id, lang, country, max_count)
    df = to_frame(rows, game, country)
    # to_frame drops repeated review ids; report how many the store returned twice.
    print(f"{game} [{country}]: fetched={len(rows)} duplicate_review_ids={len(rows) - len(df)}", flush=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    df.to_parquet(RAW_DIR / f"{game}__{country}.parquet", index=False)
    return df


def main() -> None:
    cfg = load_config()
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", nargs="*", default=list(cfg["games"]))
    ap.add_argument("--country", default=cfg["scrape"]["country"])
    ap.add_argument("--max", type=int, default=cfg["scrape"]["count_stage_max"])
    args = ap.parse_args()
    for game in args.games:
        df = scrape_game(game, cfg["games"][game]["app_id"], cfg["scrape"]["lang"], args.country, args.max)
        print(f"{game} [{args.country}]: {len(df)} reviews")


if __name__ == "__main__":
    main()
