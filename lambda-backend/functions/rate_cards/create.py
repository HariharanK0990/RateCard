import json
from common.database import DatabaseSession
from common.models.rate_card import RateCard, PricingModel


def handler(event, context):
    """Create a new rate card."""
    try:
        body = json.loads(event.get("body") or "{}")

        # Validate required fields
        required = ["name", "currency", "hsn_code", "pricing_model"]
        missing = [f for f in required if f not in body]
        if missing:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": f"Missing required fields: {missing}"})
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
            rate_card = RateCard(
                name=body["name"],
                description=body.get("description"),
                currency=body["currency"],
                hsn_code=body["hsn_code"],
                pricing_model=pricing_model,
                base_price=body.get("base_price")
            )
            db.add(rate_card)
            db.commit()
            db.refresh(rate_card)

            return {
                "statusCode": 201,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps(rate_card.to_dict())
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
