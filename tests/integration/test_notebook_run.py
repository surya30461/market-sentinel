"""Runs of the whole notebook on synthetic data (criteria 2, 4, 6, 7, 8, 9 and 12)."""

import hashlib
import json
import subprocess
import traceback
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parents[2]
KEY = "FAKE-KEY-synthetic-123"
END = "2026-02-27"
FILES = {"raw.csv", "processed.csv", "quarantine.csv", "metadata.json", "quality_summary.md"}
# Charts are drawn in memory, so there is no window to show them in.
pytestmark = pytest.mark.filterwarnings("ignore:FigureCanvasAgg is non-interactive")


@pytest.fixture
def output(tmp_path):
    return tmp_path / "synthetic_output"


@pytest.fixture
def replies(synthetic_rows):
    return {"SPY": synthetic_rows(0), "SYNA": synthetic_rows(1), "SYNB": synthetic_rows(2)}


def assert_key_hidden(folder, *texts):
    for path in folder.rglob("*"):
        texts += (path.name, path.read_text(encoding="utf-8") if path.is_file() else "")
    for text in texts:
        assert KEY not in text
        assert "api_token" not in text


def test_run_all_writes_every_file_and_hides_the_key(
    run_notebook, fake_source, replies, output, capsys
):
    result = run_notebook(fake_source(replies))
    assert {path.name for path in result.run_dir.iterdir()} == FILES

    # raw.csv holds exactly the values that the source sent.
    raw = pd.read_csv(result.run_dir / "raw.csv")
    for symbol, rows in replies.items():
        saved = raw[raw["symbol"] == symbol].drop(columns=["symbol", "retrieved_at_utc"])
        assert saved.to_dict("records") == rows

    processed = pd.read_csv(result.run_dir / "processed.csv")
    assert len(processed) == sum(len(rows) - 20 for rows in replies.values())
    printed = capsys.readouterr()
    assert "Leakage self-check:           passed" in printed.out
    assert "not investment advice" in printed.out
    assert_key_hidden(output, printed.out, printed.err)


def test_metadata_has_every_required_field(run_notebook, fake_source, replies):
    result = run_notebook(fake_source(replies))
    metadata = json.loads((result.run_dir / "metadata.json").read_text())
    # DI-2
    assert metadata["source"]["name"].startswith("EODHD")
    assert metadata["source"]["licence"] and metadata["source"]["terms_url"].startswith("https")
    assert metadata["retrieved_at_utc"]["first"] == "2026-03-02T15:00:00+00:00"
    assert metadata["schema_version"]
    assert metadata["file_sha256"] == {
        name: hashlib.sha256((result.run_dir / name).read_bytes()).hexdigest()
        for name in FILES - {"metadata.json"}
    }
    raw = pd.read_csv(result.run_dir / "raw.csv", dtype=str, keep_default_na=False)
    values = raw.drop(columns="retrieved_at_utc").to_csv(index=False, lineterminator="\n")
    assert metadata["raw_content_sha256"] == hashlib.sha256(values.encode()).hexdigest()
    # Criterion 8 extras
    assert metadata["currency"] == "USD"
    assert set(metadata["price_adjustment"]) == {"raw.csv", "processed.csv"}
    assert set(metadata["package_versions"]) == {"python", "numpy", "pandas", "matplotlib"}
    assert metadata["synthetic"] is True  # The test data is made up.


def test_only_synthetic_data_is_labelled_synthetic(nb, run_notebook, fake_source, replies):
    label = "SYNTHETIC TEST DATA"
    result = run_notebook(fake_source(replies))
    summary = (result.run_dir / "quality_summary.md").read_text()
    assert json.loads((result.run_dir / "metadata.json").read_text())["synthetic"] is True
    assert label in summary.splitlines()[2]  # Directly below the title

    # As shipped, the notebook describes real data, so nothing is labelled.
    assert nb.SOURCE_IS_SYNTHETIC is False
    result.SOURCE_IS_SYNTHETIC = nb.SOURCE_IS_SYNTHETIC
    context = {
        "run_id": "x", "start_date": "x", "end_date": END, "symbols": [], "failures": {},
        "raw_content_hash": "x", "package_versions": {}, "settings": result.metadata["settings"],
    }  # fmt: skip
    tables = result.raw, result.processed, result.clean_report, result.norm_report
    shipped = result.build_metadata(*tables, context)
    assert shipped["synthetic"] is False
    assert label not in result.build_quality_summary(shipped, result.processed)


def test_summary_says_a_large_move_may_be_a_source_error(run_notebook, fake_source, replies):
    result = run_notebook(fake_source(replies))
    summary = (result.run_dir / "quality_summary.md").read_text()
    assert "A large move can be a real event or a source error." in summary


def test_extreme_moves_survive_and_warm_up_ones_are_counted(
    run_notebook, fake_source, replies, scale_row
):
    rows = replies["SYNA"]
    for row in rows[10:]:
        scale_row(row, 1.5)  # In the warm-up
    for row in rows[40:]:
        scale_row(row, 0.5)  # After it
    result = run_notebook(fake_source(replies))
    processed = pd.read_csv(result.run_dir / "processed.csv")
    shock = processed[processed["extreme_move"]]
    assert list(shock["date"]) == [rows[40]["date"]]
    assert shock["adj_close"].iloc[0] == rows[40]["adjusted_close"]
    assert shock["adj_close_z"].iloc[0] < -5
    summary = (result.run_dir / "quality_summary.md").read_text()
    assert "10% or more, flagged: 2 after cleaning, 1 in `processed.csv`" in summary


def test_second_run_reuses_the_cache_and_overwrites_nothing(run_notebook, fake_source, replies):
    first = run_notebook(fake_source(replies))
    before = {path.name: path.read_bytes() for path in first.run_dir.iterdir()}
    second = run_notebook(source := fake_source({}))
    assert source.calls == [] and second.run_dir != first.run_dir
    assert {path.name: path.read_bytes() for path in first.run_dir.iterdir()} == before
    assert (second.run_dir / "processed.csv").read_bytes() == before["processed.csv"]


def test_missing_key_stops_the_run(run_notebook, fake_source, replies, output, monkeypatch):
    monkeypatch.delenv("EODHD_API_KEY")
    source = fake_source(replies)
    with pytest.raises(RuntimeError, match="API key was not found"):
        run_notebook(source)
    assert source.calls == [] and list(output.rglob("*.csv")) == []


@pytest.mark.parametrize("reply", [0, 302, 401, 402, 403, 404, 429, 500, b"not json"])
def test_missing_symbol_stops_the_run_without_showing_the_key(
    run_notebook, fake_source, replies, output, capsys, reply
):
    with pytest.raises(RuntimeError, match="No real data for: SYNA") as caught:
        run_notebook(fake_source({**replies, "SYNA": reply}))
    assert list(output.rglob("*.csv")) == []
    printed = capsys.readouterr()
    assert "SYNA: " in printed.out
    error, chain = caught.value, []
    while error:  # Also look at errors hidden behind this one.
        chain.append(repr(error) + repr(vars(error)))
        error = error.__cause__ or error.__context__
    shown = "".join(traceback.format_exception(caught.value))
    assert_key_hidden(output, printed.out, printed.err, shown, *chain)


def test_allow_partial_reports_the_missing_symbol(run_notebook, fake_source, replies):
    result = run_notebook(fake_source({**replies, "SYNA": 404}), ALLOW_PARTIAL=True)
    metadata = json.loads((result.run_dir / "metadata.json").read_text())
    assert metadata["symbols"]["unavailable"] == {"SYNA": "Symbol not found (HTTP 404)."}
    assert metadata["symbols"]["received"] == ["SPY", "SYNB"]
    summary = (result.run_dir / "quality_summary.md").read_text()
    assert "**Unavailable:** SYNA. Symbol not found" in summary
    processed = pd.read_csv(result.run_dir / "processed.csv")
    assert set(processed["symbol"]) == {"SPY", "SYNB"}


def test_source_notices_are_counted_but_their_text_is_never_shown(
    run_notebook, fake_source, replies, output, capsys
):
    text = "PROVIDER-NOTICE synthetic"
    prices = replies["SYNA"]
    marked = [{**prices[0], "warning": text}, *prices[1:], {"warning": text}]
    source = fake_source({**replies, "SYNA": marked})
    expected = {"SPY": 0, "SYNA": 2, "SYNB": 0}

    for source_or_cache in [source, fake_source({})]:  # The second run uses only the cache.
        result = run_notebook(source_or_cache)
        raw = result.raw[result.raw["symbol"] == "SYNA"]
        assert raw[list(prices[0])].to_dict("records") == prices  # Every price is kept.
        metadata = json.loads((result.run_dir / "metadata.json").read_text())
        assert metadata["source_notices"] == expected
        printed = capsys.readouterr()
        assert "Source notices: received for SYNA (2)." in printed.out
        summary = (result.run_dir / "quality_summary.md").read_text()
        assert "**Source notices:** received for SYNA (2)." in summary
        files = [path.read_text() for path in output.rglob("*") if path.is_file()]
        assert not any("PROVIDER-NOTICE" in shown for shown in [printed.out, printed.err, *files])


def test_cache_without_a_notice_count_says_not_recorded(run_notebook, fake_source, replies, output):
    run_notebook(fake_source(replies))
    path = next(output.glob("cache/SYNA_*.json"))
    saved = json.loads(path.read_text())
    del saved["source_notices"]  # As saved by an earlier version of the notebook
    path.write_text(json.dumps(saved))

    result = run_notebook(source := fake_source({}))
    assert source.calls == []
    metadata = json.loads((result.run_dir / "metadata.json").read_text())
    assert metadata["source_notices"] == {"SPY": 0, "SYNA": None, "SYNB": 0}
    summary = (result.run_dir / "quality_summary.md").read_text()
    assert "**Source notices:** not recorded for SYNA" in summary


def test_missing_benchmark_makes_the_gap_check_unavailable(
    run_notebook, fake_source, replies, capsys
):
    result = run_notebook(fake_source({**replies, "SPY": 404}), ALLOW_PARTIAL=True)
    cleaning = json.loads((result.run_dir / "metadata.json").read_text())["cleaning"]
    assert cleaning["weekdays_without_benchmark"] is None
    for item in cleaning["per_symbol"].values():
        assert item["missing_not_supplied"] is None and item["not_in_benchmark"] is None
    lines = [line.strip() for line in capsys.readouterr().out.splitlines()]
    heading = "Weekdays without a benchmark row (should be market holidays):"
    assert lines[lines.index(heading) + 1] == "unavailable"
    summary = (result.run_dir / "quality_summary.md").read_text()
    assert "which should be market holidays: unavailable\n" in summary
    assert "| SYNA | 86 | unavailable | 0 | 20 | 66 |" in summary


def test_summary_says_when_every_symbol_is_current(run_notebook, fake_source, replies):
    result = run_notebook(fake_source(replies))
    summary = (result.run_dir / "quality_summary.md").read_text()
    assert f"All symbols end on the same date, {END}" in summary
    assert "downloaded 2026-03-02T15:00:00+00:00 (UTC)" in summary
    assert "(behind)" not in summary


def test_summary_marks_symbols_that_are_not_up_to_date(run_notebook, fake_source, replies, output):
    last_date = replies["SYNA"][-16]["date"]
    del replies["SYNA"][-15:]  # Its latest 15 days are missing.
    for row in replies["SYNB"]:
        row["close"] = None  # No row passes the checks.
    run_notebook(fake_source(replies))
    path = next(output.glob("cache/SPY_*.json"))  # As if SPY was downloaded a day earlier
    saved = json.loads(path.read_text())
    path.write_text(json.dumps({**saved, "retrieved_at_utc": "2026-03-01T09:00:00+00:00"}))

    result = run_notebook(fake_source({}))
    summary = (result.run_dir / "quality_summary.md").read_text()
    assert f"Not up to date with the latest day, {END}: SYNA, SYNB\n" in summary
    assert f"| SPY | 86 | 0 | 0 | 20 | 66 | {END} |" in summary
    assert f"| SYNA | 71 | 15 | 0 | 20 | 51 | {last_date} (behind) |" in summary
    assert "| SYNB | 0 | 0 | 86 | 0 | 0 | no clean rows |" in summary
    times = "between 2026-03-01T09:00:00+00:00 and 2026-03-02T15:00:00+00:00 (UTC)"
    assert f"downloaded {times}" in summary


def test_colab_run_uses_the_secret(run_notebook, fake_source, replies, colab, output, capsys):
    result = run_notebook(fake_source(replies), DOWNLOAD_FILES=True)
    assert result.IN_COLAB is True
    assert {Path(path).name for path in colab.downloaded} == FILES
    printed = capsys.readouterr()
    assert_key_hidden(output, printed.out, printed.err)


def test_colab_without_secret_explains_what_to_do(
    run_notebook, fake_source, replies, colab, output
):
    def missing(name):
        raise colab.userdata.SecretNotFoundError(name)

    colab.userdata.get = missing
    with pytest.raises(RuntimeError, match="add a secret named EODHD_API_KEY"):
        run_notebook(fake_source(replies))
    assert list(output.rglob("*.csv")) == []


def test_drive_is_mounted_only_when_turned_on(colab, nb, monkeypatch, tmp_path):
    monkeypatch.delenv("MARKET_SENTINEL_OUTPUT_DIR")
    nb.Path = lambda path: tmp_path / str(path).lstrip("/")  # Keep /content inside tmp_path.
    assert nb.choose_output_dir(None, False) == tmp_path / "content/market_sentinel_data"
    assert colab.mounted == []
    folder = nb.choose_output_dir(None, True)
    assert folder == tmp_path / "content/drive/MyDrive/market_sentinel_data"
    assert colab.mounted == ["/content/drive"]


def test_notebook_is_saved_without_outputs():
    cells = json.loads((REPO / "notebooks" / "01_data_preparation.ipynb").read_text())["cells"]
    code = [cell for cell in cells if cell["cell_type"] == "code"]
    assert code
    assert all(cell["outputs"] == [] and cell["execution_count"] is None for cell in code)


def test_git_ignores_downloaded_data_but_not_project_files():
    cache = "cache/SPY_2025-02-27_2026-02-27"  # .tmp is left behind by an interrupted save.
    exports = [f"{cache}.json", f"{cache}.tmp"]
    exports += [f"runs/20260302T150000Z_x/{name}" for name in sorted(FILES)]
    ignored = [f"{folder}/{name}" for folder in ["data", "my_data"] for name in exports]
    visible = ["notebooks/01_data_preparation.ipynb"]
    visible += [f"tests/fixtures/{name}" for name in sorted(FILES)]
    command = ["git", "check-ignore", "--no-index", *ignored, *visible]
    result = subprocess.run(command, cwd=REPO, capture_output=True, text=True, check=False)
    assert result.stdout.split() == ignored
