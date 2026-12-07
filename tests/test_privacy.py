"""The committed label files must hold ids and labels only: no review text, no user names."""
import json
from pathlib import Path

import pytest

LABELS = sorted((Path(__file__).resolve().parents[1] / "data" / "labels").glob("*.jsonl"))
ROW_KEYS = {"review_id", "game", "labels", "labeler", "batch", "round", "unsure"}
LABEL_KEYS = {"cat", "pol", "sub"}


@pytest.mark.parametrize("path", LABELS, ids=lambda p: p.name)
def test_label_files_have_no_text(path):
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert rows, f"{path.name} is empty"
    for r in rows:
        assert set(r) <= ROW_KEYS, f"{path.name}: unexpected fields {set(r) - ROW_KEYS}"
        for label in r["labels"]:
            assert set(label) <= LABEL_KEYS, f"{path.name}: unexpected label fields {set(label) - LABEL_KEYS}"
