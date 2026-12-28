"""Shared helpers: load notebook cells, and build labelled synthetic data. Always offline."""

import json
import os
import socket
import sys
import time
import types
import urllib.error
import urllib.parse
import urllib.request  # Loads ssl before the network guard replaces socket.
from datetime import UTC, datetime
from pathlib import Path

os.environ["MPLBACKEND"] = "Agg"  # Draw charts in memory. Set before matplotlib is imported.

import numpy as np
import pandas as pd
import pytest

REPO = Path(__file__).resolve().parents[1]
# The variable lets the same tests run against a deliberately broken copy (TEST-1).
NOTEBOOK = Path(
    os.environ.get("MARKET_SENTINEL_NOTEBOOK", REPO / "notebooks" / "01_data_preparation.ipynb")
)
FAKE_KEY = "FAKE-KEY-synthetic-123"
NOW = datetime(2026, 3, 2, 15, 0, tzinfo=UTC)
START, END = "2025-10-30", "2026-02-27"  # 120 calendar days
FUNCTION_CELLS = [
    "setup-functions", "collect-download-functions", "collect-store-functions",
    "clean-functions", "normalize-functions", "export-functions",
]  # fmt: skip


class FrozenDatetime(datetime):
    """A clock that always shows NOW."""

    @classmethod
    def now(cls, tz=None):
        return cls.fromisoformat(NOW.isoformat()).astimezone(tz)


class Namespace(dict):
    """Notebook variables, readable and replaceable as attributes: nb.clean_prices(...)."""

    __getattr__ = dict.__getitem__
    __setattr__ = dict.__setitem__

    def run(self, cell_id, source):
        # Safe: it runs only this repository's own notebook.
        exec(compile(source, f"<cell {cell_id}>", "exec"), self)  # noqa: S102
        if cell_id == "setup-imports":
            self["datetime"] = FrozenDatetime


class FakeSource:
    """Stands in for the web. A reply is a list of rows, raw bytes or an HTTP status.

    A tuple of replies is used one per call. An unknown symbol answers 404.
    """

    def __init__(self, replies):
        self.replies = dict(replies)
        self.calls = []
        self.headers = {}

    def __call__(self, request):
        symbol = urllib.parse.urlsplit(request.full_url).path.split("/")[-1].removesuffix(".US")
        self.calls.append(symbol)
        reply = self.replies.get(symbol, 404)
        if isinstance(reply, tuple):
            reply = reply[self.calls.count(symbol) - 1]
        if reply == 0:
            raise urllib.error.URLError(f"cannot reach {request.full_url}")
        if isinstance(reply, int):  # Like urllib, the error carries the address and the key.
            url = request.full_url
            raise urllib.error.HTTPError(url, reply, f"failed: {url}", self.headers, None)
        return FakeResponse(reply if isinstance(reply, bytes) else json.dumps(reply).encode())


class FakeResponse:
    status = 200

    def __init__(self, body):
        self.body = body

    def read(self, limit):
        return self.body[:limit]

    def __enter__(self):
        return self

    def __exit__(self, *details):
        return None


def code_cells():
    cells = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
    return {cell["id"]: "".join(cell["source"]) for cell in cells if cell["cell_type"] == "code"}


def build_synthetic_rows(seed, start=START, end=END):
    """Made-up daily rows in the source's format. Christmas is left out as a holiday."""
    days = pd.bdate_range(start, end).drop(pd.Timestamp("2025-12-25"))
    random = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(random.normal(0, 0.01, len(days))))
    opened = close * (1 + random.normal(0, 0.003, len(days)))
    volume = random.integers(1_000_000, 5_000_000, len(days))
    return [
        {
            "date": f"{day:%Y-%m-%d}",
            "open": round(float(o), 4),
            "high": round(float(max(o, c)) * 1.005, 4),
            "low": round(float(min(o, c)) * 0.995, 4),
            "close": round(float(c), 4),
            "adjusted_close": round(float(c) * 0.98, 4),
            "volume": int(v),
        }
        for day, o, c, v in zip(days, opened, close, volume, strict=True)
    ]


def scale_prices(row, factor):
    for column in ["open", "high", "low", "close", "adjusted_close"]:
        row[column] = round(row[column] * factor, 4)


@pytest.fixture(autouse=True)
def offline(monkeypatch, tmp_path):
    """Fail on any connection, record waits instead of sleeping, and write only to tmp_path."""

    def refuse(*args, **kwargs):
        raise AssertionError("A test tried to use the network.")

    for name in ["socket", "create_connection", "getaddrinfo"]:
        monkeypatch.setattr(socket, name, refuse)
    monkeypatch.setenv("MARKET_SENTINEL_OUTPUT_DIR", str(tmp_path / "synthetic_output"))
    monkeypatch.setenv("EODHD_API_KEY", FAKE_KEY)


@pytest.fixture
def waits(monkeypatch):
    seconds = []
    monkeypatch.setattr(time, "sleep", seconds.append)
    return seconds


@pytest.fixture
def nb(waits):
    """The notebook's functions, without running any of its steps."""
    cells, names = code_cells(), Namespace(__name__="notebook")
    for cell_id in ["setup-imports", *FUNCTION_CELLS]:
        names.run(cell_id, cells[cell_id])
    names.real_open_url = names.open_url
    names.open_url = FakeSource({})
    return names


@pytest.fixture
def synthetic_rows():
    return build_synthetic_rows


@pytest.fixture
def scale_row():
    return scale_prices


@pytest.fixture
def synthetic_raw(nb):
    """Build a raw table from {symbol: rows}."""

    def build(rows_by_symbol):
        saved_at = NOW.isoformat()
        return nb.build_raw_table(
            {s: {"retrieved_at_utc": saved_at, "rows": r} for s, r in rows_by_symbol.items()}
        )

    return build


@pytest.fixture
def fake_source():
    return FakeSource


@pytest.fixture
def run_notebook(waits):
    """Run every code cell in order, like Run All, on synthetic data."""

    def run(source, **settings):
        names = Namespace(__name__="notebook")
        settings = {"SYMBOLS": ["SYNA", "SYNB"], "END_DATE": END, "LOOKBACK_DAYS": 120, **settings}
        try:
            for cell_id, text in code_cells().items():
                names.run(cell_id, text)
                if cell_id == "setup-settings":
                    assert set(settings) <= set(names), "A setting was renamed."
                    names.update(settings)
                if cell_id == "collect-download-functions":
                    names.open_url = source
                    names.SOURCE_IS_SYNTHETIC = True  # Label the made-up data (DI-6).
        finally:
            if "plt" in names:
                names.plt.close("all")
        return names

    return run


@pytest.fixture
def colab(monkeypatch):
    """A stand-in for google.colab. Tests can replace colab.userdata.get."""
    errors = {
        name: type(name, (Exception,), {})
        for name in ["SecretNotFoundError", "NotebookAccessError", "TimeoutException"]
    }
    module = types.ModuleType("google.colab")
    module.userdata = types.SimpleNamespace(get=lambda name: FAKE_KEY, **errors)
    module.mounted, module.downloaded = [], []
    module.drive = types.SimpleNamespace(mount=module.mounted.append)
    module.files = types.SimpleNamespace(download=module.downloaded.append)
    package = types.ModuleType("google")
    package.colab = module
    monkeypatch.setitem(sys.modules, "google", package)
    monkeypatch.setitem(sys.modules, "google.colab", module)
    monkeypatch.delenv("EODHD_API_KEY")
    return module
