import json
from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, ValidationError
from common.database import DatabaseSession
from common.models.rate_card import RateCard, VersionStatus
from common.models.user import User


class RejectRequest(BaseModel):
    reason: Optional[str] = None


def handler(event, context):
    """Reject a pending rate card version."""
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

        body = json.loads(event.get("body") or "{}")

        try:
            request = RejectRequest.model_validate(body)
        except ValidationError as e:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": e.errors()})
            }

        with DatabaseSession() as db:
            # Verify user exists and can approve (approvers can also reject)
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
                    "body": json.dumps({"error": "Only CCO or Sales Lead can reject rate cards"})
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

            # Can only reject pending versions
            if latest_version.status != VersionStatus.PENDING_APPROVAL:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({
                        "error": f"Cannot reject rate card with status '{latest_version.status.value}'. Must be 'pending_approval'"
                    })
                }

            # Reject the version
            latest_version.status = VersionStatus.REJECTED
            latest_version.approved_by_id = user_id  # Reusing field to track who rejected
            latest_version.approved_at = datetime.now(timezone.utc)
            latest_version.rejection_reason = request.reason

            db.commit()
            db.refresh(rate_card)

            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "message": "Rate card rejected",
                    "rate_card": rate_card.to_dict(include_versions=True)
                })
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
