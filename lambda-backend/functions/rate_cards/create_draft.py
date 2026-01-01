import json
from typing import Literal, Optional, Union
from pydantic import BaseModel, ValidationError, model_validator
from common.database import DatabaseSession
from common.models.rate_card import RateCard, RateCardVersion, VersionStatus, PricingModel, CodeType
from common.models.user import User
from common.schemas.pricing import PerAssetPricing, PerSeatPricing


class CreateDraftRequest(BaseModel):
    """Request to create a new draft version from an approved version.

    All fields are optional - if not provided, values are copied from the approved version.
    """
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
    """Create a new draft version from the latest approved version.

    Use this when v1 is approved and you want to create v2 as a draft.
    Returns 400 if the latest version is not approved (use PUT to edit existing drafts).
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
        rate_card_id = path_params.get("rate_card_id")

        if not rate_card_id:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Missing rate card ID"})
            }

        body = json.loads(event.get("body") or "{}")

        # Validate request
        try:
            request = CreateDraftRequest.model_validate(body)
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
                    "body": json.dumps({"error": "Only CRM role can create drafts"})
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

            # Only allow creating new draft from approved version
            if latest_version.status != VersionStatus.APPROVED:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({
                        "error": f"Cannot create new draft: latest version status is '{latest_version.status.value}'",
                        "hint": "Use PUT /rate-cards/{id}/draft to edit existing drafts"
                    })
                }

            # Create new draft version based on approved version
            new_version = RateCardVersion(
                rate_card_id=rate_card.id,
                version=latest_version.version + 1,
                status=VersionStatus.DRAFT,
                is_active=False,
                draft_version=1,
                code_type=CodeType(request.code_type) if request.code_type else latest_version.code_type,
                code=request.code or latest_version.code,
                pricing_model=PricingModel(request.pricing_model) if request.pricing_model else latest_version.pricing_model,
                pricing_config=request.pricing_config.model_dump(mode="json") if request.pricing_config else latest_version.pricing_config,
                currency=request.currency or latest_version.currency,
                description=request.description if request.description is not None else latest_version.description,
                created_by_id=user_id
            )
            db.add(new_version)
            db.commit()
            db.refresh(rate_card)

            return {
                "statusCode": 201,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "message": f"Created draft version {new_version.version} from approved version {latest_version.version}",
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
