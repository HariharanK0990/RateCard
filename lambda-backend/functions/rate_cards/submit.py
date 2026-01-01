import json
from datetime import datetime, timezone
from pydantic import BaseModel, ValidationError
from common.database import DatabaseSession
from common.models.rate_card import RateCard, RateCardVersion, VersionStatus
from common.models.user import User


class SubmitForApprovalRequest(BaseModel):
    approver_id: str  # UUID of CCO or Sales Lead to submit to


def handler(event, context):
    """Submit a draft rate card version for approval."""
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
            request = SubmitForApprovalRequest.model_validate(body)
        except ValidationError as e:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": e.errors()})
            }

        with DatabaseSession() as db:
            # Verify submitter exists and can edit
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return {
                    "statusCode": 401,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "User not found"})
                }

            if not user.can_edit():
                return {
                    "statusCode": 403,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Only CRM role can submit rate cards for approval"})
                }

            # Verify approver exists and can approve
            approver = db.query(User).filter(User.id == request.approver_id).first()
            if not approver:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Approver not found"})
                }

            if not approver.can_approve():
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Selected user cannot approve rate cards. Must be CCO or Sales Lead"})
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

            # Can only submit drafts
            if latest_version.status != VersionStatus.DRAFT:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({
                        "error": f"Cannot submit rate card with status '{latest_version.status.value}'. Must be 'draft'"
                    })
                }

            # Update version status
            latest_version.status = VersionStatus.PENDING_APPROVAL
            latest_version.submitted_to_id = request.approver_id
            latest_version.submitted_at = datetime.now(timezone.utc)

            db.commit()
            db.refresh(rate_card)

            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "message": f"Rate card submitted for approval to {approver.name}",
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
