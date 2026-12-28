"""Collection and cleaning (criteria 2, 3, 4 and 7). All data is synthetic."""

import email.message
import io
import json
import math
import urllib.request
from datetime import UTC, datetime

import pandas as pd
import pytest

START, END = "2025-10-30", "2026-02-27"
KEY = "FAKE-KEY-synthetic-123"

# --- Collection ---


def test_symbols_are_tidied_and_invalid_ones_rejected(nb):
    assert nb.check_symbols([" aapl", "AAPL", "BRK-B"], "SPY") == ["SPY", "AAPL", "BRK-B"]
    with pytest.raises(ValueError, match="not a valid US ticker"):
        nb.check_symbols(["../AAPL?x=1"], "SPY")


def test_last_day_is_yesterday_in_new_york(nb):
    # 02:00 UTC on 2 March is still 1 March in New York, so yesterday is 28 February.
    now = datetime(2026, 3, 2, 2, 0, tzinfo=UTC)
    assert nb.choose_date_range(365, now=now) == ("2025-02-28", "2026-02-28")
    with pytest.raises(ValueError, match="2026-02-28 or earlier"):
        nb.choose_date_range(365, "2026-03-01", now=now)


def test_daily_limit_stops_and_rerun_fetches_only_missing(
    nb, fake_source, synthetic_rows, tmp_path
):
    rows = synthetic_rows(1)
    nb.open_url = fake_source({"SPY": rows, "SYNA": 402, "SYNB": rows})
    raw, failures = nb.collect_prices(["SPY", "SYNA", "SYNB"], START, END, tmp_path)
    assert nb.open_url.calls == ["SPY", "SYNA"]  # 402 is not retried and stops the rest.
    assert set(raw["symbol"]) == {"SPY"}
    assert "402" in failures["SYNA"]
    assert failures["SYNB"].startswith("Not attempted")

    nb.open_url = fake_source({"SYNA": rows, "SYNB": rows})
    raw, failures = nb.collect_prices(["SPY", "SYNA", "SYNB"], START, END, tmp_path)
    assert nb.open_url.calls == ["SYNA", "SYNB"]
    assert failures == {} and raw["symbol"].nunique() == 3


@pytest.mark.parametrize(("status", "calls"), [(401, ["SYNA"]), (403, None), (404, None)])
def test_permanent_errors_are_not_retried(
    nb, fake_source, synthetic_rows, tmp_path, waits, status, calls
):
    nb.open_url = fake_source({"SYNA": status, "SYNB": synthetic_rows(1)})
    _, failures = nb.collect_prices(["SYNA", "SYNB"], START, END, tmp_path)
    assert nb.open_url.calls == (calls or ["SYNA", "SYNB"])  # Only a bad key stops the rest.
    assert str(status) in failures["SYNA"] and waits == []


@pytest.mark.parametrize("status", [0, 429, 500, 503])
def test_temporary_errors_are_retried_three_times_at_most(nb, fake_source, waits, status):
    nb.open_url = fake_source({"SYNA": status})
    with pytest.raises(nb.DownloadError):
        nb.download_symbol("SYNA", START, END, KEY)
    assert len(nb.open_url.calls) == 3 and waits == [2, 4]


def test_retry_can_succeed_and_server_wait_is_capped(nb, fake_source, synthetic_rows, waits):
    rows = synthetic_rows(1)
    nb.open_url = fake_source({"SYNA": (429, 503, rows)})
    nb.open_url.headers = {"Retry-After": "9999"}
    assert nb.download_symbol("SYNA", START, END, KEY) == rows
    assert waits == [60, 60]


def test_huge_server_wait_is_capped_without_an_error(nb):
    # Python refuses to convert numbers of more than 4,300 digits.
    assert nb.wait_seconds(1, "9" * 5000) == 60
    assert nb.wait_seconds(1, "5") == 5


ROW = {"date": "2026-01-05", "open": 1, "high": 1, "low": 1, "close": 1, "adjusted_close": 1}


@pytest.mark.parametrize(
    "body",
    [
        b"not json",
        b'{"error": "x"}',
        b"[]",
        b'[{"warning": "limited"}]',
        json.dumps([ROW]).encode(),  # No volume
        json.dumps([{**ROW, "volume": [1]}]).encode(),
        b" " * 2_000_001,
    ],
    ids=["not-json", "not-a-list", "empty", "only-warning", "no-volume", "nested", "too-large"],
)
def test_malformed_answers_are_rejected_and_not_saved(nb, fake_source, tmp_path, body):
    nb.open_url = fake_source({"SYNA": body})
    raw, failures = nb.collect_prices(["SYNA"], START, END, tmp_path)
    assert raw.empty and "SYNA" in failures
    assert list(tmp_path.rglob("*.json")) == []


def test_damaged_cache_is_downloaded_again(nb, fake_source, synthetic_rows, tmp_path):
    (tmp_path / f"SYNA_{START}_{END}.json").write_text('{"rows": [')
    nb.open_url = fake_source({"SYNA": synthetic_rows(1)})
    raw, failures = nb.collect_prices(["SYNA"], START, END, tmp_path)
    assert nb.open_url.calls == ["SYNA"] and len(raw) == len(synthetic_rows(1)) and not failures


def test_redirect_is_refused(nb, monkeypatch):
    """Uses the real open_url with a fake HTTPS layer, because the address holds the key."""
    seen = []

    def redirect(self, request):
        seen.append(request.host)
        headers = email.message.Message()
        headers["Location"] = "https://other.example/steal"
        response = urllib.request.addinfourl(io.BytesIO(), headers, request.full_url, 302)
        response.msg = "Found"
        return response

    monkeypatch.setattr(urllib.request.HTTPSHandler, "https_open", redirect)
    nb.open_url = nb.real_open_url
    assert nb.request_once("SYNA", START, END, KEY)[0] == 302
    assert seen == ["eodhd.com"]


def test_raw_file_keeps_source_values_and_is_never_overwritten(nb, synthetic_raw, tmp_path):
    odd = {"date": "2026-01-05", "open": "12.50", "high": 1e-7, "low": None, "close": 7,
           "adjusted_close": "n/a", "volume": -3}  # fmt: skip
    raw = synthetic_raw({"SYNA": [odd]})
    first, _ = nb.save_raw(raw, tmp_path)
    saved = (first / "raw.csv").read_bytes()
    row = pd.read_csv(first / "raw.csv", dtype=str, keep_default_na=False).iloc[0]
    assert list(row[list(odd)]) == ["2026-01-05", "12.50", "1e-07", "", "7", "n/a", "-3"]

    second, _ = nb.save_raw(raw, tmp_path)  # Same second, same data: still a new folder.
    assert second != first
    with pytest.raises(FileExistsError):
        nb.write_new_file(first / "raw.csv", b"changed")
    assert (first / "raw.csv").read_bytes() == saved


# --- Cleaning ---


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"close": None}, "missing_value"),
        ({"volume": "  "}, "missing_value"),
        ({"volume": "n/a"}, "unreadable_value"),
        ({"date": "05/01/2026"}, "unreadable_value"),
        ({"high": math.inf}, "infinite_value"),
        ({"low": 0}, "price_not_positive"),
        ({"volume": -5}, "negative_volume"),
        ({"high": 1.0}, "high_low_inconsistent"),
        ({"low": 9999.0}, "high_low_inconsistent"),
        ({"date": "2026-03-03"}, "future_date"),
        ({"date": "2026-01-03"}, "weekend_date"),
    ],
)
def test_bad_row_is_quarantined_with_reason(nb, synthetic_rows, synthetic_raw, change, reason):
    rows = synthetic_rows(1)
    rows[30].update(change)
    clean, quarantine, report = nb.clean_prices(synthetic_raw({"SPY": rows}))
    assert list(quarantine["reason"]) == [reason]
    assert quarantine.iloc[0][list(rows[30])].to_dict() == rows[30]  # Original values kept
    assert len(clean) == len(rows) - 1
    assert {name for name, n in report["quarantine_reasons"].items() if n} == {reason}


def test_row_outside_requested_dates_is_quarantined(nb, synthetic_rows, synthetic_raw):
    rows = synthetic_rows(1)
    raw = synthetic_raw({"SPY": rows})
    _, quarantine, _ = nb.clean_prices(raw, rows[1]["date"], rows[-2]["date"])
    assert list(quarantine["date"]) == [rows[0]["date"], rows[-1]["date"]]
    assert set(quarantine["reason"]) == {"date_out_of_range"}


def test_copies_are_dropped_and_conflicting_rows_all_quarantined(nb, synthetic_rows, synthetic_raw):
    rows = synthetic_rows(1)
    copy = dict(rows[5])
    conflict = {**rows[8], "volume": rows[8]["volume"] + 1}
    raw = synthetic_raw({"SPY": [*rows, copy, conflict]})
    raw.loc[len(rows), "retrieved_at_utc"] = "2026-03-02T16:00:00+00:00"
    clean, quarantine, report = nb.clean_prices(raw)
    assert report["copies_dropped"] == 1
    assert (clean["date"] == rows[5]["date"]).sum() == 1
    assert list(quarantine["date"]) == [rows[8]["date"]] * 2
    assert set(quarantine["reason"]) == {"conflicting_duplicate"}
    assert (clean["date"] == rows[8]["date"]).sum() == 0


def test_rows_reconcile_and_raw_is_not_modified(nb, synthetic_rows, synthetic_raw):
    a, b = synthetic_rows(1), synthetic_rows(2)
    a[3]["close"] = None
    b[4]["volume"] = -1
    b.append(dict(b[7]))
    raw = synthetic_raw({"SPY": synthetic_rows(0), "SYNA": a, "SYNB": b})
    before = raw.copy(deep=True)
    clean, quarantine, report = nb.clean_prices(raw, START, END)
    pd.testing.assert_frame_equal(raw, before)
    assert len(raw) == report["copies_dropped"] + len(quarantine) + len(clean)
    assert (report["copies_dropped"], len(quarantine)) == (1, 2)
    for item in report["per_symbol"].values():
        parts = item["copies_dropped"] + item["rows_quarantined"] + item["rows_clean"]
        assert item["rows_raw"] == parts


def test_extreme_move_and_zero_volume_are_flagged_and_kept(
    nb, synthetic_rows, synthetic_raw, scale_row
):
    rows = synthetic_rows(1)
    for row in rows[40:]:
        scale_row(row, 0.5)
    rows[50]["volume"] = 0
    clean, quarantine, _ = nb.clean_prices(synthetic_raw({"SPY": rows}))
    assert quarantine.empty and len(clean) == len(rows)
    assert list(clean.index[clean["extreme_move"]]) == [40]
    assert list(clean.index[clean["zero_volume"]]) == [50]
    assert clean.loc[40, "adj_close"] == rows[40]["adjusted_close"]


@pytest.mark.parametrize(
    ("before", "after", "flagged"),
    [(100, 90, True), (50, 45, True), (200, 180, True), (10, 9, True), (100, 110, True),
     (10000, 9001, False), (10000, 10999, False)],
)  # fmt: skip
def test_move_of_exactly_ten_percent_is_flagged(nb, synthetic_raw, before, after, flagged):
    rows = [
        {"date": day, **dict.fromkeys(nb.PRICE_COLUMNS, price), "volume": 10}
        for day, price in [("2026-01-05", before), ("2026-01-06", after)]
    ]
    clean, _, _ = nb.clean_prices(synthetic_raw({"SPY": rows}))
    assert list(clean["extreme_move"]) == [False, flagged]


def test_date_gaps_are_reported_against_benchmark(nb, synthetic_rows, synthetic_raw):
    spy, stock = synthetic_rows(0), synthetic_rows(1)
    bad = stock[20]["date"]
    stock[20]["close"] = None
    only_stock = spy.pop(30)["date"]
    not_supplied = stock.pop(10)["date"]
    raw = synthetic_raw({"SPY": spy, "SYNA": stock})
    clean, _, report = nb.clean_prices(raw, START, END)
    gaps = report["per_symbol"]["SYNA"]
    assert gaps["missing_not_supplied"] == [not_supplied]
    assert gaps["missing_quarantined"] == [bad]
    assert gaps["not_in_benchmark"] == [only_stock]
    assert report["weekdays_without_benchmark"] == sorted(["2025-12-25", only_stock])
    dates = clean.loc[clean["symbol"] == "SYNA", "date"].dt.strftime("%Y-%m-%d")
    assert not {not_supplied, bad} & set(dates)  # Nothing was filled in.


def test_gap_check_is_unavailable_without_benchmark(nb, synthetic_rows, synthetic_raw):
    _, _, report = nb.clean_prices(synthetic_raw({"SYNA": synthetic_rows(1)}), START, END)
    assert report["gap_check"].startswith("unavailable")
    assert nb.summarize_symbols(report).loc["SYNA", "missing_not_supplied"] == "unavailable"


def test_split_day_has_no_false_jump(nb, synthetic_raw):
    # A 2-for-1 split: the traded price halves, but the investment is worth the same.
    before = {"date": "2026-01-05", "open": 198, "high": 204, "low": 196, "close": 200,
              "adjusted_close": 100, "volume": 10}  # fmt: skip
    after = {"date": "2026-01-06", "open": 100, "high": 103, "low": 99, "close": 101,
             "adjusted_close": 101, "volume": 10}  # fmt: skip
    clean, _, _ = nb.clean_prices(synthetic_raw({"SPY": [before, after]}))
    prices = clean[["adj_open", "adj_high", "adj_low", "adj_close"]].to_numpy().tolist()
    assert prices == [[99, 102, 98, 100], [100, 103, 99, 101]]
    assert not clean["extreme_move"].any()
