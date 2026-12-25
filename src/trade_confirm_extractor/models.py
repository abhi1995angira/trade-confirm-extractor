from dataclasses import dataclass
from datetime import date, time
from decimal import Decimal
from typing import Literal, get_args

# Allowed values
Side = Literal["BUY", "SELL"]
Exchange = Literal["NSE", "BSE"]

SIDES: tuple[Side, ...] = get_args(Side)
EXCHANGES: tuple[Exchange, ...] = get_args(Exchange)


@dataclass(frozen=True)
class TradeLine:
    order_no: str
    trade_no: str
    trade_time: time
    symbol: str
    isin: str
    exchange: Exchange
    side: Side
    qty: int
    price: Decimal


@dataclass(frozen=True)
class Charges:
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


@dataclass(frozen=True)
class ContractNote:
    contract_note_no: str
    trade_date: date
    settlement_no: str | None  # None for the "missing" messy case
    trades: list[TradeLine]  # one note, 1 to 4 trade lines
    charges: Charges
    net_amount: Decimal
