"""Unit tests for the statistics shared by the pipeline and the dashboard."""
import numpy as np
import pandas as pd
import pytest

from aggregate import merged_columns, report_classes, weighted_shares, wilson
from dataset import OTHER, to_matrix
from evaluate import f1_scores


def test_wilson_keeps_uncertainty_at_zero():
    lo, hi = wilson(0.0, 100)
    assert lo == 0.0 and 0.0 < hi < 0.05


def test_wilson_contains_p_and_narrows_with_n():
    lo1, hi1 = wilson(0.3, 50)
    lo2, hi2 = wilson(0.3, 5000)
    assert lo1 < 0.3 < hi1 and lo2 < 0.3 < hi2
    assert hi2 - lo2 < hi1 - lo1


def test_wilson_without_sample_is_uninformative():
    assert wilson(0.5, 0) == (0.0, 1.0)


def test_weighted_shares_single_month_is_plain_share():
    m = {"months": ["2026-11"], "n": [200], "counts": {"a": [50]}}
    out = weighted_shares(m, ["a"], pd.Timestamp("2026-11-15"), half_life=365)
    assert out["shares"]["a"]["share"] == pytest.approx(0.25)
    assert out["n_eff"] == pytest.approx(200)


def test_weighted_shares_old_month_counts_less():
    # Old month: share 0; recent month: share 1. Recency weighting pulls the share above 0.5.
    m = {"months": ["2020-11", "2026-11"], "n": [100, 100], "counts": {"a": [0, 100]}}
    out = weighted_shares(m, ["a"], pd.Timestamp("2026-11-15"), half_life=365)
    assert out["shares"]["a"]["share"] > 0.9
    assert out["n_eff"] < 200


def test_report_classes_replaces_praise_pair_once():
    classes = ["genel/ovgu", "oynanis_icerik/ovgu", "teknik/sikayet", "diger"]
    assert report_classes(classes) == ["genel_oynanis/ovgu", "teknik/sikayet", "diger"]


def test_merged_columns_is_logical_or():
    classes = ["genel/ovgu", "oynanis_icerik/ovgu", "teknik/sikayet"]
    y = np.array([[1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1]], dtype=bool)
    cols, ids = merged_columns(y, classes)
    assert ids == ["genel_oynanis/ovgu"]
    assert cols[:, 0].tolist() == [True, True, True, False]


def test_to_matrix_folds_unknown_pairs_into_other():
    classes = ["teknik/sikayet", OTHER]
    y = to_matrix([{"combos": ["teknik/sikayet"]}, {"combos": ["unknown/istek"]}], classes)
    assert y.tolist() == [[1, 0], [0, 1]]


def test_f1_scores_perfect_and_macro_skips_absent_labels():
    y = np.array([[1, 0, 0], [0, 1, 0]], dtype=bool)
    per, micro, macro = f1_scores(y, y.copy())
    assert micro == 1.0 and macro == 1.0  # third label absent from both: not averaged as 0
    assert per.tolist() == [1.0, 1.0, 0.0]


def test_f1_scores_partial_match():
    y = np.array([[1, 1], [0, 1]], dtype=bool)
    p = np.array([[1, 0], [1, 1]], dtype=bool)
    per, micro, macro = f1_scores(y, p)
    # label 0: tp1 fp1 fn0 -> 2/3; label 1: tp1 fp0 fn1 -> 2/3; micro: tp2 fp1 fn1 -> 2/3
    assert per == pytest.approx([2 / 3, 2 / 3])
    assert micro == pytest.approx(2 / 3) and macro == pytest.approx(2 / 3)
