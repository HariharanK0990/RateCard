import json
from common.database import DatabaseSession
from common.models.rate_card import RateCard


def handler(event, context):
    """Delete a rate card by ID."""
    try:
        path_params = event.get("pathParameters") or {}
        rate_card_id = path_params.get("id")

        if not rate_card_id:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Missing rate card ID"})
            }

        with DatabaseSession() as db:
            rate_card = db.query(RateCard).filter(RateCard.id == rate_card_id).first()

            if not rate_card:
                return {
                    "statusCode": 404,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Rate card not found"})
                }

            db.delete(rate_card)
            db.commit()

            return {
                "statusCode": 204,
                "headers": {"Content-Type": "application/json"},
                "body": ""
            }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }
