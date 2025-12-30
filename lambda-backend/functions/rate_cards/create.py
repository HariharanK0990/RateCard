import json
from common.database import DatabaseSession
from common.models.rate_card import RateCard, RateCardVersion, CodeType, PricingModel


def handler(event, context):
    """Create a new rate card with initial draft version."""
    try:
        headers = event.get("headers") or {}
        user_id = headers.get("X-User-Id") or headers.get("x-user-id")

        if not user_id:
            return {
                "statusCode": 401,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Missing X-User-Id header"})
            }

        body = json.loads(event.get("body") or "{}")

        # Validate required fields
        required = ["name", "code_type", "code", "pricing_model", "currency"]
        missing = [f for f in required if f not in body]
        if missing:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": f"Missing required fields: {missing}"})
            }

        # Validate code_type enum
        try:
            code_type = CodeType(body["code_type"])
        except ValueError:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "error": f"Invalid code_type. Must be one of: {[e.value for e in CodeType]}"
                })
            }

        # Validate pricing_model enum
        try:
            pricing_model = PricingModel(body["pricing_model"])
        except ValueError:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "error": f"Invalid pricing_model. Must be one of: {[e.value for e in PricingModel]}"
                })
            }

        with DatabaseSession() as db:
            # Create rate card
            rate_card = RateCard(
                name=body["name"],
                code_type=code_type,
                code=body["code"]
            )
            db.add(rate_card)
            db.flush()  # Get rate_card.id

            # Create initial draft version
            version = RateCardVersion(
                rate_card_id=rate_card.id,
                version=1,
                pricing_model=pricing_model,
                pricing_config=body.get("pricing_config", {}),
                currency=body["currency"],
                description=body.get("description"),
                created_by_id=user_id
            )
            db.add(version)
            db.commit()
            db.refresh(rate_card)

            return {
                "statusCode": 201,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps(rate_card.to_dict(include_versions=True))
            }

    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Invalid JSON body"})
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }
