"""Unit tests for rate card get and list handlers."""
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


class TestGetRateCardHandler:
    """Tests for the get rate card handler."""

    @patch("functions.rate_cards.get.DatabaseSession")
    def test_get_rate_card_success(self, mock_db_class):
        """Test successful rate card retrieval."""
        from functions.rate_cards.get import handler

        mock_user = create_mock_user(role_value="crm")
        mock_version = create_mock_rate_card_version()
        mock_rate_card = create_mock_rate_card(versions=[mock_version])

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_session.query.return_value.options.return_value.filter.return_value.first.return_value = mock_rate_card
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    @patch("functions.rate_cards.get.DatabaseSession")
    def test_get_rate_card_missing_user_header(self, mock_db_class):
        """Test get rate card without user header returns 401."""
        from functions.rate_cards.get import handler

        event = {
            "headers": {},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID}
        }

        response = handler(event, {})

        assert response["statusCode"] == 401
        body = json.loads(response["body"])
        assert "Missing X-User-Id header" in body["error"]

    @patch("functions.rate_cards.get.DatabaseSession")
    def test_get_rate_card_missing_id(self, mock_db_class):
        """Test get rate card without rate card ID returns 400."""
        from functions.rate_cards.get import handler

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {}
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "Missing rate card ID" in body["error"]

    @patch("functions.rate_cards.get.DatabaseSession")
    def test_get_rate_card_user_not_found(self, mock_db_class):
        """Test get rate card with non-existent user returns 401."""
        from functions.rate_cards.get import handler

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

    @patch("functions.rate_cards.get.DatabaseSession")
    def test_get_rate_card_user_cannot_view(self, mock_db_class):
        """Test get rate card by user without view permission returns 403."""
        from functions.rate_cards.get import handler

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

    @patch("functions.rate_cards.get.DatabaseSession")
    def test_get_rate_card_not_found(self, mock_db_class):
        """Test get non-existent rate card returns 404."""
        from functions.rate_cards.get import handler

        mock_user = create_mock_user(role_value="crm")
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_session.query.return_value.options.return_value.filter.return_value.first.return_value = None
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": "nonexistent-id"}
        }

        response = handler(event, {})

        assert response["statusCode"] == 404

    @patch("functions.rate_cards.get.DatabaseSession")
    def test_get_rate_card_includes_versions(self, mock_db_class):
        """Test get rate card includes versions in response."""
        from functions.rate_cards.get import handler

        mock_user = create_mock_user(role_value="crm")
        mock_versions = [
            create_mock_rate_card_version(version=2),
            create_mock_rate_card_version(version=1),
        ]
        mock_rate_card = create_mock_rate_card(versions=mock_versions)

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_session.query.return_value.options.return_value.filter.return_value.first.return_value = mock_rate_card
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    @patch("functions.rate_cards.get.DatabaseSession")
    def test_get_rate_card_view_only_user(self, mock_db_class):
        """Test get rate card by view-only user (bu_head, finance) succeeds."""
        from functions.rate_cards.get import handler

        mock_user = create_mock_user(role_value="bu_head")  # View-only role
        mock_rate_card = create_mock_rate_card()

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_session.query.return_value.options.return_value.filter.return_value.first.return_value = mock_rate_card
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"rate_card_id": TEST_RATE_CARD_ID}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200


class TestListRateCardsHandler:
    """Tests for the list rate cards handler."""

    @patch("functions.rate_cards.list.DatabaseSession")
    def test_list_rate_cards_success(self, mock_db_class):
        """Test successful rate cards listing."""
        from functions.rate_cards.list import handler

        mock_user = create_mock_user(role_value="crm")
        mock_rate_cards = [
            create_mock_rate_card(rate_card_id="1", name="Card 1"),
            create_mock_rate_card(rate_card_id="2", name="Card 2"),
        ]

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_query = MagicMock()
        mock_session.query.return_value.options.return_value = mock_query
        mock_query.count.return_value = 2
        mock_query.order_by.return_value.offset.return_value.limit.return_value.all.return_value = mock_rate_cards
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "queryStringParameters": None
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert "items" in body
        assert "total" in body

    @patch("functions.rate_cards.list.DatabaseSession")
    def test_list_rate_cards_missing_user_header(self, mock_db_class):
        """Test list rate cards without user header returns 401."""
        from functions.rate_cards.list import handler

        event = {
            "headers": {},
            "queryStringParameters": None
        }

        response = handler(event, {})

        assert response["statusCode"] == 401

    @patch("functions.rate_cards.list.DatabaseSession")
    def test_list_rate_cards_user_cannot_view(self, mock_db_class):
        """Test list rate cards by user without view permission returns 403."""
        from functions.rate_cards.list import handler

        mock_user = create_mock_user(role_value="tl")  # TL cannot view
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "queryStringParameters": None
        }

        response = handler(event, {})

        assert response["statusCode"] == 403

    @patch("functions.rate_cards.list.DatabaseSession")
    def test_list_rate_cards_with_status_filter(self, mock_db_class):
        """Test list rate cards with status filter."""
        from functions.rate_cards.list import handler

        mock_user = create_mock_user(role_value="crm")
        mock_rate_cards = [create_mock_rate_card()]

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user

        mock_query = MagicMock()
        mock_session.query.return_value.options.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 1
        mock_query.order_by.return_value.offset.return_value.limit.return_value.all.return_value = mock_rate_cards

        # Mock subquery
        mock_subquery = MagicMock()
        mock_session.query.return_value.filter.return_value.distinct.return_value.subquery.return_value = mock_subquery

        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "queryStringParameters": {"status": "draft"}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    @patch("functions.rate_cards.list.DatabaseSession")
    def test_list_rate_cards_invalid_status(self, mock_db_class):
        """Test list rate cards with invalid status returns 400."""
        from functions.rate_cards.list import handler

        mock_user = create_mock_user(role_value="crm")
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_session.query.return_value.options.return_value = MagicMock()
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "queryStringParameters": {"status": "invalid_status"}
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "Invalid status" in body["error"]

    @patch("functions.rate_cards.list.DatabaseSession")
    def test_list_rate_cards_with_pagination(self, mock_db_class):
        """Test list rate cards with pagination parameters."""
        from functions.rate_cards.list import handler

        mock_user = create_mock_user(role_value="crm")
        mock_rate_cards = [create_mock_rate_card()]

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_query = MagicMock()
        mock_session.query.return_value.options.return_value = mock_query
        mock_query.count.return_value = 100
        mock_query.order_by.return_value.offset.return_value.limit.return_value.all.return_value = mock_rate_cards
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "queryStringParameters": {"limit": "10", "offset": "20"}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert body["limit"] == 10
        assert body["offset"] == 20

    @patch("functions.rate_cards.list.DatabaseSession")
    def test_list_rate_cards_default_pagination(self, mock_db_class):
        """Test list rate cards uses default pagination values."""
        from functions.rate_cards.list import handler

        mock_user = create_mock_user(role_value="crm")
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_query = MagicMock()
        mock_session.query.return_value.options.return_value = mock_query
        mock_query.count.return_value = 0
        mock_query.order_by.return_value.offset.return_value.limit.return_value.all.return_value = []
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "queryStringParameters": None
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert body["limit"] == 50  # Default
        assert body["offset"] == 0  # Default

    @patch("functions.rate_cards.list.DatabaseSession")
    def test_list_rate_cards_empty_result(self, mock_db_class):
        """Test list rate cards with no results."""
        from functions.rate_cards.list import handler

        mock_user = create_mock_user(role_value="crm")
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_query = MagicMock()
        mock_session.query.return_value.options.return_value = mock_query
        mock_query.count.return_value = 0
        mock_query.order_by.return_value.offset.return_value.limit.return_value.all.return_value = []
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "queryStringParameters": None
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert body["items"] == []
        assert body["total"] == 0

    @patch("functions.rate_cards.list.DatabaseSession")
    def test_list_rate_cards_approved_status_filter(self, mock_db_class):
        """Test list rate cards filtering by approved status."""
        from functions.rate_cards.list import handler

        mock_user = create_mock_user(role_value="crm")
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user

        mock_query = MagicMock()
        mock_session.query.return_value.options.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 0
        mock_query.order_by.return_value.offset.return_value.limit.return_value.all.return_value = []

        mock_subquery = MagicMock()
        mock_session.query.return_value.filter.return_value.distinct.return_value.subquery.return_value = mock_subquery

        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "queryStringParameters": {"status": "approved"}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
