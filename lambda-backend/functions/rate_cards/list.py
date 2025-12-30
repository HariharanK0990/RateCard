import json
from common.database import DatabaseSession
from common.models.rate_card import RateCard, RateCardStatus


def handler(event, context):
    """List all rate cards with optional filtering."""
    try:
        query_params = event.get("queryStringParameters") or {}

        with DatabaseSession() as db:
            query = db.query(RateCard)

            # Filter by status if provided
            status = query_params.get("status")
            if status:
                try:
                    status_enum = RateCardStatus(status)
                    query = query.filter(RateCard.status == status_enum)
                except ValueError:
                    return {
                        "statusCode": 400,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({
                            "error": f"Invalid status. Must be one of: {[e.value for e in RateCardStatus]}"
                        })
                    }

            # Pagination
            limit = int(query_params.get("limit", 50))
            offset = int(query_params.get("offset", 0))

            total = query.count()
            rate_cards = query.order_by(RateCard.created_at.desc()).offset(offset).limit(limit).all()

            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "items": [rc.to_dict() for rc in rate_cards],
                    "total": total,
                    "limit": limit,
                    "offset": offset
                })
            }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }
