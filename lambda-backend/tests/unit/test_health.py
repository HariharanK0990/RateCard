import json
from functions.health import check


def test_health_check():
    """Test health check returns healthy status."""
    event = {}
    context = {}

    response = check.handler(event, context)

    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == "healthy"
    assert body["service"] == "rate-card-api"
