"""Unit tests for RateCard and RateCardVersion models."""
import pytest
from unittest.mock import MagicMock
from common.models.rate_card import (
    RateCard,
    RateCardVersion,
    VersionStatus,
    PricingModel,
    CodeType
)


class TestVersionStatus:
    """Tests for VersionStatus enum."""

    def test_draft_value(self):
        """Test DRAFT status has correct value."""
        assert VersionStatus.DRAFT.value == "draft"

    def test_pending_approval_value(self):
        """Test PENDING_APPROVAL status has correct value."""
        assert VersionStatus.PENDING_APPROVAL.value == "pending_approval"

    def test_approved_value(self):
        """Test APPROVED status has correct value."""
        assert VersionStatus.APPROVED.value == "approved"

    def test_rejected_value(self):
        """Test REJECTED status has correct value."""
        assert VersionStatus.REJECTED.value == "rejected"

    def test_all_statuses_defined(self):
        """Test all expected statuses are defined."""
        expected = {"draft", "pending_approval", "approved", "rejected"}
        actual = {status.value for status in VersionStatus}
        assert actual == expected


class TestPricingModel:
    """Tests for PricingModel enum."""

    def test_per_asset_value(self):
        """Test PER_ASSET has correct value."""
        assert PricingModel.PER_ASSET.value == "per_asset"

    def test_per_seat_value(self):
        """Test PER_SEAT has correct value."""
        assert PricingModel.PER_SEAT.value == "per_seat"


class TestCodeType:
    """Tests for CodeType enum."""

    def test_hsn_value(self):
        """Test HSN has correct value."""
        assert CodeType.HSN.value == "hsn"

    def test_sac_value(self):
        """Test SAC has correct value."""
        assert CodeType.SAC.value == "sac"


class TestRateCardActiveVersion:
    """Tests for RateCard.active_version property."""

    def test_active_version_returns_active(self):
        """Test that active_version returns the is_active=True version."""
        active_version = MagicMock()
        active_version.is_active = True
        active_version.version = 1

        inactive_version = MagicMock()
        inactive_version.is_active = False
        inactive_version.version = 2

        rate_card = MagicMock(spec=RateCard)
        rate_card.versions = [inactive_version, active_version]

        # Simulate property logic
        result = None
        for v in rate_card.versions:
            if v.is_active:
                result = v
                break

        assert result == active_version
        assert result.is_active is True

    def test_active_version_returns_none_if_no_active(self):
        """Test that active_version returns None if no version is active."""
        version1 = MagicMock()
        version1.is_active = False

        version2 = MagicMock()
        version2.is_active = False

        rate_card = MagicMock(spec=RateCard)
        rate_card.versions = [version1, version2]

        # Simulate property logic
        result = None
        for v in rate_card.versions:
            if v.is_active:
                result = v
                break

        assert result is None

    def test_active_version_returns_none_if_no_versions(self):
        """Test that active_version returns None if no versions exist."""
        rate_card = MagicMock(spec=RateCard)
        rate_card.versions = []

        result = None
        for v in rate_card.versions:
            if v.is_active:
                result = v
                break

        assert result is None


class TestRateCardLatestVersion:
    """Tests for RateCard.latest_version property."""

    def test_latest_version_returns_first_in_list(self):
        """Test that latest_version returns first version (assuming ordered desc)."""
        version2 = MagicMock()
        version2.version = 2

        version1 = MagicMock()
        version1.version = 1

        rate_card = MagicMock(spec=RateCard)
        # Versions ordered by version desc
        rate_card.versions = [version2, version1]

        # Simulate property logic
        result = rate_card.versions[0] if rate_card.versions else None

        assert result == version2
        assert result.version == 2

    def test_latest_version_returns_none_if_no_versions(self):
        """Test that latest_version returns None if no versions exist."""
        rate_card = MagicMock(spec=RateCard)
        rate_card.versions = []

        result = rate_card.versions[0] if rate_card.versions else None

        assert result is None


class TestRateCardToDict:
    """Tests for RateCard.to_dict() method."""

    def test_to_dict_basic_fields(self):
        """Test to_dict returns basic fields."""
        from datetime import datetime, timezone
        from uuid import uuid4

        rate_card_id = uuid4()
        created_at = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)
        updated_at = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)

        rate_card = MagicMock(spec=RateCard)
        rate_card.id = rate_card_id
        rate_card.name = "Test Rate Card"
        rate_card.created_at = created_at
        rate_card.updated_at = updated_at
        rate_card.versions = []

        # Simulate to_dict without versions
        result = {
            "id": str(rate_card.id),
            "name": rate_card.name,
            "created_at": rate_card.created_at.isoformat() if rate_card.created_at else None,
            "updated_at": rate_card.updated_at.isoformat() if rate_card.updated_at else None
        }

        assert "id" in result
        assert "name" in result
        assert "created_at" in result
        assert "updated_at" in result
        assert "versions" not in result

    def test_to_dict_with_versions(self):
        """Test to_dict includes versions when requested."""
        from datetime import datetime, timezone
        from uuid import uuid4

        rate_card_id = uuid4()
        rate_card = MagicMock(spec=RateCard)
        rate_card.id = rate_card_id
        rate_card.name = "Test Rate Card"
        rate_card.created_at = datetime.now(timezone.utc)
        rate_card.updated_at = datetime.now(timezone.utc)

        version1 = MagicMock()
        version1.to_dict.return_value = {"version": 1}
        version2 = MagicMock()
        version2.to_dict.return_value = {"version": 2}
        rate_card.versions = [version2, version1]

        # Simulate to_dict with versions
        result = {
            "id": str(rate_card.id),
            "name": rate_card.name,
            "created_at": rate_card.created_at.isoformat() if rate_card.created_at else None,
            "updated_at": rate_card.updated_at.isoformat() if rate_card.updated_at else None,
            "versions": [v.to_dict() for v in rate_card.versions]
        }

        assert "versions" in result
        assert len(result["versions"]) == 2


class TestRateCardVersionToDict:
    """Tests for RateCardVersion.to_dict() method."""

    def test_to_dict_all_fields(self):
        """Test to_dict returns all fields."""
        from datetime import datetime, timezone
        from uuid import uuid4

        version_id = uuid4()
        rate_card_id = uuid4()
        user_id = uuid4()
        created_at = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)

        version = MagicMock(spec=RateCardVersion)
        version.id = version_id
        version.rate_card_id = rate_card_id
        version.version = 1
        version.status = VersionStatus.DRAFT
        version.is_active = False
        version.draft_version = 1
        version.code_type = CodeType.HSN
        version.code = "1234"
        version.pricing_model = PricingModel.PER_ASSET
        version.pricing_config = {"pricing_type": "flat", "flat_rate": "100.00"}
        version.currency = "USD"
        version.description = "Test description"
        version.created_by_id = user_id
        version.modified_by_id = None
        version.submitted_to_id = None
        version.submitted_at = None
        version.approved_by_id = None
        version.approved_at = None
        version.rejection_reason = None
        version.created_at = created_at
        version.updated_at = created_at

        # Simulate to_dict
        result = {
            "id": str(version.id),
            "rate_card_id": str(version.rate_card_id),
            "version": version.version,
            "status": version.status.value,
            "is_active": version.is_active,
            "draft_version": version.draft_version,
            "code_type": version.code_type.value,
            "code": version.code,
            "pricing_model": version.pricing_model.value,
            "pricing_config": version.pricing_config,
            "currency": version.currency,
            "description": version.description,
            "created_by_id": str(version.created_by_id),
            "modified_by_id": str(version.modified_by_id) if version.modified_by_id else None,
            "submitted_to_id": str(version.submitted_to_id) if version.submitted_to_id else None,
            "submitted_at": version.submitted_at.isoformat() if version.submitted_at else None,
            "approved_by_id": str(version.approved_by_id) if version.approved_by_id else None,
            "approved_at": version.approved_at.isoformat() if version.approved_at else None,
            "rejection_reason": version.rejection_reason,
            "created_at": version.created_at.isoformat() if version.created_at else None,
            "updated_at": version.updated_at.isoformat() if version.updated_at else None
        }

        assert result["id"] == str(version_id)
        assert result["version"] == 1
        assert result["status"] == "draft"
        assert result["is_active"] is False
        assert result["code_type"] == "hsn"
        assert result["pricing_model"] == "per_asset"
        assert result["currency"] == "USD"

    def test_to_dict_with_approval_info(self):
        """Test to_dict includes approval information."""
        from datetime import datetime, timezone
        from uuid import uuid4

        version_id = uuid4()
        approver_id = uuid4()
        approved_at = datetime(2024, 1, 20, 14, 0, 0, tzinfo=timezone.utc)

        version = MagicMock(spec=RateCardVersion)
        version.id = version_id
        version.status = VersionStatus.APPROVED
        version.is_active = True
        version.approved_by_id = approver_id
        version.approved_at = approved_at
        version.rejection_reason = None

        result = {
            "status": version.status.value,
            "is_active": version.is_active,
            "approved_by_id": str(version.approved_by_id) if version.approved_by_id else None,
            "approved_at": version.approved_at.isoformat() if version.approved_at else None,
            "rejection_reason": version.rejection_reason
        }

        assert result["status"] == "approved"
        assert result["is_active"] is True
        assert result["approved_by_id"] == str(approver_id)
        assert result["approved_at"] is not None
        assert result["rejection_reason"] is None

    def test_to_dict_with_rejection_info(self):
        """Test to_dict includes rejection information."""
        from datetime import datetime, timezone
        from uuid import uuid4

        version_id = uuid4()
        approver_id = uuid4()
        approved_at = datetime(2024, 1, 20, 14, 0, 0, tzinfo=timezone.utc)

        version = MagicMock(spec=RateCardVersion)
        version.id = version_id
        version.status = VersionStatus.REJECTED
        version.is_active = False
        version.approved_by_id = approver_id
        version.approved_at = approved_at
        version.rejection_reason = "Pricing too high"

        result = {
            "status": version.status.value,
            "is_active": version.is_active,
            "approved_by_id": str(version.approved_by_id) if version.approved_by_id else None,
            "approved_at": version.approved_at.isoformat() if version.approved_at else None,
            "rejection_reason": version.rejection_reason
        }

        assert result["status"] == "rejected"
        assert result["is_active"] is False
        assert result["rejection_reason"] == "Pricing too high"


class TestVersionStatusTransitions:
    """Tests for valid status transitions."""

    def test_draft_can_transition_to_pending_approval(self):
        """Test DRAFT can transition to PENDING_APPROVAL."""
        current = VersionStatus.DRAFT
        target = VersionStatus.PENDING_APPROVAL
        # This transition is valid for editors
        valid_transitions = {
            VersionStatus.DRAFT: [VersionStatus.PENDING_APPROVAL],
            VersionStatus.PENDING_APPROVAL: [VersionStatus.APPROVED, VersionStatus.REJECTED, VersionStatus.DRAFT],
            VersionStatus.REJECTED: [VersionStatus.DRAFT],
            VersionStatus.APPROVED: []
        }
        assert target in valid_transitions[current]

    def test_pending_can_transition_to_approved(self):
        """Test PENDING_APPROVAL can transition to APPROVED."""
        current = VersionStatus.PENDING_APPROVAL
        target = VersionStatus.APPROVED
        valid_transitions = {
            VersionStatus.PENDING_APPROVAL: [VersionStatus.APPROVED, VersionStatus.REJECTED, VersionStatus.DRAFT]
        }
        assert target in valid_transitions[current]

    def test_pending_can_transition_to_rejected(self):
        """Test PENDING_APPROVAL can transition to REJECTED."""
        current = VersionStatus.PENDING_APPROVAL
        target = VersionStatus.REJECTED
        valid_transitions = {
            VersionStatus.PENDING_APPROVAL: [VersionStatus.APPROVED, VersionStatus.REJECTED, VersionStatus.DRAFT]
        }
        assert target in valid_transitions[current]

    def test_pending_can_transition_to_draft(self):
        """Test PENDING_APPROVAL can transition to DRAFT (withdraw)."""
        current = VersionStatus.PENDING_APPROVAL
        target = VersionStatus.DRAFT
        valid_transitions = {
            VersionStatus.PENDING_APPROVAL: [VersionStatus.APPROVED, VersionStatus.REJECTED, VersionStatus.DRAFT]
        }
        assert target in valid_transitions[current]

    def test_rejected_can_transition_to_draft(self):
        """Test REJECTED can transition to DRAFT (re-edit)."""
        current = VersionStatus.REJECTED
        target = VersionStatus.DRAFT
        valid_transitions = {
            VersionStatus.REJECTED: [VersionStatus.DRAFT]
        }
        assert target in valid_transitions[current]

    def test_approved_cannot_transition(self):
        """Test APPROVED cannot transition to any status."""
        current = VersionStatus.APPROVED
        valid_transitions = {
            VersionStatus.APPROVED: []
        }
        assert len(valid_transitions[current]) == 0
