import json
from sqlalchemy.orm import joinedload
from common.database import DatabaseSession
from common.models.rate_card import RateCard, RateCardVersion
from common.models.user import User


def handler(event, context):
    """Get version history and audit trail for a rate card."""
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
            # Verify user exists and can view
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
                    "body": json.dumps({"error": "You do not have permission to view rate card history"})
                }

            # Get rate card with versions and related users
            rate_card = db.query(RateCard).filter(RateCard.id == rate_card_id).first()
            if not rate_card:
                return {
                    "statusCode": 404,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Rate card not found"})
                }

            # Get all versions with user details
            versions = (
                db.query(RateCardVersion)
                .filter(RateCardVersion.rate_card_id == rate_card_id)
                .options(
                    joinedload(RateCardVersion.created_by),
                    joinedload(RateCardVersion.modified_by),
                    joinedload(RateCardVersion.submitted_to),
                    joinedload(RateCardVersion.approved_by)
                )
                .order_by(RateCardVersion.version.desc())
                .all()
            )

            # Build audit trail
            version_history = []
            for v in versions:
                version_data = {
                    "id": str(v.id),
                    "version": v.version,
                    "status": v.status.value,
                    "is_active": v.is_active,
                    "pricing_model": v.pricing_model.value,
                    "pricing_config": v.pricing_config,
                    "currency": v.currency,
                    "description": v.description,
                    "created_at": v.created_at.isoformat() if v.created_at else None,
                    "updated_at": v.updated_at.isoformat() if v.updated_at else None,
                    # Audit trail
                    "created_by": {
                        "id": str(v.created_by.id),
                        "name": v.created_by.name,
                        "email": v.created_by.email
                    } if v.created_by else None,
                    "modified_by": {
                        "id": str(v.modified_by.id),
                        "name": v.modified_by.name,
                        "email": v.modified_by.email
                    } if v.modified_by else None,
                    "submitted_to": {
                        "id": str(v.submitted_to.id),
                        "name": v.submitted_to.name,
                        "email": v.submitted_to.email
                    } if v.submitted_to else None,
                    "submitted_at": v.submitted_at.isoformat() if v.submitted_at else None,
                    "approved_by": {
                        "id": str(v.approved_by.id),
                        "name": v.approved_by.name,
                        "email": v.approved_by.email
                    } if v.approved_by else None,
                    "approved_at": v.approved_at.isoformat() if v.approved_at else None,
                    "rejection_reason": v.rejection_reason
                }
                version_history.append(version_data)

            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "rate_card": {
                        "id": str(rate_card.id),
                        "name": rate_card.name,
                        "code_type": rate_card.code_type.value,
                        "code": rate_card.code
                    },
                    "versions": version_history,
                    "total_versions": len(version_history)
                })
            }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }
