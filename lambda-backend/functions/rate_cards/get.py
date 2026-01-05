import json
from sqlalchemy.orm import joinedload
from common.database import DatabaseSession
from common.models.rate_card import RateCard
from common.models.user import User
from common.response import success, error


def handler(event, context):
    """Get a rate card by ID with all versions."""
    try:
        headers = event.get("headers") or {}
        user_id = headers.get("X-User-Id") or headers.get("x-user-id")

        if not user_id:
            return error(401, "Missing X-User-Id header")

        path_params = event.get("pathParameters") or {}
        rate_card_id = path_params.get("rate_card_id")

        if not rate_card_id:
            return error(400, "Missing rate card ID")

        with DatabaseSession() as db:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return error(401, "User not found")

            if not user.can_view():
                return error(403, "You do not have permission to view rate cards")

            rate_card = (
                db.query(RateCard)
                .options(joinedload(RateCard.versions))
                .filter(RateCard.id == rate_card_id)
                .first()
            )

            if not rate_card:
                return error(404, "Rate card not found")

            return success(rate_card.to_dict(include_versions=True))

    except Exception as e:
        return error(500, str(e))
