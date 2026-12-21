"""AWS Lambda Hello World."""

import json
from typing import Any


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    """Return a greeting and echo the incoming event."""
    event = event or {}
    name = event.get("name", "mundo")
    payload = {
        "message": f"Hola, {name}! Saludos desde AWS Lambda con Python.",
        "runtime": "python",
    }
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload, ensure_ascii=False),
    }
