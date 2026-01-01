import json
from datetime import datetime, timezone
from typing import Literal, Optional
from pydantic import BaseModel, ValidationError
from common.database import DatabaseSession
from common.models.rate_card import RateCardVersion, VersionStatus
from common.models.user import User


class ChangeStatusRequest(BaseModel):
    draft_version: int  # Required for optimistic concurrency
    status: Literal["draft", "pending_approval", "approved", "rejected"]
    submitted_to: Optional[str] = None  # Required when changing to pending_approval
    rejection_reason: Optional[str] = None  # Required when rejecting


def handler(event, context):
    """Change the status of a rate card version.

    Transitions:
    - DRAFT → PENDING_APPROVAL (editor submits for approval)
    - PENDING_APPROVAL → APPROVED (approver approves)
    - PENDING_APPROVAL → REJECTED (approver rejects)
    - PENDING_APPROVAL → DRAFT (editor withdraws)
    - REJECTED → DRAFT (editor re-edits)
    - APPROVED → (locked, cannot change)

    Permissions:
    - Editors (CRM) can: submit for approval, withdraw, re-edit rejected
    - Approvers (CCO/Sales Lead) can: approve, reject
    """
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
        version_id = path_params.get("version_id")

        if not version_id:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Missing version ID"})
            }

        body = json.loads(event.get("body") or "{}")

        try:
            request = ChangeStatusRequest.model_validate(body)
        except ValidationError as e:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": e.errors()})
            }

        with DatabaseSession() as db:
            # Get user
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return {
                    "statusCode": 401,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "User not found"})
                }

            # Get version
            version = db.query(RateCardVersion).filter(RateCardVersion.id == version_id).first()
            if not version:
                return {
                    "statusCode": 404,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Version not found"})
                }

            # Check optimistic concurrency
            if version.draft_version != request.draft_version:
                return {
                    "statusCode": 409,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({
                        "error": "Version has been modified by another user",
                        "current_draft_version": version.draft_version
                    })
                }

            # Cannot change approved status
            if version.status == VersionStatus.APPROVED:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Cannot change status of approved version"})
                }

            current_status = version.status
            new_status = VersionStatus(request.status)

            # No change needed
            if current_status == new_status:
                return {
                    "statusCode": 200,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({
                        "message": "Status unchanged",
                        "version": version.to_dict()
                    })
                }

            # === Validate transitions and permissions ===

            # DRAFT → PENDING_APPROVAL (editor submits)
            if current_status == VersionStatus.DRAFT and new_status == VersionStatus.PENDING_APPROVAL:
                if not user.can_edit():
                    return {
                        "statusCode": 403,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": "Only editors can submit for approval"})
                    }
                if not request.submitted_to:
                    return {
                        "statusCode": 400,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": "submitted_to is required when submitting for approval"})
                    }
                approver = db.query(User).filter(User.id == request.submitted_to).first()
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
                        "body": json.dumps({"error": "Selected user cannot approve"})
                    }
                version.status = new_status
                version.submitted_to_id = approver.id
                version.submitted_at = datetime.now(timezone.utc)
                version.draft_version += 1

            # PENDING_APPROVAL → APPROVED (approver approves)
            elif current_status == VersionStatus.PENDING_APPROVAL and new_status == VersionStatus.APPROVED:
                if not user.can_approve():
                    return {
                        "statusCode": 403,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": "Only approvers can approve"})
                    }
                # Deactivate any currently active version
                db.query(RateCardVersion).filter(
                    RateCardVersion.rate_card_id == version.rate_card_id,
                    RateCardVersion.is_active == True
                ).update({"is_active": False})

                version.status = new_status
                version.is_active = True
                version.approved_by_id = user.id
                version.approved_at = datetime.now(timezone.utc)
                version.draft_version += 1

            # PENDING_APPROVAL → REJECTED (approver rejects)
            elif current_status == VersionStatus.PENDING_APPROVAL and new_status == VersionStatus.REJECTED:
                if not user.can_approve():
                    return {
                        "statusCode": 403,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": "Only approvers can reject"})
                    }
                if not request.rejection_reason:
                    return {
                        "statusCode": 400,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": "rejection_reason is required when rejecting"})
                    }
                version.status = new_status
                version.approved_by_id = user.id  # Track who rejected
                version.approved_at = datetime.now(timezone.utc)
                version.rejection_reason = request.rejection_reason
                version.draft_version += 1

            # PENDING_APPROVAL → DRAFT (editor withdraws)
            elif current_status == VersionStatus.PENDING_APPROVAL and new_status == VersionStatus.DRAFT:
                if not user.can_edit():
                    return {
                        "statusCode": 403,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": "Only editors can withdraw submission"})
                    }
                version.status = new_status
                version.submitted_to_id = None
                version.submitted_at = None
                version.draft_version += 1

            # REJECTED → DRAFT (editor re-edits)
            elif current_status == VersionStatus.REJECTED and new_status == VersionStatus.DRAFT:
                if not user.can_edit():
                    return {
                        "statusCode": 403,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": "Only editors can re-edit rejected version"})
                    }
                version.status = new_status
                version.rejection_reason = None
                version.draft_version += 1

            else:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({
                        "error": f"Invalid transition from {current_status.value} to {new_status.value}"
                    })
                }

            version.modified_by_id = user.id
            db.commit()
            db.refresh(version)

            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "message": f"Status changed from {current_status.value} to {new_status.value}",
                    "version": version.to_dict()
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
