"""Shared test fixtures and configuration for all tests."""
import sys
from pathlib import Path

# Add the common layer to Python path so tests can import from it
common_layer_path = Path(__file__).parent.parent / "layers" / "common" / "python"
sys.path.insert(0, str(common_layer_path))

import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime, timezone
# uuid4 available if needed for test IDs

# Mock UUID values for predictable testing
TEST_USER_ID = "11111111-1111-1111-1111-111111111111"
TEST_APPROVER_ID = "22222222-2222-2222-2222-222222222222"
TEST_RATE_CARD_ID = "33333333-3333-3333-3333-333333333333"
TEST_VERSION_ID = "44444444-4444-4444-4444-444444444444"
TEST_TIMESTAMP = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def mock_db_session():
    """Create a mock database session."""
    session = MagicMock()
    session.query = MagicMock(return_value=session)
    session.filter = MagicMock(return_value=session)
    session.first = MagicMock(return_value=None)
    session.all = MagicMock(return_value=[])
    session.add = MagicMock()
    session.add_all = MagicMock()
    session.commit = MagicMock()
    session.refresh = MagicMock()
    session.rollback = MagicMock()
    session.close = MagicMock()
    return session


@pytest.fixture
def mock_database_session(mock_db_session):
    """Patch the DatabaseSession context manager."""
    with patch("common.database.DatabaseSession") as mock_class:
        mock_instance = MagicMock()
        mock_instance.__enter__ = MagicMock(return_value=mock_db_session)
        mock_instance.__exit__ = MagicMock(return_value=False)
        mock_class.return_value = mock_instance
        yield mock_db_session


def create_mock_user(
    user_id=TEST_USER_ID,
    email="test@example.com",
    name="Test User",
    role_value="crm",
    created_at=TEST_TIMESTAMP,
    updated_at=TEST_TIMESTAMP
):
    """Factory function to create mock User objects."""
    from common.models.user import UserRole

    user = MagicMock()
    user.id = user_id
    user.email = email
    user.name = name
    user.role = UserRole(role_value)
    user.created_at = created_at
    user.updated_at = updated_at

    # Implement permission methods based on role
    user.can_edit = MagicMock(return_value=(user.role == UserRole.CRM))
    user.can_approve = MagicMock(return_value=(user.role in (UserRole.CCO, UserRole.SALES_LEAD)))
    user.can_view = MagicMock(return_value=(user.role in (
        UserRole.CRM, UserRole.CCO, UserRole.SALES_LEAD, UserRole.BU_HEAD, UserRole.FINANCE
    )))

    user.to_dict = MagicMock(return_value={
        "id": str(user_id),
        "email": email,
        "name": name,
        "role": role_value,
        "created_at": created_at.isoformat() if created_at else None,
        "updated_at": updated_at.isoformat() if updated_at else None
    })

    return user


def create_mock_rate_card(
    rate_card_id=TEST_RATE_CARD_ID,
    name="Test Rate Card",
    created_at=TEST_TIMESTAMP,
    updated_at=TEST_TIMESTAMP,
    versions=None
):
    """Factory function to create mock RateCard objects."""
    rate_card = MagicMock()
    rate_card.id = rate_card_id
    rate_card.name = name
    rate_card.created_at = created_at
    rate_card.updated_at = updated_at
    rate_card.versions = versions or []

    # Properties
    rate_card.active_version = None
    rate_card.latest_version = versions[0] if versions else None

    for v in rate_card.versions:
        if hasattr(v, 'is_active') and v.is_active:
            rate_card.active_version = v
            break

    def to_dict_impl(include_versions=False):
        data = {
            "id": str(rate_card_id),
            "name": name,
            "created_at": created_at.isoformat() if created_at else None,
            "updated_at": updated_at.isoformat() if updated_at else None
        }
        if include_versions:
            data["versions"] = [v.to_dict() for v in rate_card.versions]
        return data

    rate_card.to_dict = MagicMock(side_effect=to_dict_impl)

    return rate_card


def create_mock_rate_card_version(
    version_id=TEST_VERSION_ID,
    rate_card_id=TEST_RATE_CARD_ID,
    version=1,
    status_value="draft",
    is_active=False,
    draft_version=1,
    code_type_value="hsn",
    code="1234",
    pricing_model_value="per_asset",
    pricing_config=None,
    currency="USD",
    description="Test description",
    created_by_id=TEST_USER_ID,
    modified_by_id=None,
    submitted_to_id=None,
    submitted_at=None,
    approved_by_id=None,
    approved_at=None,
    rejection_reason=None,
    created_at=TEST_TIMESTAMP,
    updated_at=TEST_TIMESTAMP
):
    """Factory function to create mock RateCardVersion objects."""
    from common.models.rate_card import VersionStatus, PricingModel, CodeType

    ver = MagicMock()
    ver.id = version_id
    ver.rate_card_id = rate_card_id
    ver.version = version
    ver.status = VersionStatus(status_value)
    ver.is_active = is_active
    ver.draft_version = draft_version
    ver.code_type = CodeType(code_type_value)
    ver.code = code
    ver.pricing_model = PricingModel(pricing_model_value)
    ver.pricing_config = pricing_config or {"pricing_type": "flat", "flat_rate": "100.00"}
    ver.currency = currency
    ver.description = description
    ver.created_by_id = created_by_id
    ver.modified_by_id = modified_by_id
    ver.submitted_to_id = submitted_to_id
    ver.submitted_at = submitted_at
    ver.approved_by_id = approved_by_id
    ver.approved_at = approved_at
    ver.rejection_reason = rejection_reason
    ver.created_at = created_at
    ver.updated_at = updated_at

    # Mock related objects (None by default)
    ver.created_by = None
    ver.modified_by = None
    ver.submitted_to = None
    ver.approved_by = None
    ver.rate_card = None

    ver.to_dict = MagicMock(return_value={
        "id": str(version_id),
        "rate_card_id": str(rate_card_id),
        "version": version,
        "status": status_value,
        "is_active": is_active,
        "draft_version": draft_version,
        "code_type": code_type_value,
        "code": code,
        "pricing_model": pricing_model_value,
        "pricing_config": ver.pricing_config,
        "currency": currency,
        "description": description,
        "created_by_id": str(created_by_id),
        "modified_by_id": str(modified_by_id) if modified_by_id else None,
        "submitted_to_id": str(submitted_to_id) if submitted_to_id else None,
        "submitted_at": submitted_at.isoformat() if submitted_at else None,
        "approved_by_id": str(approved_by_id) if approved_by_id else None,
        "approved_at": approved_at.isoformat() if approved_at else None,
        "rejection_reason": rejection_reason,
        "created_at": created_at.isoformat() if created_at else None,
        "updated_at": updated_at.isoformat() if updated_at else None
    })

    return ver


@pytest.fixture
def crm_user():
    """CRM user who can edit rate cards."""
    return create_mock_user(role_value="crm")


@pytest.fixture
def cco_user():
    """CCO user who can approve rate cards."""
    return create_mock_user(
        user_id=TEST_APPROVER_ID,
        email="cco@example.com",
        name="CCO User",
        role_value="cco"
    )


@pytest.fixture
def sales_lead_user():
    """Sales Lead user who can approve rate cards."""
    return create_mock_user(
        user_id=TEST_APPROVER_ID,
        email="sales_lead@example.com",
        name="Sales Lead User",
        role_value="sales_lead"
    )


@pytest.fixture
def bu_head_user():
    """BU Head user who can only view rate cards."""
    return create_mock_user(
        user_id="55555555-5555-5555-5555-555555555555",
        email="bu_head@example.com",
        name="BU Head User",
        role_value="bu_head"
    )


@pytest.fixture
def finance_user():
    """Finance user who can only view rate cards."""
    return create_mock_user(
        user_id="66666666-6666-6666-6666-666666666666",
        email="finance@example.com",
        name="Finance User",
        role_value="finance"
    )


@pytest.fixture
def pm_user():
    """PM user who has no access."""
    return create_mock_user(
        user_id="77777777-7777-7777-7777-777777777777",
        email="pm@example.com",
        name="PM User",
        role_value="pm"
    )


@pytest.fixture
def tl_user():
    """TL user who has no access."""
    return create_mock_user(
        user_id="88888888-8888-8888-8888-888888888888",
        email="tl@example.com",
        name="TL User",
        role_value="tl"
    )


@pytest.fixture
def sample_per_asset_pricing():
    """Sample per-asset flat pricing configuration."""
    return {
        "pricing_type": "flat",
        "flat_rate": "100.00"
    }


@pytest.fixture
def sample_per_asset_tiered_pricing():
    """Sample per-asset tiered pricing configuration."""
    return {
        "pricing_type": "tiered",
        "tiers": [
            {"from_units": 0, "to_units": 100, "rate": "10.00"},
            {"from_units": 101, "to_units": None, "rate": "8.00"}
        ],
        "tier_rolling": "monthly"
    }


@pytest.fixture
def sample_per_seat_pricing():
    """Sample per-seat pricing configuration."""
    return {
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


@pytest.fixture
def sample_create_rate_card_body(sample_per_asset_pricing):
    """Sample request body for creating a rate card."""
    return {
        "name": "Test Rate Card",
        "code_type": "hsn",
        "code": "1234",
        "currency": "USD",
        "pricing_model": "per_asset",
        "pricing_config": sample_per_asset_pricing,
        "description": "Test description"
    }
