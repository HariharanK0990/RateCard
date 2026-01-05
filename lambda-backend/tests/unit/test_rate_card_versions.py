"""Unit tests for rate card versions handler."""
import json
import pytest
from unittest.mock import patch, MagicMock
from tests.conftest import (
    create_mock_user,
    create_mock_rate_card,
    create_mock_rate_card_version,
    TEST_USER_ID,
    TEST_RATE_CARD_ID,
    TEST_TIMESTAMP
)


class TestVersionsHandler:
    """Tests for the rate card versions handler."""

    @patch("functions.rate_cards.versions.DatabaseSession")
    def test_get_versions_success(self, mock_db_class):
        """Test successful version history retrieval."""
        from functions.rate_cards.versions import handler

        mock_user = create_mock_user(role_value="crm")
        mock_rate_card = create_mock_rate_card()

        # Create versions with user relationships
        mock_created_by = create_mock_user()
        mock_version1 = create_mock_rate_card_version(version=1, status_value="approved", is_active=True)
        mock_version1.created_by = mock_created_by
        mock_version1.modified_by = None
        mock_version1.submitted_to = None
        mock_version1.approved_by = mock_created_by
        mock_version1.approved_at = TEST_TIMESTAMP

        mock_version2 = create_mock_rate_card_version(version=2, status_value="draft")
        mock_version2.created_by = mock_created_by
        mock_version2.modified_by = None
        mock_version2.submitted_to = None
        mock_version2.approved_by = None

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,      # Get user
            mock_rate_card  # Get rate card
        ]
        mock_session.query.return_value.filter.return_value.options.return_value.order_by.return_value.all.return_value = [
            mock_version2, mock_version1
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert "rate_card" in body
        assert "versions" in body
        assert "total_versions" in body

    @patch("functions.rate_cards.versions.DatabaseSession")
    def test_get_versions_missing_user_header(self, mock_db_class):
        """Test get versions without user header returns 401."""
        from functions.rate_cards.versions import handler

        event = {
            "headers": {},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID}
        }

        response = handler(event, {})

        assert response["statusCode"] == 401
        body = json.loads(response["body"])
        assert "Missing X-User-Id header" in body["error"]

    @patch("functions.rate_cards.versions.DatabaseSession")
    def test_get_versions_missing_rate_card_id(self, mock_db_class):
        """Test get versions without rate card ID returns 400."""
        from functions.rate_cards.versions import handler

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {}
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "Missing rate card ID" in body["error"]

    @patch("functions.rate_cards.versions.DatabaseSession")
    def test_get_versions_user_not_found(self, mock_db_class):
        """Test get versions with non-existent user returns 401."""
        from functions.rate_cards.versions import handler

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = None
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID}
        }

        response = handler(event, {})

        assert response["statusCode"] == 401

    @patch("functions.rate_cards.versions.DatabaseSession")
    def test_get_versions_user_cannot_view(self, mock_db_class):
        """Test get versions by user without view permission returns 403."""
        from functions.rate_cards.versions import handler

        mock_user = create_mock_user(role_value="pm")  # PM cannot view
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID}
        }

        response = handler(event, {})

        assert response["statusCode"] == 403

    @patch("functions.rate_cards.versions.DatabaseSession")
    def test_get_versions_rate_card_not_found(self, mock_db_class):
        """Test get versions for non-existent rate card returns 404."""
        from functions.rate_cards.versions import handler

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
            "pathParameters": {"rate_card_id": "nonexistent-id"}
        }

        response = handler(event, {})

        assert response["statusCode"] == 404

    @patch("functions.rate_cards.versions.DatabaseSession")
    def test_get_versions_includes_audit_trail(self, mock_db_class):
        """Test get versions includes audit trail information."""
        from functions.rate_cards.versions import handler

        mock_user = create_mock_user(role_value="crm")
        mock_rate_card = create_mock_rate_card()

        mock_approver = create_mock_user(role_value="cco", email="cco@example.com")
        mock_version = create_mock_rate_card_version(
            version=1,
            status_value="approved",
            is_active=True
        )
        mock_version.created_by = mock_user
        mock_version.modified_by = mock_user
        mock_version.submitted_to = mock_approver
        mock_version.approved_by = mock_approver
        mock_version.submitted_at = TEST_TIMESTAMP
        mock_version.approved_at = TEST_TIMESTAMP

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_rate_card
        ]
        mock_session.query.return_value.filter.return_value.options.return_value.order_by.return_value.all.return_value = [
            mock_version
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert len(body["versions"]) == 1
        version = body["versions"][0]
        assert "created_by" in version
        assert "modified_by" in version
        assert "submitted_to" in version
        assert "approved_by" in version
        assert "submitted_at" in version
        assert "approved_at" in version

    @patch("functions.rate_cards.versions.DatabaseSession")
    def test_get_versions_includes_rejection_reason(self, mock_db_class):
        """Test get versions includes rejection reason for rejected versions."""
        from functions.rate_cards.versions import handler

        mock_user = create_mock_user(role_value="crm")
        mock_rate_card = create_mock_rate_card()

        mock_version = create_mock_rate_card_version(
            version=1,
            status_value="rejected",
            rejection_reason="Pricing too high"
        )
        mock_version.created_by = mock_user
        mock_version.modified_by = None
        mock_version.submitted_to = None
        mock_version.approved_by = None

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_rate_card
        ]
        mock_session.query.return_value.filter.return_value.options.return_value.order_by.return_value.all.return_value = [
            mock_version
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        version = body["versions"][0]
        assert version["rejection_reason"] == "Pricing too high"

    @patch("functions.rate_cards.versions.DatabaseSession")
    def test_get_versions_multiple_versions(self, mock_db_class):
        """Test get versions with multiple versions."""
        from functions.rate_cards.versions import handler

        mock_user = create_mock_user(role_value="crm")
        mock_rate_card = create_mock_rate_card()

        versions = []
        for i in range(3, 0, -1):  # 3, 2, 1 (descending)
            v = create_mock_rate_card_version(version=i)
            v.created_by = mock_user
            v.modified_by = None
            v.submitted_to = None
            v.approved_by = None
            versions.append(v)

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_rate_card
        ]
        mock_session.query.return_value.filter.return_value.options.return_value.order_by.return_value.all.return_value = versions
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert body["total_versions"] == 3
        assert len(body["versions"]) == 3

    @patch("functions.rate_cards.versions.DatabaseSession")
    def test_get_versions_exception(self, mock_db_class):
        """Test get versions handles exceptions gracefully."""
        from functions.rate_cards.versions import handler

        mock_db_class.return_value.__enter__ = MagicMock(side_effect=Exception("DB Error"))

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID}
        }

        response = handler(event, {})

        assert response["statusCode"] == 500
        body = json.loads(response["body"])
        assert "error" in body
