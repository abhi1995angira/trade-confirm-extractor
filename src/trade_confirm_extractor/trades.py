import csv
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Literal


@dataclass(frozen=True)
class Trade:
    trade_id: int
    trade_date: date
    currency: str
    notional: Decimal
    direction: Literal["BUY", "SELL"]


def read_trades(path: Path) -> Iterator[Trade]:
    with open(path, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        next(reader, None)  # Skips the header row safely
        for row in reader:
            try:
                if row[2] == "":
                    raise ValueError("Currency cant be empty")
                if row[4] not in {"BUY", "SELL"}:
                    raise ValueError("Direction should be BUY or SELL")
                raw_item = [
                    int(row[0]),
                    datetime.strptime(row[1], "%Y%m%d").date(),
                    row[2],
                    Decimal(row[3]),
                    row[4],
                ]
                item = Trade(*raw_item)
            except (InvalidOperation, ValueError) as e:
                print(e)
                continue
            yield item


# use trades = list(read_trades)
def net_by_currency(trades: Iterable[Trade]) -> dict[str, Decimal]:
    # filtered_trades = list(filter(lambda x: x is not None, trades)) Not needed as we are filtering the malformed trades
    # in the generator function
    currency_net = defaultdict(Decimal)
    for trade in trades:
        if trade.direction == "BUY":
            currency_net[trade.currency] += trade.notional
        else:
            currency_net[trade.currency] -= trade.notional
    return currency_net
