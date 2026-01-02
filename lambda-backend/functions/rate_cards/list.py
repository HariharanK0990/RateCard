import json
from sqlalchemy.orm import joinedload
from common.database import DatabaseSession
from common.models.rate_card import RateCard, RateCardVersion, VersionStatus
from common.models.user import User


def handler(event, context):
    """List all rate cards with optional filtering by latest version status."""
    try:
        headers = event.get("headers") or {}
        user_id = headers.get("X-User-Id") or headers.get("x-user-id")

        if not user_id:
            return {
                "statusCode": 401,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Missing X-User-Id header"})
            }

        query_params = event.get("queryStringParameters") or {}

        with DatabaseSession() as db:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return {
                    "statusCode": 401,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "User not found"})
                }

            if not user.can_view():
                return {
                    "statusCode": 403,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "You do not have permission to view rate cards"})
                }

            query = db.query(RateCard).options(joinedload(RateCard.versions))

            # Filter by status of latest version if provided
            status = query_params.get("status")
            if status:
                try:
                    status_enum = VersionStatus(status)
                    # Subquery to get rate cards where latest version has the status
                    subquery = (
                        db.query(RateCardVersion.rate_card_id)
                        .filter(RateCardVersion.status == status_enum)
                        .distinct()
                        .subquery()
                    )
                    query = query.filter(RateCard.id.in_(subquery))
                except ValueError:
                    return {
                        "statusCode": 400,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({
                            "error": f"Invalid status. Must be one of: {[e.value for e in VersionStatus]}"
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
                    "items": [rc.to_dict(include_versions=True) for rc in rate_cards],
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
