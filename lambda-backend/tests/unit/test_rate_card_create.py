"""Unit tests for rate card create handler."""
import json
import pytest
from unittest.mock import patch, MagicMock
from tests.conftest import (
    create_mock_user,
    create_mock_rate_card,
    TEST_USER_ID,
    TEST_APPROVER_ID,
    TEST_RATE_CARD_ID
)


class TestCreateRateCardHandler:
    """Tests for the create rate card handler."""

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_success(self, mock_db_class):
        """Test successful rate card creation."""
        from functions.rate_cards.create import handler

        mock_user = create_mock_user(role_value="crm")
        mock_session = MagicMock()
        # User query
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,  # First call - get user
            None,       # Second call - check existing rate card (none exists)
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        # Mock the rate card after creation
        mock_rate_card = create_mock_rate_card()
        mock_session.refresh = MagicMock(side_effect=lambda rc: setattr(rc, 'to_dict', mock_rate_card.to_dict))

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "body": json.dumps({
                "name": "Test Rate Card",
                "code_type": "hsn",
                "code": "1234",
                "currency": "USD",
                "pricing_model": "per_asset",
                "pricing_config": {
                    "pricing_type": "flat",
                    "flat_rate": "100.00"
                }
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 201

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_missing_user_header(self, mock_db_class):
        """Test create rate card without user header returns 401."""
        from functions.rate_cards.create import handler

        event = {
            "headers": {},
            "body": json.dumps({
                "name": "Test Rate Card",
                "code_type": "hsn",
                "code": "1234",
                "currency": "USD",
                "pricing_model": "per_asset",
                "pricing_config": {"pricing_type": "flat", "flat_rate": "100.00"}
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 401
        body = json.loads(response["body"])
        assert "Missing X-User-Id header" in body["error"]

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_user_not_found(self, mock_db_class):
        """Test create rate card with non-existent user returns 401."""
        from functions.rate_cards.create import handler

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = None
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "body": json.dumps({
                "name": "Test Rate Card",
                "code_type": "hsn",
                "code": "1234",
                "currency": "USD",
                "pricing_model": "per_asset",
                "pricing_config": {"pricing_type": "flat", "flat_rate": "100.00"}
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 401
        body = json.loads(response["body"])
        assert "User not found" in body["error"]

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_non_crm_user(self, mock_db_class):
        """Test create rate card by non-CRM user returns 403."""
        from functions.rate_cards.create import handler

        mock_user = create_mock_user(role_value="cco")
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_APPROVER_ID},
            "body": json.dumps({
                "name": "Test Rate Card",
                "code_type": "hsn",
                "code": "1234",
                "currency": "USD",
                "pricing_model": "per_asset",
                "pricing_config": {"pricing_type": "flat", "flat_rate": "100.00"}
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 403
        body = json.loads(response["body"])
        assert "Only CRM role" in body["error"]

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_duplicate_name(self, mock_db_class):
        """Test create rate card with duplicate name returns 400."""
        from functions.rate_cards.create import handler

        mock_user = create_mock_user(role_value="crm")
        existing_rate_card = create_mock_rate_card(name="Test Rate Card")

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,           # Get user
            existing_rate_card,  # Check existing - found!
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "body": json.dumps({
                "name": "Test Rate Card",
                "code_type": "hsn",
                "code": "1234",
                "currency": "USD",
                "pricing_model": "per_asset",
                "pricing_config": {"pricing_type": "flat", "flat_rate": "100.00"}
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "name already exists" in body["error"]

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_invalid_json(self, mock_db_class):
        """Test create rate card with invalid JSON returns 400."""
        from functions.rate_cards.create import handler

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "body": "invalid json"
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "Invalid JSON" in body["error"]

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_missing_required_fields(self, mock_db_class):
        """Test create rate card with missing required fields returns 400."""
        from functions.rate_cards.create import handler

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "body": json.dumps({
                "name": "Test Rate Card"
                # Missing other required fields
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_with_per_seat_pricing(self, mock_db_class):
        """Test create rate card with per-seat pricing."""
        from functions.rate_cards.create import handler

        mock_user = create_mock_user(role_value="crm")
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            None,
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        mock_rate_card = create_mock_rate_card()
        mock_session.refresh = MagicMock(side_effect=lambda rc: setattr(rc, 'to_dict', mock_rate_card.to_dict))

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "body": json.dumps({
                "name": "Seat Based Card",
                "code_type": "sac",
                "code": "9999",
                "currency": "USD",
                "pricing_model": "per_seat",
                "pricing_config": {
                    "seats": [{
                        "role": "processor",
                        "seats": 5,
                        "seat_type": "normal",
                        "rate": "25.00",
                        "rate_period": "per_hour"
                    }]
                }
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 201

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_pricing_model_config_mismatch(self, mock_db_class):
        """Test create rate card with mismatched pricing model and config returns 400."""
        from functions.rate_cards.create import handler

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "body": json.dumps({
                "name": "Test Rate Card",
                "code_type": "hsn",
                "code": "1234",
                "currency": "USD",
                "pricing_model": "per_asset",
                "pricing_config": {
                    "seats": [{  # This is per_seat config for per_asset model
                        "role": "processor",
                        "seats": 5,
                        "seat_type": "normal",
                        "rate": "25.00",
                        "rate_period": "per_hour"
                    }]
                }
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_with_submitted_to(self, mock_db_class):
        """Test create rate card with submission to approver."""
        from functions.rate_cards.create import handler

        mock_user = create_mock_user(role_value="crm")
        mock_approver = create_mock_user(
            user_id=TEST_APPROVER_ID,
            role_value="cco",
            email="cco@example.com"
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,      # Get user
            None,           # Check existing rate card
            mock_approver,  # Get approver
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        mock_rate_card = create_mock_rate_card()
        mock_session.refresh = MagicMock(side_effect=lambda rc: setattr(rc, 'to_dict', mock_rate_card.to_dict))

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "body": json.dumps({
                "name": "Test Rate Card",
                "code_type": "hsn",
                "code": "1234",
                "currency": "USD",
                "pricing_model": "per_asset",
                "pricing_config": {"pricing_type": "flat", "flat_rate": "100.00"},
                "submitted_to": TEST_APPROVER_ID
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 201

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_invalid_approver(self, mock_db_class):
        """Test create rate card with non-existent approver returns 400."""
        from functions.rate_cards.create import handler

        mock_user = create_mock_user(role_value="crm")

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,  # Get user
            None,       # Check existing rate card
            None,       # Get approver - not found
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "body": json.dumps({
                "name": "Test Rate Card",
                "code_type": "hsn",
                "code": "1234",
                "currency": "USD",
                "pricing_model": "per_asset",
                "pricing_config": {"pricing_type": "flat", "flat_rate": "100.00"},
                "submitted_to": "nonexistent-id"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "Submitted to user not found" in body["error"]

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_approver_cannot_approve(self, mock_db_class):
        """Test create rate card with user who cannot approve returns 400."""
        from functions.rate_cards.create import handler

        mock_user = create_mock_user(role_value="crm")
        mock_non_approver = create_mock_user(
            user_id=TEST_APPROVER_ID,
            role_value="bu_head",  # Cannot approve
            email="bu_head@example.com"
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            None,
            mock_non_approver,
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "body": json.dumps({
                "name": "Test Rate Card",
                "code_type": "hsn",
                "code": "1234",
                "currency": "USD",
                "pricing_model": "per_asset",
                "pricing_config": {"pricing_type": "flat", "flat_rate": "100.00"},
                "submitted_to": TEST_APPROVER_ID
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "cannot approve" in body["error"]

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_with_tiered_pricing(self, mock_db_class):
        """Test create rate card with tiered pricing."""
        from functions.rate_cards.create import handler

        mock_user = create_mock_user(role_value="crm")
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            None,
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        mock_rate_card = create_mock_rate_card()
        mock_session.refresh = MagicMock(side_effect=lambda rc: setattr(rc, 'to_dict', mock_rate_card.to_dict))

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "body": json.dumps({
                "name": "Tiered Rate Card",
                "code_type": "hsn",
                "code": "1234",
                "currency": "USD",
                "pricing_model": "per_asset",
                "pricing_config": {
                    "pricing_type": "tiered",
                    "tiers": [
                        {"from_units": 0, "to_units": 100, "rate": "10.00"},
                        {"from_units": 101, "to_units": None, "rate": "8.00"}
                    ],
                    "tier_rolling": "monthly"
                }
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 201

    @patch("functions.rate_cards.create.DatabaseSession")
    def test_create_rate_card_lowercase_header(self, mock_db_class):
        """Test create rate card with lowercase x-user-id header."""
        from functions.rate_cards.create import handler

        mock_user = create_mock_user(role_value="crm")
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            None,
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        mock_rate_card = create_mock_rate_card()
        mock_session.refresh = MagicMock(side_effect=lambda rc: setattr(rc, 'to_dict', mock_rate_card.to_dict))

        event = {
            "headers": {"x-user-id": TEST_USER_ID},  # lowercase
            "body": json.dumps({
                "name": "Test Rate Card",
                "code_type": "hsn",
                "code": "1234",
                "currency": "USD",
                "pricing_model": "per_asset",
                "pricing_config": {"pricing_type": "flat", "flat_rate": "100.00"}
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 201
