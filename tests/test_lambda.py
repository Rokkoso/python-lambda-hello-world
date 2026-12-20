import json

from lambda_function import lambda_handler


def test_lambda_returns_hello_world():
    response = lambda_handler({}, None)

    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["message"] == "Hola, mundo! Saludos desde AWS Lambda con Python."
    assert body["runtime"] == "python"


def test_lambda_uses_name_from_event():
    response = lambda_handler({"name": "Andres"}, None)

    body = json.loads(response["body"])
    assert body["message"].startswith("Hola, Andres!")
