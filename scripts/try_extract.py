"""Run the extractor on one test case and compare it with the answer key.

Run:  uv run python scripts/try_extract.py 1      (case number, default 1)
Each run is one API call: about one US cent on Opus, well inside the $5 budget.
"""

import json
import sys
from pathlib import Path

from trade_confirm_extractor.extract import extract
from trade_confirm_extractor.models import ContractNote

CASES = Path("data/cases")


def main() -> None:
    case_no = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    stem = CASES / f"case_{case_no:02d}"
    note_text = stem.with_suffix(".txt").read_text(encoding="utf-8")
    expected = json.loads(stem.with_suffix(".json").read_text(encoding="utf-8"))
    expected_note = ContractNote.model_validate(expected)

    note = extract(note_text)
    got = note.model_dump(mode="json")  # Pydantic: dates/Decimals become strings

    print(json.dumps(got, indent=2))
    if note != expected_note:
        print("MISMATCH")
        for field in ContractNote.model_fields:
            if getattr(note, field) != getattr(expected_note, field):
                print(
                    f"{field}: expected {getattr(expected_note, field)}, got {getattr(note, field)}"
                )
    else:
        print("MATCH")


if __name__ == "__main__":
    main()
