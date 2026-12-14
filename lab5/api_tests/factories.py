from typing import Any
from uuid import uuid4


def make_task(**overrides: Any) -> dict[str, Any]:
    reference = uuid4()
    payload = {
        "reference": str(reference),
        "title": f"Учебная задача {reference.hex}",
        "status": "open",
        "priority": 3,
    }
    payload.update(overrides)
    return payload
