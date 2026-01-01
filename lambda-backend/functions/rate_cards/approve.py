import json
from datetime import datetime, timezone
from common.database import DatabaseSession
from common.models.rate_card import RateCard, RateCardVersion, VersionStatus
from common.models.user import User


def handler(event, context):
    """Approve a pending rate card version."""
    try:
        headers = event.get("headers") or {}
        user_id = headers.get("X-User-Id") or headers.get("x-user-id")

        if not user_id:
            return {
                "statusCode": 401,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Missing X-User-Id header"})
            }

        path_params = event.get("pathParameters") or {}
        rate_card_id = path_params.get("id")

        if not rate_card_id:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Missing rate card ID"})
            }

        with DatabaseSession() as db:
            # Verify user exists and can approve
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return {
                    "statusCode": 401,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "User not found"})
                }

            if not user.can_approve():
                return {
                    "statusCode": 403,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Only CCO or Sales Lead can approve rate cards"})
                }

            # Get rate card and latest version
            rate_card = db.query(RateCard).filter(RateCard.id == rate_card_id).first()
            if not rate_card:
                return {
                    "statusCode": 404,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Rate card not found"})
                }

            latest_version = rate_card.latest_version
            if not latest_version:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Rate card has no versions"})
                }

            # Can only approve pending versions
            if latest_version.status != VersionStatus.PENDING_APPROVAL:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({
                        "error": f"Cannot approve rate card with status '{latest_version.status.value}'. Must be 'pending_approval'"
                    })
                }

            # Deactivate previous active version if exists
            if rate_card.active_version and rate_card.active_version.id != latest_version.id:
                rate_card.active_version.is_active = False

            # Approve and activate the version
            latest_version.status = VersionStatus.APPROVED
            latest_version.is_active = True
            latest_version.approved_by_id = user_id
            latest_version.approved_at = datetime.now(timezone.utc)

            db.commit()
            db.refresh(rate_card)

            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "message": "Rate card approved successfully",
                    "rate_card": rate_card.to_dict(include_versions=True)
                })
            }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }
