import json
from typing import Literal, Optional, Union
from pydantic import BaseModel, ValidationError, model_validator
from common.database import DatabaseSession
from common.models.rate_card import RateCard, RateCardVersion, VersionStatus, PricingModel, CodeType
from common.models.user import User
from common.schemas.pricing import PerAssetPricing, PerSeatPricing


class UpdateDraftRequest(BaseModel):
    """Request to update a draft version. Only version fields are updatable."""
    draft_version: int  # Required for optimistic concurrency control
    code_type: Optional[Literal["hsn", "sac"]] = None
    code: Optional[str] = None
    pricing_model: Optional[Literal["per_asset", "per_seat"]] = None
    currency: Optional[str] = None
    pricing_config: Optional[Union[PerAssetPricing, PerSeatPricing]] = None
    description: Optional[str] = None

    @model_validator(mode="after")
    def validate_pricing_config(self):
        """Validate pricing_config matches pricing_model if both provided."""
        if self.pricing_model and self.pricing_config:
            if self.pricing_model == "per_asset" and not isinstance(self.pricing_config, PerAssetPricing):
                raise ValueError("pricing_config must be PerAssetPricing for per_asset model")
            if self.pricing_model == "per_seat" and not isinstance(self.pricing_config, PerSeatPricing):
                raise ValueError("pricing_config must be PerSeatPricing for per_seat model")
        return self


def handler(event, context):
    """Update a rate card draft with optimistic concurrency control.

    Only DRAFT or REJECTED versions can be edited. Requires matching draft_version.
    Returns 409 Conflict if:
    - Status changed (e.g., was approved/submitted while user was editing)
    - draft_version doesn't match (another user modified the draft)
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
        rate_card_id = path_params.get("id")

        if not rate_card_id:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Missing rate card ID"})
            }

        body = json.loads(event.get("body") or "{}")

        # Validate request
        try:
            request = UpdateDraftRequest.model_validate(body)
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
                    "body": json.dumps({"error": "Only CRM role can edit rate cards"})
                }

            # Get rate card with versions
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

            # Only DRAFT or REJECTED versions can be edited via this endpoint
            if latest_version.status not in (VersionStatus.DRAFT, VersionStatus.REJECTED):
                return {
                    "statusCode": 409,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({
                        "error": f"Cannot update: version status is '{latest_version.status.value}'",
                        "current_status": latest_version.status.value
                    })
                }

            # Optimistic concurrency check
            if latest_version.draft_version != request.draft_version:
                return {
                    "statusCode": 409,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({
                        "error": "Draft has been modified by another user",
                        "current_draft_version": latest_version.draft_version,
                        "current_status": latest_version.status.value
                    })
                }

            # Edit existing version in place
            if request.code_type:
                latest_version.code_type = CodeType(request.code_type)
            if request.code:
                latest_version.code = request.code
            if request.pricing_model:
                latest_version.pricing_model = PricingModel(request.pricing_model)
            if request.pricing_config:
                # Validate pricing_config matches current or new pricing_model
                current_model = request.pricing_model or latest_version.pricing_model.value
                if current_model == "per_asset" and not isinstance(request.pricing_config, PerAssetPricing):
                    return {
                        "statusCode": 400,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": "pricing_config must match pricing_model"})
                    }
                if current_model == "per_seat" and not isinstance(request.pricing_config, PerSeatPricing):
                    return {
                        "statusCode": 400,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": "pricing_config must match pricing_model"})
                    }
                latest_version.pricing_config = request.pricing_config.model_dump(mode="json")
            if request.currency:
                latest_version.currency = request.currency
            if request.description is not None:
                latest_version.description = request.description

            latest_version.modified_by_id = user_id
            latest_version.draft_version += 1  # Bump draft version

            # Reset rejection status to draft
            if latest_version.status == VersionStatus.REJECTED:
                latest_version.status = VersionStatus.DRAFT
                latest_version.rejection_reason = None

            response_data = {}

            db.commit()
            db.refresh(rate_card)

            response_data["rate_card"] = rate_card.to_dict(include_versions=True)

            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps(response_data)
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
