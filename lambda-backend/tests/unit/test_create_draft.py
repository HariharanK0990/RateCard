"""Unit tests for create draft handler."""
import json
import pytest
from unittest.mock import patch, MagicMock
from tests.conftest import (
    create_mock_user,
    create_mock_rate_card,
    create_mock_rate_card_version,
    TEST_USER_ID,
    TEST_RATE_CARD_ID
)


class TestCreateDraftHandler:
    """Tests for the create draft handler."""

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_success(self, mock_db_class):
        """Test successful draft creation from approved version."""
        from functions.rate_cards.create_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_approved_version = create_mock_rate_card_version(
            version=1,
            status_value="approved",
            is_active=True
        )
        mock_rate_card = create_mock_rate_card(versions=[mock_approved_version])

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,      # Get user
            mock_rate_card  # Get rate card
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        # After refresh, the rate card should have the new version
        mock_session.refresh = MagicMock(side_effect=lambda rc: setattr(rc, 'to_dict', mock_rate_card.to_dict))

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID},
            "body": json.dumps({})
        }

        response = handler(event, {})

        assert response["statusCode"] == 201

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_missing_user_header(self, mock_db_class):
        """Test create draft without user header returns 401."""
        from functions.rate_cards.create_draft import handler

        event = {
            "headers": {},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID},
            "body": json.dumps({})
        }

        response = handler(event, {})

        assert response["statusCode"] == 401

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_missing_rate_card_id(self, mock_db_class):
        """Test create draft without rate card ID returns 400."""
        from functions.rate_cards.create_draft import handler

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {},
            "body": json.dumps({})
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_user_not_found(self, mock_db_class):
        """Test create draft with non-existent user returns 401."""
        from functions.rate_cards.create_draft import handler

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = None
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID},
            "body": json.dumps({})
        }

        response = handler(event, {})

        assert response["statusCode"] == 401

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_non_crm_user(self, mock_db_class):
        """Test create draft by non-CRM user returns 403."""
        from functions.rate_cards.create_draft import handler

        mock_user = create_mock_user(role_value="cco")  # Cannot edit
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID},
            "body": json.dumps({})
        }

        response = handler(event, {})

        assert response["statusCode"] == 403

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_rate_card_not_found(self, mock_db_class):
        """Test create draft for non-existent rate card returns 404."""
        from functions.rate_cards.create_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,  # Get user
            None        # Get rate card - not found
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": "nonexistent-id"},
            "body": json.dumps({})
        }

        response = handler(event, {})

        assert response["statusCode"] == 404

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_no_versions(self, mock_db_class):
        """Test create draft for rate card with no versions returns 400."""
        from functions.rate_cards.create_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_rate_card = create_mock_rate_card(versions=[])

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_rate_card
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID},
            "body": json.dumps({})
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "no versions" in body["error"]

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_from_non_approved_version(self, mock_db_class):
        """Test create draft from non-approved version returns 400."""
        from functions.rate_cards.create_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_draft_version = create_mock_rate_card_version(
            version=1,
            status_value="draft"  # Not approved
        )
        mock_rate_card = create_mock_rate_card(versions=[mock_draft_version])

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_rate_card
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID},
            "body": json.dumps({})
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "Cannot create new draft" in body["error"]

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_from_pending_version(self, mock_db_class):
        """Test create draft from pending_approval version returns 400."""
        from functions.rate_cards.create_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_pending_version = create_mock_rate_card_version(
            version=1,
            status_value="pending_approval"
        )
        mock_rate_card = create_mock_rate_card(versions=[mock_pending_version])

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_rate_card
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID},
            "body": json.dumps({})
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_from_rejected_version(self, mock_db_class):
        """Test create draft from rejected version returns 400."""
        from functions.rate_cards.create_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_rejected_version = create_mock_rate_card_version(
            version=1,
            status_value="rejected"
        )
        mock_rate_card = create_mock_rate_card(versions=[mock_rejected_version])

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_rate_card
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID},
            "body": json.dumps({})
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_with_overrides(self, mock_db_class):
        """Test create draft with field overrides."""
        from functions.rate_cards.create_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_approved_version = create_mock_rate_card_version(
            version=1,
            status_value="approved",
            is_active=True,
            code="1234",
            currency="USD"
        )
        mock_rate_card = create_mock_rate_card(versions=[mock_approved_version])

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_rate_card
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)
        mock_session.refresh = MagicMock(side_effect=lambda rc: setattr(rc, 'to_dict', mock_rate_card.to_dict))

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID},
            "body": json.dumps({
                "code": "5678",  # Override code
                "currency": "EUR",  # Override currency
                "description": "Updated description"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 201

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_with_new_pricing_config(self, mock_db_class):
        """Test create draft with new pricing configuration."""
        from functions.rate_cards.create_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_approved_version = create_mock_rate_card_version(
            version=1,
            status_value="approved",
            is_active=True
        )
        mock_rate_card = create_mock_rate_card(versions=[mock_approved_version])

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_rate_card
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)
        mock_session.refresh = MagicMock(side_effect=lambda rc: setattr(rc, 'to_dict', mock_rate_card.to_dict))

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID},
            "body": json.dumps({
                "pricing_config": {
                    "pricing_type": "flat",
                    "flat_rate": "150.00"
                }
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 201

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_invalid_json(self, mock_db_class):
        """Test create draft with invalid JSON returns 400."""
        from functions.rate_cards.create_draft import handler

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID},
            "body": "invalid json"
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    @patch("functions.rate_cards.create_draft.DatabaseSession")
    def test_create_draft_exception(self, mock_db_class):
        """Test create draft handles exceptions gracefully."""
        from functions.rate_cards.create_draft import handler

        mock_db_class.return_value.__enter__ = MagicMock(side_effect=Exception("DB Error"))

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID},
            "body": json.dumps({})
        }

        response = handler(event, {})

        assert response["statusCode"] == 500
