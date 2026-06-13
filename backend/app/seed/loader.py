import json
from pathlib import Path

SEED_DIR = Path(__file__).parent


def load_json(filename: str) -> list | dict:
    path = SEED_DIR / filename
    with open(path) as f:
        return json.load(f)


def load_knowledge_base() -> list[dict]:
    return load_json("knowledge_base.json")


def load_mock_positions() -> list[dict]:
    return load_json("mock_positions.json")
