"""Send a contract note to Claude and get a validated ContractNote back.

Week 2 core: structured output. Instead of asking Claude for JSON and parsing
it by hand, we pass our Pydantic model as `output_format` to
`client.messages.parse(...)`. The API constrains the reply to the model's JSON
schema, and the SDK validates it into a ContractNote for us.

Setup (once):
  uv add anthropic pydantic python-dotenv
  copy .env.example to .env and paste your API key into it
"""

from pathlib import Path

import anthropic
from dotenv import load_dotenv

from trade_confirm_extractor.models import ContractNote

load_dotenv()  # reads ANTHROPIC_API_KEY from .env into the environment

MODEL = "claude-opus-5-6"  # Week 3 compares this against Sonnet and Haiku
PROMPT_PATH = Path(__file__).parents[2] / "prompts" / "extract.md"

client = anthropic.Anthropic()  # picks up ANTHROPIC_API_KEY automatically


def load_system_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def extract(note_text: str) -> ContractNote:
    """Extract one contract note. Raises if Claude did not finish cleanly."""
    response = client.messages.parse(
        model=MODEL,
        max_tokens=16000,
        system=load_system_prompt(),
        messages=[{"role": "user", "content": note_text}],
        output_format=ContractNote,
    )
    if response.stop_reason != "end_turn":
        raise RuntimeError(f"No usable output: {response.stop_reason}")
    return response.parsed_output
