"""AWS Lambda Hello World."""

import json


def lambda_handler(event, context):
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
