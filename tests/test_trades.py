"""Tests for trades.py, written as plain pytest functions.

pytest style: no TestCase class, no self.assertEqual. Each test is a function
whose name starts with test_, and it checks things with a bare `assert`.
"""

from decimal import Decimal
from pathlib import Path

import pytest

from trade_confirm_extractor.trades import net_by_currency, read_trades

HEADER = "trade_id,trade_date,currency,notional,direction\n"


@pytest.fixture
def trades_csv(tmp_path: Path) -> Path:
    """Write a small CSV into a fresh temp folder and return its path.

    tmp_path is a built-in pytest fixture: a new empty folder for every test,
    deleted afterwards. Any test that takes `trades_csv` as a parameter gets
    this file, so tests never depend on a real file sitting in the repo.
    """
    path = tmp_path / "trades.csv"
    path.write_text(
        HEADER
        + "1,20261101,USD,100,BUY\n"
        + "2,20261102,USD,40,SELL\n"
        + "3,20261103,CAD,240,SELL\n",
        encoding="utf-8",
    )
    return path


# Worked example: read this one, then write the TODOs below in the same style.
def test_reads_all_valid_rows(trades_csv: Path) -> None:
    trades = list(read_trades(trades_csv))
    assert len(trades) == 3
    assert trades[0].trade_id == 1
    assert trades[0].notional == Decimal(100)


def test_net_by_currency(trades_csv: Path) -> None:
    trades = list(read_trades(trades_csv))
    currency_net = net_by_currency(trades)
    assert currency_net["USD"] == 60
    assert currency_net["CAD"] == -240


@pytest.mark.parametrize(
    "bad_row",
    [
        "2,20261102,,40,BUY",  # blank currency
        "3,20261105,USD,40,HOLD",  # bad direction
        "4,20261103,CAD,abc,SELL",  # bad notional
    ],
)
def test_skips_bad_row(tmp_path: Path, bad_row: str) -> None:
    path = tmp_path / "trades.csv"
    path.write_text(
        HEADER + "1,20261101,USD,100,BUY\n" + bad_row + "\n", encoding="utf-8"
    )
    clean_trades = list(read_trades(path))
    assert len(clean_trades) == 1
    assert clean_trades[0].trade_id == 1
