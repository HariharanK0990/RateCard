"""Unit tests for pricing schemas validation."""
import pytest
from decimal import Decimal
from pydantic import ValidationError
from common.schemas.pricing import (
    PricingTier,
    MinimumGuarantee,
    SurgePricing,
    PerAssetPricing,
    SeatRole,
    PerSeatPricing,
    validate_pricing_config
)


class TestPricingTier:
    """Tests for PricingTier schema."""

    def test_valid_tier(self):
        """Test valid pricing tier."""
        tier = PricingTier(from_units=0, to_units=100, rate=Decimal("10.00"))
        assert tier.from_units == 0
        assert tier.to_units == 100
        assert tier.rate == Decimal("10.00")

    def test_tier_with_none_to_units(self):
        """Test tier with unlimited upper bound."""
        tier = PricingTier(from_units=100, to_units=None, rate=Decimal("8.00"))
        assert tier.to_units is None

    def test_negative_from_units_invalid(self):
        """Test that negative from_units is invalid."""
        with pytest.raises(ValidationError):
            PricingTier(from_units=-1, to_units=100, rate=Decimal("10.00"))

    def test_negative_rate_invalid(self):
        """Test that negative rate is invalid."""
        with pytest.raises(ValidationError):
            PricingTier(from_units=0, to_units=100, rate=Decimal("-10.00"))


class TestMinimumGuarantee:
    """Tests for MinimumGuarantee schema."""

    def test_valid_unit_minimum(self):
        """Test valid unit-based minimum guarantee."""
        mg = MinimumGuarantee(type="unit", value=Decimal("100"))
        assert mg.type == "unit"
        assert mg.value == Decimal("100")
        assert mg.frequency == "monthly"

    def test_valid_invoice_value_minimum(self):
        """Test valid invoice_value-based minimum guarantee."""
        mg = MinimumGuarantee(type="invoice_value", value=Decimal("5000"))
        assert mg.type == "invoice_value"

    def test_invalid_type(self):
        """Test that invalid type raises error."""
        with pytest.raises(ValidationError):
            MinimumGuarantee(type="invalid", value=Decimal("100"))

    def test_negative_value_invalid(self):
        """Test that negative value is invalid."""
        with pytest.raises(ValidationError):
            MinimumGuarantee(type="unit", value=Decimal("-100"))


class TestSurgePricing:
    """Tests for SurgePricing schema."""

    def test_disabled_surge_no_fields_required(self):
        """Test that disabled surge doesn't require other fields."""
        surge = SurgePricing(enabled=False)
        assert surge.enabled is False
        assert surge.threshold_units is None
        assert surge.frequency is None
        assert surge.surge_rate is None

    def test_enabled_surge_requires_all_fields(self):
        """Test that enabled surge requires all fields."""
        surge = SurgePricing(
            enabled=True,
            threshold_units=1000,
            frequency="monthly",
            surge_rate=Decimal("150.00")
        )
        assert surge.enabled is True
        assert surge.threshold_units == 1000
        assert surge.frequency == "monthly"
        assert surge.surge_rate == Decimal("150.00")

    def test_enabled_surge_missing_threshold_invalid(self):
        """Test that enabled surge without threshold_units is invalid."""
        with pytest.raises(ValidationError) as exc_info:
            SurgePricing(
                enabled=True,
                frequency="monthly",
                surge_rate=Decimal("150.00")
            )
        assert "threshold_units required when surge is enabled" in str(exc_info.value)

    def test_enabled_surge_missing_frequency_invalid(self):
        """Test that enabled surge without frequency is invalid."""
        with pytest.raises(ValidationError) as exc_info:
            SurgePricing(
                enabled=True,
                threshold_units=1000,
                surge_rate=Decimal("150.00")
            )
        assert "frequency required when surge is enabled" in str(exc_info.value)

    def test_enabled_surge_missing_surge_rate_invalid(self):
        """Test that enabled surge without surge_rate is invalid."""
        with pytest.raises(ValidationError) as exc_info:
            SurgePricing(
                enabled=True,
                threshold_units=1000,
                frequency="monthly"
            )
        assert "surge_rate required when surge is enabled" in str(exc_info.value)

    def test_valid_frequencies(self):
        """Test all valid frequency values."""
        for freq in ["daily", "weekly", "monthly"]:
            surge = SurgePricing(
                enabled=True,
                threshold_units=1000,
                frequency=freq,
                surge_rate=Decimal("150.00")
            )
            assert surge.frequency == freq

    def test_invalid_frequency(self):
        """Test that invalid frequency raises error."""
        with pytest.raises(ValidationError):
            SurgePricing(
                enabled=True,
                threshold_units=1000,
                frequency="yearly",
                surge_rate=Decimal("150.00")
            )


class TestPerAssetPricing:
    """Tests for PerAssetPricing schema."""

    def test_valid_flat_pricing(self):
        """Test valid flat pricing configuration."""
        pricing = PerAssetPricing(
            pricing_type="flat",
            flat_rate=Decimal("100.00")
        )
        assert pricing.pricing_type == "flat"
        assert pricing.flat_rate == Decimal("100.00")

    def test_flat_pricing_requires_flat_rate(self):
        """Test that flat pricing requires flat_rate."""
        with pytest.raises(ValidationError) as exc_info:
            PerAssetPricing(pricing_type="flat")
        assert "flat_rate required for flat pricing" in str(exc_info.value)

    def test_valid_tiered_pricing(self):
        """Test valid tiered pricing configuration."""
        pricing = PerAssetPricing(
            pricing_type="tiered",
            tiers=[
                PricingTier(from_units=0, to_units=100, rate=Decimal("10.00")),
                PricingTier(from_units=101, to_units=None, rate=Decimal("8.00"))
            ],
            tier_rolling="monthly"
        )
        assert pricing.pricing_type == "tiered"
        assert len(pricing.tiers) == 2

    def test_tiered_pricing_requires_tiers(self):
        """Test that tiered pricing requires tiers."""
        with pytest.raises(ValidationError) as exc_info:
            PerAssetPricing(pricing_type="tiered")
        assert "tiers required for tiered pricing" in str(exc_info.value)

    def test_tiered_pricing_empty_tiers_invalid(self):
        """Test that tiered pricing with empty tiers is invalid."""
        with pytest.raises(ValidationError) as exc_info:
            PerAssetPricing(pricing_type="tiered", tiers=[])
        assert "tiers required for tiered pricing" in str(exc_info.value)

    def test_valid_tier_rolling_values(self):
        """Test valid tier_rolling values."""
        for rolling in ["monthly", "last_3_months"]:
            pricing = PerAssetPricing(
                pricing_type="tiered",
                tiers=[PricingTier(from_units=0, to_units=100, rate=Decimal("10.00"))],
                tier_rolling=rolling
            )
            assert pricing.tier_rolling == rolling

    def test_optional_rework_rate(self):
        """Test optional rework_rate field."""
        pricing = PerAssetPricing(
            pricing_type="flat",
            flat_rate=Decimal("100.00"),
            rework_rate=Decimal("50.00")
        )
        assert pricing.rework_rate == Decimal("50.00")

    def test_optional_minimum_guarantee(self):
        """Test optional minimum_guarantee field."""
        pricing = PerAssetPricing(
            pricing_type="flat",
            flat_rate=Decimal("100.00"),
            minimum_guarantee=MinimumGuarantee(type="unit", value=Decimal("100"))
        )
        assert pricing.minimum_guarantee is not None
        assert pricing.minimum_guarantee.type == "unit"

    def test_optional_surge_pricing(self):
        """Test optional surge_pricing field."""
        pricing = PerAssetPricing(
            pricing_type="flat",
            flat_rate=Decimal("100.00"),
            surge_pricing=SurgePricing(
                enabled=True,
                threshold_units=1000,
                frequency="monthly",
                surge_rate=Decimal("150.00")
            )
        )
        assert pricing.surge_pricing is not None
        assert pricing.surge_pricing.enabled is True


class TestSeatRole:
    """Tests for SeatRole schema."""

    def test_valid_processor_role(self):
        """Test valid processor role configuration."""
        seat = SeatRole(
            role="processor",
            seats=5,
            seat_type="normal",
            rate=Decimal("25.00"),
            rate_period="per_hour"
        )
        assert seat.role == "processor"
        assert seat.seats == 5
        assert seat.seat_type == "normal"
        assert seat.rate == Decimal("25.00")
        assert seat.rate_period == "per_hour"

    def test_valid_roles(self):
        """Test all valid role values."""
        for role in ["pm", "tl", "qc", "processor"]:
            seat = SeatRole(
                role=role,
                seats=1,
                seat_type="normal",
                rate=Decimal("10.00"),
                rate_period="per_hour"
            )
            assert seat.role == role

    def test_other_role_requires_role_other(self):
        """Test that 'other' role requires role_other field."""
        with pytest.raises(ValidationError) as exc_info:
            SeatRole(
                role="other",
                seats=1,
                seat_type="normal",
                rate=Decimal("10.00"),
                rate_period="per_hour"
            )
        assert "role_other required when role is 'other'" in str(exc_info.value)

    def test_other_role_with_role_other(self):
        """Test 'other' role with role_other specified."""
        seat = SeatRole(
            role="other",
            role_other="Custom Role",
            seats=1,
            seat_type="normal",
            rate=Decimal("10.00"),
            rate_period="per_hour"
        )
        assert seat.role == "other"
        assert seat.role_other == "Custom Role"

    def test_valid_seat_types(self):
        """Test valid seat_type values."""
        for seat_type in ["normal", "surge"]:
            seat = SeatRole(
                role="processor",
                seats=1,
                seat_type=seat_type,
                rate=Decimal("10.00"),
                rate_period="per_hour"
            )
            assert seat.seat_type == seat_type

    def test_valid_rate_periods(self):
        """Test valid rate_period values."""
        for period in ["per_hour", "per_day", "per_month"]:
            seat = SeatRole(
                role="processor",
                seats=1,
                seat_type="normal",
                rate=Decimal("10.00"),
                rate_period=period
            )
            assert seat.rate_period == period

    def test_seats_minimum_one(self):
        """Test that seats must be at least 1."""
        with pytest.raises(ValidationError):
            SeatRole(
                role="processor",
                seats=0,
                seat_type="normal",
                rate=Decimal("10.00"),
                rate_period="per_hour"
            )

    def test_negative_rate_invalid(self):
        """Test that negative rate is invalid."""
        with pytest.raises(ValidationError):
            SeatRole(
                role="processor",
                seats=1,
                seat_type="normal",
                rate=Decimal("-10.00"),
                rate_period="per_hour"
            )


class TestPerSeatPricing:
    """Tests for PerSeatPricing schema."""

    def test_valid_per_seat_pricing(self):
        """Test valid per-seat pricing configuration."""
        pricing = PerSeatPricing(
            seats=[
                SeatRole(
                    role="processor",
                    seats=5,
                    seat_type="normal",
                    rate=Decimal("25.00"),
                    rate_period="per_hour"
                ),
                SeatRole(
                    role="qc",
                    seats=2,
                    seat_type="normal",
                    rate=Decimal("30.00"),
                    rate_period="per_hour"
                )
            ]
        )
        assert len(pricing.seats) == 2

    def test_seats_required_minimum_one(self):
        """Test that seats must have at least one item."""
        with pytest.raises(ValidationError):
            PerSeatPricing(seats=[])

    def test_multiple_seat_roles(self):
        """Test multiple seat roles configuration."""
        pricing = PerSeatPricing(
            seats=[
                SeatRole(role="pm", seats=1, seat_type="normal", rate=Decimal("50.00"), rate_period="per_hour"),
                SeatRole(role="tl", seats=2, seat_type="normal", rate=Decimal("40.00"), rate_period="per_hour"),
                SeatRole(role="processor", seats=10, seat_type="normal", rate=Decimal("25.00"), rate_period="per_hour"),
                SeatRole(role="qc", seats=3, seat_type="normal", rate=Decimal("30.00"), rate_period="per_hour"),
            ]
        )
        assert len(pricing.seats) == 4


class TestValidatePricingConfig:
    """Tests for validate_pricing_config helper function."""

    def test_validate_per_asset_flat(self):
        """Test validating per_asset flat pricing config."""
        config = {
            "pricing_type": "flat",
            "flat_rate": "100.00"
        }
        result = validate_pricing_config("per_asset", config)
        assert result["pricing_type"] == "flat"
        assert "flat_rate" in result

    def test_validate_per_asset_tiered(self):
        """Test validating per_asset tiered pricing config."""
        config = {
            "pricing_type": "tiered",
            "tiers": [
                {"from_units": 0, "to_units": 100, "rate": "10.00"},
                {"from_units": 101, "to_units": None, "rate": "8.00"}
            ],
            "tier_rolling": "monthly"
        }
        result = validate_pricing_config("per_asset", config)
        assert result["pricing_type"] == "tiered"
        assert len(result["tiers"]) == 2

    def test_validate_per_seat(self):
        """Test validating per_seat pricing config."""
        config = {
            "seats": [
                {
                    "role": "processor",
                    "seats": 5,
                    "seat_type": "normal",
                    "rate": "25.00",
                    "rate_period": "per_hour"
                }
            ]
        }
        result = validate_pricing_config("per_seat", config)
        assert len(result["seats"]) == 1

    def test_validate_unknown_pricing_model(self):
        """Test that unknown pricing model raises ValueError."""
        with pytest.raises(ValueError) as exc_info:
            validate_pricing_config("unknown", {})
        assert "Unknown pricing model" in str(exc_info.value)

    def test_validate_invalid_per_asset_config(self):
        """Test that invalid per_asset config raises error."""
        with pytest.raises(ValidationError):
            validate_pricing_config("per_asset", {"pricing_type": "flat"})  # Missing flat_rate

    def test_validate_invalid_per_seat_config(self):
        """Test that invalid per_seat config raises error."""
        with pytest.raises(ValidationError):
            validate_pricing_config("per_seat", {"seats": []})  # Empty seats
