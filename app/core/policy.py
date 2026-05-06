import json
from pathlib import Path
from typing import Any

_POLICY_PATH = Path(__file__).resolve().parent.parent / "policy.json"


def _load() -> dict[str, Any]:
    with _POLICY_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


POLICY: dict[str, Any] = _load()
