import json
from typing import Optional
from pydantic import BaseModel, ValidationError
from common.database import DatabaseSession
from common.models.rate_card import RateCard, RateCardVersion
from common.models.user import User


class CloneRateCardRequest(BaseModel):
    name: str  # New name for the cloned rate card (must be unique)
    description: Optional[str] = None  # Optional new description


def handler(event, context):
    """Clone an existing rate card (active or draft) with a new name."""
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
            request = CloneRateCardRequest.model_validate(body)
        except ValidationError as e:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": e.errors()})
            }

        with DatabaseSession() as db:
            # Verify user exists and can edit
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
                    "body": json.dumps({"error": "Only CRM role can clone rate cards"})
                }

            # Check for unique name
            existing = db.query(RateCard).filter(RateCard.name == request.name).first()
            if existing:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "A rate card with this name already exists"})
                }

            # Get source rate card
            source_rate_card = db.query(RateCard).filter(RateCard.id == rate_card_id).first()
            if not source_rate_card:
                return {
                    "statusCode": 404,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Rate card not found"})
                }

            # Get version to clone from (prefer active, fallback to latest)
            source_version = source_rate_card.active_version or source_rate_card.latest_version
            if not source_version:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Source rate card has no versions"})
                }

            # Create new rate card (identity only)
            new_rate_card = RateCard(name=request.name)
            db.add(new_rate_card)
            db.flush()

            # Create initial draft version with cloned config
            new_version = RateCardVersion(
                rate_card_id=new_rate_card.id,
                version=1,
                code_type=source_version.code_type,
                code=source_version.code,
                pricing_model=source_version.pricing_model,
                pricing_config=source_version.pricing_config,
                currency=source_version.currency,
                description=request.description if request.description is not None else source_version.description,
                created_by_id=user_id
            )
            db.add(new_version)
            db.commit()
            db.refresh(new_rate_card)

            return {
                "statusCode": 201,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "message": f"Rate card cloned from '{source_rate_card.name}'",
                    "rate_card": new_rate_card.to_dict(include_versions=True)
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
