# TODO(Abhi), Week 2 step 1: convert these three dataclasses to Pydantic models.
#   - `from pydantic import BaseModel, ConfigDict`
#   - class TradeLine(BaseModel): ...  (same fields; drop @dataclass)
#   - keep them immutable: model_config = ConfigDict(frozen=True)
#   - Pydantic does what dataclasses never did: it checks types and converts
#     "1536.23" -> Decimal, "2026-11-19" -> date when you build a model.
#   - Charges.total stays a @property; Pydantic ignores properties.
#   - Then simplify scripts/make_dataset.py: to_json(note) becomes
#     note.model_dump(mode="json"), and asdict is no longer needed.
#   Check: `uv run pytest` must still pass after the change.

from datetime import date, time
from decimal import Decimal
from typing import Literal, get_args

from pydantic import BaseModel, ConfigDict

# Allowed values
Side = Literal["BUY", "SELL"]
Exchange = Literal["NSE", "BSE"]

SIDES: tuple[Side, ...] = get_args(Side)
EXCHANGES: tuple[Exchange, ...] = get_args(Exchange)


class TradeLine(BaseModel):
    order_no: str
    trade_no: str
    trade_time: time
    symbol: str
    isin: str
    exchange: Exchange
    side: Side
    qty: int
    price: Decimal

    model_config = ConfigDict(frozen=True)


class Charges(BaseModel):
    brokerage: Decimal
    stt: Decimal
    exchange_txn: Decimal
    sebi_fee: Decimal
    stamp_duty: Decimal
    gst: Decimal

    @property
    def total(self) -> Decimal:
        return (
            self.brokerage
            + self.stt
            + self.exchange_txn
            + self.sebi_fee
            + self.stamp_duty
            + self.gst
        )

    model_config = ConfigDict(frozen=True)


class ContractNote(BaseModel):
    contract_note_no: str
    trade_date: date
    settlement_no: str | None  # None for the "missing" messy case
    trades: list[TradeLine]  # one note, 1 to 4 trade lines
    charges: Charges
    net_amount: Decimal

    model_config = ConfigDict(frozen=True)
