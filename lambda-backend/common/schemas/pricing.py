from typing import Literal, Optional
from decimal import Decimal
from pydantic import BaseModel, Field, model_validator


# ============== Per Asset Pricing ==============

class PricingTier(BaseModel):
    from_units: int = Field(ge=0)
    to_units: Optional[int] = Field(default=None, ge=0)  # None = unlimited
    rate: Decimal = Field(ge=0, decimal_places=2)


class MinimumGuarantee(BaseModel):
    type: Literal["unit", "invoice_value"]
    value: Decimal = Field(ge=0)
    frequency: Literal["monthly"] = "monthly"


class SurgePricing(BaseModel):
    enabled: bool = False
    threshold_units: Optional[int] = Field(default=None, ge=0)
    frequency: Optional[Literal["daily", "weekly", "monthly"]] = None
    surge_rate: Optional[Decimal] = Field(default=None, ge=0)

    @model_validator(mode="after")
    def validate_surge_fields(self):
        if self.enabled:
            if self.threshold_units is None:
                raise ValueError("threshold_units required when surge is enabled")
            if self.frequency is None:
                raise ValueError("frequency required when surge is enabled")
            if self.surge_rate is None:
                raise ValueError("surge_rate required when surge is enabled")
        return self


class PerAssetPricing(BaseModel):
    pricing_type: Literal["flat", "tiered"]

    # Flat pricing
    flat_rate: Optional[Decimal] = Field(default=None, ge=0)

    # Tiered pricing
    tiers: Optional[list[PricingTier]] = None
    tier_rolling: Optional[Literal["monthly", "last_3_months"]] = None

    # Optional fields
    rework_rate: Optional[Decimal] = Field(default=None, ge=0)
    minimum_guarantee: Optional[MinimumGuarantee] = None
    surge_pricing: Optional[SurgePricing] = None

    @model_validator(mode="after")
    def validate_pricing_type(self):
        if self.pricing_type == "flat":
            if self.flat_rate is None:
                raise ValueError("flat_rate required for flat pricing")
        elif self.pricing_type == "tiered":
            if not self.tiers or len(self.tiers) == 0:
                raise ValueError("tiers required for tiered pricing")
        return self


# ============== Per Seat Pricing ==============

class SeatRole(BaseModel):
    role: Literal["pm", "tl", "qc", "processor", "other"]
    role_other: Optional[str] = None  # If role is "other"
    seats: int = Field(ge=1)
    seat_type: Literal["normal", "surge"]
    rate: Decimal = Field(ge=0)
    rate_period: Literal["per_hour", "per_day", "per_month"]

    @model_validator(mode="after")
    def validate_other_role(self):
        if self.role == "other" and not self.role_other:
            raise ValueError("role_other required when role is 'other'")
        return self


class PerSeatPricing(BaseModel):
    seats: list[SeatRole] = Field(min_length=1)


# ============== Validation Helper ==============

def validate_pricing_config(pricing_model: str, config: dict) -> dict:
    """
    Validate pricing config based on pricing model.
    Returns validated dict or raises ValueError.
    """
    if pricing_model == "per_asset":
        validated = PerAssetPricing.model_validate(config)
    elif pricing_model == "per_seat":
        validated = PerSeatPricing.model_validate(config)
    else:
        raise ValueError(f"Unknown pricing model: {pricing_model}")

    return validated.model_dump(mode="json")
