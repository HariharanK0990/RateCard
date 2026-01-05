"""Unit tests for update draft handler."""
import json
import pytest
from unittest.mock import patch, MagicMock
from tests.conftest import (
    create_mock_user,
    create_mock_rate_card_version,
    TEST_USER_ID,
    TEST_VERSION_ID
)


class TestUpdateDraftHandler:
    """Tests for the update draft handler."""

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_success(self, mock_db_class):
        """Test successful draft update."""
        from functions.rate_cards.update_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_version = create_mock_rate_card_version(
            status_value="draft",
            draft_version=1
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,    # Get user
            mock_version  # Get version
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,
                "code": "5678"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_missing_user_header(self, mock_db_class):
        """Test update draft without user header returns 401."""
        from functions.rate_cards.update_draft import handler

        event = {
            "headers": {},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({"draft_version": 1})
        }

        response = handler(event, {})

        assert response["statusCode"] == 401

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_missing_version_id(self, mock_db_class):
        """Test update draft without version ID returns 400."""
        from functions.rate_cards.update_draft import handler

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {},
            "body": json.dumps({"draft_version": 1})
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_missing_draft_version(self, mock_db_class):
        """Test update draft without draft_version returns 400."""
        from functions.rate_cards.update_draft import handler

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "code": "5678"
                # Missing draft_version
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_user_not_found(self, mock_db_class):
        """Test update draft with non-existent user returns 401."""
        from functions.rate_cards.update_draft import handler

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = None
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({"draft_version": 1})
        }

        response = handler(event, {})

        assert response["statusCode"] == 401

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_non_crm_user(self, mock_db_class):
        """Test update draft by non-CRM user returns 403."""
        from functions.rate_cards.update_draft import handler

        mock_user = create_mock_user(role_value="cco")  # Cannot edit
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({"draft_version": 1})
        }

        response = handler(event, {})

        assert response["statusCode"] == 403

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_version_not_found(self, mock_db_class):
        """Test update draft for non-existent version returns 404."""
        from functions.rate_cards.update_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,  # Get user
            None        # Get version - not found
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": "nonexistent-id"},
            "body": json.dumps({"draft_version": 1})
        }

        response = handler(event, {})

        assert response["statusCode"] == 404

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_approved_version(self, mock_db_class):
        """Test update approved version returns 409."""
        from functions.rate_cards.update_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_version = create_mock_rate_card_version(
            status_value="approved",  # Cannot edit approved
            draft_version=1
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_version
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({"draft_version": 1})
        }

        response = handler(event, {})

        assert response["statusCode"] == 409

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_pending_approval_version(self, mock_db_class):
        """Test update pending_approval version returns 409."""
        from functions.rate_cards.update_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_version = create_mock_rate_card_version(
            status_value="pending_approval",
            draft_version=1
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_version
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({"draft_version": 1})
        }

        response = handler(event, {})

        assert response["statusCode"] == 409

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_concurrency_conflict(self, mock_db_class):
        """Test update draft with version mismatch returns 409."""
        from functions.rate_cards.update_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_version = create_mock_rate_card_version(
            status_value="draft",
            draft_version=2  # Version is 2, but request says 1
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_version
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,  # Mismatch
                "code": "5678"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 409
        body = json.loads(response["body"])
        assert "modified by another user" in body["error"]
        assert body["current_draft_version"] == 2

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_rejected_version(self, mock_db_class):
        """Test update rejected version resets to draft."""
        from functions.rate_cards.update_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_version = create_mock_rate_card_version(
            status_value="rejected",  # Can edit rejected
            draft_version=1,
            rejection_reason="Pricing too high"
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_version
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,
                "code": "5678"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_all_fields(self, mock_db_class):
        """Test update draft with all updatable fields."""
        from functions.rate_cards.update_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_version = create_mock_rate_card_version(
            status_value="draft",
            draft_version=1
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_version
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,
                "code_type": "sac",
                "code": "9999",
                "currency": "EUR",
                "description": "Updated description",
                "pricing_config": {
                    "pricing_type": "flat",
                    "flat_rate": "200.00"
                }
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_pricing_model_config_mismatch(self, mock_db_class):
        """Test update draft with mismatched pricing returns 400."""
        from functions.rate_cards.update_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_version = create_mock_rate_card_version(
            status_value="draft",
            draft_version=1,
            pricing_model_value="per_asset"
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_version
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,
                "pricing_config": {
                    "seats": [{  # per_seat config for per_asset model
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

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_invalid_json(self, mock_db_class):
        """Test update draft with invalid JSON returns 400."""
        from functions.rate_cards.update_draft import handler

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": "invalid json"
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_exception(self, mock_db_class):
        """Test update draft handles exceptions gracefully."""
        from functions.rate_cards.update_draft import handler

        mock_db_class.return_value.__enter__ = MagicMock(side_effect=Exception("DB Error"))

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({"draft_version": 1})
        }

        response = handler(event, {})

        assert response["statusCode"] == 500

    @patch("functions.rate_cards.update_draft.DatabaseSession")
    def test_update_draft_increments_draft_version(self, mock_db_class):
        """Test update draft increments draft_version."""
        from functions.rate_cards.update_draft import handler

        mock_user = create_mock_user(role_value="crm")
        mock_version = create_mock_rate_card_version(
            status_value="draft",
            draft_version=5
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_version
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 5,
                "code": "5678"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        # Check that draft_version was incremented
        assert mock_version.draft_version == 6
