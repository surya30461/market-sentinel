"""Normalization (criteria 4, 5 and 6): values, leakage and edge cases. Synthetic data."""

import math
import statistics

import numpy as np
import pandas as pd
import pytest

WINDOW = 20
FIELDS = ["adj_open", "adj_high", "adj_low", "adj_close", "volume"]
Z_FIELDS = [f"{field}_z" for field in FIELDS]


@pytest.fixture
def synthetic_clean(nb, synthetic_rows, synthetic_raw):
    raw = synthetic_raw({"SYNA": synthetic_rows(1), "SYNB": synthetic_rows(2)})
    return nb.clean_prices(raw)[0]


def test_hand_worked_example(nb):
    # The earlier rows 1, 2, 3 have mean 2 and sample standard deviation 1: (6 - 2) / 1 = 4.
    # Next, 2, 3, 6: mean 11/3, variance 13/3, so (4 - 11/3) / sqrt(13/3) = 1 / sqrt(39).
    z = nb.trailing_z([1, 2, 3, 6, 4], 3)
    assert np.isnan(z[:3]).all()
    assert z[3] == pytest.approx(4)
    assert z[4] == pytest.approx(1 / math.sqrt(39))


def test_all_fields_match_an_independent_calculation(nb, synthetic_clean):
    processed, _ = nb.normalize_prices(synthetic_clean, WINDOW)
    for symbol, rows in synthetic_clean.groupby("symbol"):
        result = processed[processed["symbol"] == symbol]
        for field in FIELDS:
            values = [float(v) for v in rows[field]]
            if field == "volume":
                values = [math.log(1 + v) for v in values]
            expected = []
            for i in range(WINDOW, len(values)):
                earlier = values[i - WINDOW : i]
                spread = statistics.stdev(earlier)
                expected.append((values[i] - statistics.fmean(earlier)) / spread)
            np.testing.assert_allclose(result[f"{field}_z"], expected, rtol=1e-7, atol=1e-9)


@pytest.mark.parametrize("cutoff_row", [20, 45, 80])
def test_future_changes_do_not_alter_the_past(nb, synthetic_clean, cutoff_row):
    cutoff = synthetic_clean["date"].sort_values().unique()[cutoff_row]
    altered = synthetic_clean.copy()
    future = altered["date"] > cutoff
    assert future.any()
    altered.loc[future, FIELDS] = altered.loc[future, FIELDS] * 7 + 3
    original, _ = nb.normalize_prices(synthetic_clean, WINDOW)
    changed, _ = nb.normalize_prices(altered, WINDOW)
    past = original["date"] <= cutoff
    assert past.any()
    pd.testing.assert_frame_equal(original[past], changed[past], check_exact=True)
    assert not original[~past].equals(changed[~past])


def test_each_symbol_is_independent_and_input_unchanged(nb, synthetic_clean):
    before = synthetic_clean.copy(deep=True)
    together, _ = nb.normalize_prices(synthetic_clean, WINDOW)
    pd.testing.assert_frame_equal(synthetic_clean, before)
    only_b = synthetic_clean[synthetic_clean["symbol"] == "SYNB"]
    alone, _ = nb.normalize_prices(only_b, WINDOW)
    from_both = together[together["symbol"] == "SYNB"].reset_index(drop=True)
    pd.testing.assert_frame_equal(from_both, alone, check_exact=True)


def test_price_scale_does_not_matter(nb, synthetic_clean):
    scaled = synthetic_clean.copy()
    scaled[FIELDS[:4]] *= 50
    original, _ = nb.normalize_prices(synthetic_clean, WINDOW)
    changed, _ = nb.normalize_prices(scaled, WINDOW)
    np.testing.assert_allclose(original[Z_FIELDS], changed[Z_FIELDS], rtol=1e-6, atol=1e-9)


@pytest.mark.parametrize("constant", [0.1, 0.0, 123.456789])
def test_constant_window_is_unavailable_never_infinite(nb, constant):
    z = nb.trailing_z([constant] * 25 + [constant + 5], WINDOW)
    assert np.isnan(z).all()


def test_unavailable_values_are_counted(nb, synthetic_clean):
    flat = synthetic_clean.copy()
    flat.loc[flat["symbol"] == "SYNA", "volume"] = 0
    processed, report = nb.normalize_prices(flat, WINDOW)
    rows = (flat["symbol"] == "SYNA").sum() - WINDOW
    assert report["zero_std_count"] == report["rows_with_unavailable_z"] == rows
    assert processed["volume_z"].isna().sum() == rows  # Rows are kept, values are empty.
    assert not np.isinf(processed[Z_FIELDS]).any(axis=None)


def test_warm_up_rows_are_dropped_and_counted(nb, synthetic_clean):
    a = synthetic_clean[synthetic_clean["symbol"] == "SYNA"]
    b = synthetic_clean[synthetic_clean["symbol"] == "SYNB"].head(15)  # Too short to use
    processed, report = nb.normalize_prices(pd.concat([a, b]), WINDOW)
    assert report["rows_dropped_warmup"] == {"SYNA": 20, "SYNB": 15}
    assert len(processed) == len(a) - 20
    assert processed["date"].min() == a["date"].iloc[20]


def test_shock_is_not_clipped(nb):
    calm = [100.0, 101.0] * 10  # mean 100.5, sample standard deviation sqrt(5 / 19)
    z = nb.trailing_z([*calm, 50.0], WINDOW)
    assert z[-1] == pytest.approx(-50.5 / math.sqrt(5 / 19))
    assert z[-1] < -98


def test_bad_input_is_refused(nb, synthetic_clean):
    with pytest.raises(ValueError, match="WINDOW"):
        nb.normalize_prices(synthetic_clean, 1)
    synthetic_clean.loc[3, "adj_close"] = np.nan
    with pytest.raises(ValueError, match="empty or infinite"):
        nb.normalize_prices(synthetic_clean, WINDOW)
