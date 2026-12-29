"""Generate the synthetic contract-note test set.

For each case this script invents one ContractNote in memory, then writes:
  data/cases/case_NN.txt   the note as text (what the extractor will read)
  data/cases/case_NN.json  the correct answer (what the extractor is graded against)

Both files come from the same object, so they always agree.

Run:  uv run python scripts/make_dataset.py
"""

import json
import random
from datetime import date, time
from decimal import Decimal
from pathlib import Path

from babel.numbers import format_decimal

from trade_confirm_extractor.models import SIDES, Charges, ContractNote, Side, TradeLine

OUT_DIR = Path("data/cases")
NUM_CASES = 20
SEED = 42  # fixed seed: the same 20 cases every run

TWO_PLACES = Decimal("0.01")

# (symbol, ISIN, rough price in INR). Real NSE stocks, made-up trades.
STOCKS: list[tuple[str, str, int]] = [
    ("INFY", "INE009A01021", 1500),
    ("HDFCBANK", "INE040A01034", 1700),
    ("RELIANCE", "INE002A01018", 1300),
    ("TCS", "INE467B01029", 3500),
    ("ITC", "INE154A01025", 420),
    ("ICICIBANK", "INE090A01021", 1300),
    ("SBIN", "INE062A01020", 800),
    ("LT", "INE018A01030", 3600),
    ("BHARTIARTL", "INE397D01024", 1600),
    ("ASIANPAINT", "INE021A01026", 2400),
]

# Charge rates (roughly NSE equity delivery). Exactness does not matter;
# what matters is that the .txt and .json agree.
STT_RATE = Decimal("0.001")  # 0.1% of total turnover
EXCHANGE_TXN_RATE = Decimal("0.0000297")  # 0.00297% of turnover
SEBI_FEE_RATE = Decimal("0.000001")  # 0.0001% of turnover
STAMP_DUTY_RATE = Decimal("0.00015")  # 0.015% of BUY value only
GST_RATE = Decimal("0.18")  # 18% of (brokerage + exchange_txn + sebi_fee)


def make_trade(rng: random.Random, given_exchange: str | None = None) -> TradeLine:
    """Invent one random trade line."""
    symbol, isin, base_price = rng.choice(STOCKS)
    price = Decimal(str(base_price * rng.uniform(0.95, 1.05))).quantize(TWO_PLACES)
    side = rng.choice(SIDES)
    qty = rng.randint(1, 100)
    exchange = given_exchange or ("NSE" if rng.random() < 0.9 else "BSE")
    order_no = f"1300{rng.randint(0, 10**12 - 1):012d}"
    trade_no = str(rng.randint(10**7, 10**8 - 1))

    rand_sec = rng.randint(
        9 * 3600 + 15 * 60, 15 * 3600 + 30 * 60
    )  # start_sec and end_sec for 9:15 and 15:30
    hours, remainder = divmod(rand_sec, 3600)
    minutes, seconds = divmod(remainder, 60)
    trade_time = time(hours, minutes, seconds)

    return TradeLine(
        order_no=order_no,
        trade_no=trade_no,
        trade_time=trade_time,
        symbol=symbol,
        isin=isin,
        exchange=exchange,
        side=side,
        qty=qty,
        price=price,
    )


def side_value(trades: list[TradeLine], side: Side) -> Decimal:
    return sum((x.price * x.qty for x in trades if x.side == side), Decimal(0))


def make_charges(trades: list[TradeLine]) -> Charges:
    """Work out the charges for one note from its trades."""
    turnover = sum((x.price * x.qty for x in trades), Decimal(0))
    buy_value = side_value(trades, "BUY")
    brokerage = Decimal("0.00")
    stt = (turnover * STT_RATE).quantize(TWO_PLACES)
    exchange_txn = (turnover * EXCHANGE_TXN_RATE).quantize(TWO_PLACES)
    sebi_fee = (turnover * SEBI_FEE_RATE).quantize(TWO_PLACES)
    stamp_duty = (buy_value * STAMP_DUTY_RATE).quantize(TWO_PLACES)
    gst = ((brokerage + exchange_txn + sebi_fee) * GST_RATE).quantize(TWO_PLACES)

    return Charges(
        brokerage=brokerage,
        stt=stt,
        exchange_txn=exchange_txn,
        sebi_fee=sebi_fee,
        stamp_duty=stamp_duty,
        gst=gst,
    )


def make_note(rng: random.Random, case_no: int) -> ContractNote:
    """Invent one whole contract note: 1 to 4 trades plus charges and net amount."""
    trades_count = (
        1
        if 0 < case_no < 9
        else rng.randint(2, 4)
        if 8 < case_no < 15
        else rng.randint(1, 4)
    )
    trades = [
        (make_trade(rng, "BSE") if 14 < case_no < 17 else make_trade(rng))
        for _ in range(trades_count)
    ]
    charges = make_charges(trades)
    trade_date = None
    while trade_date is None or trade_date.weekday() >= 5:
        trade_date = date(2026, 11, rng.randint(1, 30))
    contract_note_no = f"CNT-26/27-{rng.randint(0, 10**7 - 1):07d}"
    settlement_no = f"{rng.randint(0, 10**7 - 1):07d}" if case_no != 18 else None
    sell_value = side_value(trades, "SELL")
    buy_value = side_value(trades, "BUY")
    net_amount = sell_value - buy_value - charges.total
    return ContractNote(
        contract_note_no=contract_note_no,
        trade_date=trade_date,
        settlement_no=settlement_no,
        trades=trades,
        charges=charges,
        net_amount=net_amount,
    )


def format_inr(num: Decimal) -> str:
    return format_decimal(num, format="#,##,##0.00", locale="en_IN")


def render_txt(note: ContractNote, case_no: int) -> str:
    """Turn a ContractNote into text laid out like a broker contract note."""
    settlement = note.settlement_no
    extra_lines_email_view = [
        "Hi Rahul,\n",
        "Sending yesterday's contract note, can you check the charges?\n",
    ]
    extra_lines_email_signoff = ["\nThanks", "Sanjay Malhotra"]
    dt = note.trade_date
    fmt = format_inr if case_no == 20 else str

    lines = [
        "CONTRACT NOTE CUM TAX INVOICE (synthetic)",
        f"Contract Note No: {note.contract_note_no}",
        f"Trade Date: {(dt.strftime('%d/%m/%Y') if case_no != 17 else f'{dt.day} {dt:%b %Y}')}    "
        + (f"Settlement No: {settlement}" if note.settlement_no is not None else ""),
        "",
        (
            f"{'Order No':<18}{'Trade No':<10}{'Time':<10}{'Symbol':<12}{'ISIN':<14}"
            f"{'Exch':<6}{'B/S':<5}{'Qty':>5}{'Rate':>10}"
        ),
    ]
    for t in note.trades:
        lines.append(
            f"{t.order_no:<18}{t.trade_no:<10}{t.trade_time.strftime('%H:%M:%S'):<10}"
            f"{t.symbol:<12}{t.isin:<14}{t.exchange:<6}{t.side:<5}{t.qty:>5}{fmt(t.price):>10}"
        )

    c = note.charges
    charge_rows = [
        ("Brokerage", c.brokerage),
        ("STT", c.stt),
        ("Exchange Txn", c.exchange_txn),
        ("SEBI Fee", c.sebi_fee),
        ("Stamp Duty", c.stamp_duty),
        ("GST", c.gst),
        ("Total Charges", c.total),
        ("Net Amount", note.net_amount),
    ]
    lines.append("")
    lines.extend(f"{label:<14}{fmt(amount):>12}" for label, amount in charge_rows)
    final_lines = (
        (extra_lines_email_view + lines + extra_lines_email_signoff)
        if case_no == 19
        else lines
    )
    return "\n".join(final_lines) + "\n"


def main() -> None:
    rng = random.Random(SEED)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for case_no in range(1, NUM_CASES + 1):
        note = make_note(rng, case_no)
        stem = OUT_DIR / f"case_{case_no:02d}"
        stem.with_suffix(".txt").write_text(render_txt(note, case_no), encoding="utf-8")
        stem.with_suffix(".json").write_text(
            json.dumps(note.model_dump(mode="json"), indent=2) + "\n", encoding="utf-8"
        )
    print(f"Wrote {NUM_CASES} cases to {OUT_DIR}/")


if __name__ == "__main__":
    main()
