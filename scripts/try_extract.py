"""Run the extractor on one test case and compare it with the answer key.

Run:  uv run python scripts/try_extract.py 1      (case number, default 1)
Each run is one API call: about one US cent on Opus, well inside the $5 budget.
"""

import json
import sys
from pathlib import Path

from trade_confirm_extractor.extract import extract

CASES = Path("data/cases")


def main() -> None:
    case_no = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    stem = CASES / f"case_{case_no:02d}"
    note_text = stem.with_suffix(".txt").read_text(encoding="utf-8")
    expected = json.loads(stem.with_suffix(".json").read_text(encoding="utf-8"))

    note = extract(note_text)
    got = note.model_dump(mode="json")  # Pydantic: dates/Decimals become strings

    print(json.dumps(got, indent=2))
    # TODO(Abhi): compare `got` with `expected` field by field and print each
    #   field that differs, e.g. "net_amount: expected -44603.50, got -44603.5".
    #   Start with the top-level fields; trades and charges are nested.
    #   Week 3 turns this into the full eval harness over all 20 cases.


if __name__ == "__main__":
    main()
