import json
from common.database import DatabaseSession
from common.models.rate_card import RateCard, RateCardStatus, PricingModel


def handler(event, context):
    """Update a rate card by ID."""
    try:
        path_params = event.get("pathParameters") or {}
        rate_card_id = path_params.get("id")

        if not rate_card_id:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Missing rate card ID"})
            }

        body = json.loads(event.get("body") or "{}")

        with DatabaseSession() as db:
            rate_card = db.query(RateCard).filter(RateCard.id == rate_card_id).first()

            if not rate_card:
                return {
                    "statusCode": 404,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Rate card not found"})
                }

            # Validate and update fields
            updatable_fields = ["name", "description", "currency", "hsn_code", "base_price"]
            for field in updatable_fields:
                if field in body:
                    setattr(rate_card, field, body[field])

            # Handle enum fields separately
            if "pricing_model" in body:
                try:
                    rate_card.pricing_model = PricingModel(body["pricing_model"])
                except ValueError:
                    return {
                        "statusCode": 400,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({
                            "error": f"Invalid pricing_model. Must be one of: {[e.value for e in PricingModel]}"
                        })
                    }

            if "status" in body:
                try:
                    rate_card.status = RateCardStatus(body["status"])
                except ValueError:
                    return {
                        "statusCode": 400,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({
                            "error": f"Invalid status. Must be one of: {[e.value for e in RateCardStatus]}"
                        })
                    }

            db.commit()
            db.refresh(rate_card)

            return {
                "statusCode": 200,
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
