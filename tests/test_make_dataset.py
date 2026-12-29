"""Sanity checks on the synthetic dataset generator.

These guard the answer keys: if make_dataset has a bug, every later eval
score is wrong, so it's worth a few cheap tests.
"""

import json
import random
from decimal import Decimal

import make_dataset  # found via pythonpath = ["scripts"] in pyproject.toml
import pytest

from trade_confirm_extractor.models import ContractNote

SEEDS = range(50)  # 50 different random notes per test


@pytest.mark.parametrize("seed", SEEDS)
def test_trade_date_is_a_weekday(seed: int) -> None:
    note = make_dataset.make_note(random.Random(seed), case_no=1)
    assert note.trade_date.weekday() < 5


@pytest.mark.parametrize("seed", SEEDS)
def test_net_amount_adds_up(seed: int) -> None:
    note = make_dataset.make_note(random.Random(seed), case_no=1)
    sells = sum((t.price * t.qty for t in note.trades if t.side == "SELL"), Decimal(0))
    buys = sum((t.price * t.qty for t in note.trades if t.side == "BUY"), Decimal(0))
    assert note.net_amount == sells - buys - note.charges.total


def test_to_json_round_trips() -> None:
    note = make_dataset.make_note(random.Random(1), case_no=1)
    json_dict = note.model_dump(mode="json")
    json_str = json.dumps(json_dict)
    loaded_dict = json.loads(json_str)

    assert loaded_dict == json_dict
    assert isinstance(loaded_dict["net_amount"], str)
    assert ContractNote.model_validate(loaded_dict) == note


def test_same_seed_same_note() -> None:
    note1 = make_dataset.make_note(random.Random(42), case_no=1)
    note2 = make_dataset.make_note(random.Random(42), case_no=1)

    assert note1 == note2


def test_no_settlement() -> None:
    note = make_dataset.make_note(random.Random(42), case_no=18)
    assert note.settlement_no is None
    assert "Settlement" not in make_dataset.render_txt(note, 18)


def test_email_render() -> None:
    render = make_dataset.render_txt(make_dataset.make_note(random.Random(42), 19), 19)
    assert render.endswith("\nThanks\nSanjay Malhotra\n")


def test_format_inr() -> None:
    assert make_dataset.format_inr(Decimal("115357.00")) == "1,15,357.00"
