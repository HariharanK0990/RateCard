import json
from datetime import datetime, timezone
from typing import Literal, Optional, Union
from pydantic import BaseModel, ValidationError, model_validator
from common.database import DatabaseSession
from common.models.rate_card import RateCard, RateCardVersion, CodeType, PricingModel, VersionStatus
from common.models.user import User
from common.schemas.pricing import PerAssetPricing, PerSeatPricing


class CreateRateCardRequest(BaseModel):
    
    name: str
    code_type: Literal["hsn", "sac"]
    code: str
    currency: str
    pricing_model: Literal["per_asset", "per_seat"]
    pricing_config: Union[PerAssetPricing, PerSeatPricing]
    description: Optional[str] = None

    submitted_to: Optional[str] = None
    
    @model_validator(mode="after")
    def validate_pricing_config(self):
        """Validate pricing_config matches the pricing_model."""
        if self.pricing_model == "per_asset" and not isinstance(self.pricing_config, PerAssetPricing):
            raise ValueError("pricing_config must be PerAssetPricing for per_asset model")
        if self.pricing_model == "per_seat" and not isinstance(self.pricing_config, PerSeatPricing):
            raise ValueError("pricing_config must be PerSeatPricing for per_seat model")
        return self

def handler(event, context):
    """Create a new rate card with initial draft version."""
    try:
        headers = event.get("headers") or {}
        user_id = headers.get("X-User-Id") or headers.get("x-user-id")

        if not user_id:
            return {
                "statusCode": 401,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Missing X-User-Id header"})
            }

        body = json.loads(event.get("body") or "{}")

        # Validate request using Pydantic schema
        try:
            request = CreateRateCardRequest.model_validate(body)
        except ValidationError as e:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": e.errors(include_url=False, include_context=False)})
            }

        with DatabaseSession() as db:
            # === All validation first ===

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
                    "body": json.dumps({"error": "Only CRM role can create rate cards"})
                }

            # Check for unique name
            existing = db.query(RateCard).filter(RateCard.name == request.name).first()
            if existing:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "A rate card with this name already exists"})
                }

            # Validate approver if submitting for approval
            status = VersionStatus.DRAFT
            submitted_to_id = None
            submitted_at = None

            if request.submitted_to is not None:
                approver = db.query(User).filter(User.id == request.submitted_to).first()
                if not approver:
                    return {
                        "statusCode": 400,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": "Submitted to user not found"})
                    }
                if not approver.can_approve():
                    return {
                        "statusCode": 400,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": "Submitted to user cannot approve"})
                    }
                status = VersionStatus.PENDING_APPROVAL
                submitted_to_id = approver.id
                submitted_at = datetime.now(timezone.utc)

            # === All validation passed, create objects ===

            rate_card = RateCard(name=request.name)
            version = RateCardVersion(
                rate_card=rate_card,  # Use relationship instead of rate_card_id
                status=status,
                version=1,
                code_type=CodeType(request.code_type),
                code=request.code,
                pricing_model=PricingModel(request.pricing_model),
                pricing_config=request.pricing_config.model_dump(mode="json"),
                currency=request.currency,
                description=request.description,
                created_by_id=user_id,
                submitted_to_id=submitted_to_id,
                submitted_at=submitted_at
            )

            db.add_all([rate_card, version])
            db.commit()
            db.refresh(rate_card)

            return {
                "statusCode": 201,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps(rate_card.to_dict(include_versions=True))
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
