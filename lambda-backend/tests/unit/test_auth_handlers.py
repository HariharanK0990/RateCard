"""Unit tests for authentication handlers."""
import json
import pytest
from unittest.mock import patch, MagicMock
from tests.conftest import create_mock_user, TEST_USER_ID


class TestLoginHandler:
    """Tests for the login handler."""

    @patch("functions.auth.login.DatabaseSession")
    def test_login_success(self, mock_db_class):
        """Test successful login returns user data."""
        from functions.auth.login import handler

        # Setup mock
        mock_user = create_mock_user()
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "body": json.dumps({"email": "test@example.com"})
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert body["email"] == "test@example.com"
        assert body["role"] == "crm"

    @patch("functions.auth.login.DatabaseSession")
    def test_login_missing_email(self, mock_db_class):
        """Test login without email returns 400."""
        from functions.auth.login import handler

        event = {
            "body": json.dumps({})
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "Email is required" in body["error"]

    @patch("functions.auth.login.DatabaseSession")
    def test_login_empty_body(self, mock_db_class):
        """Test login with empty body returns 400."""
        from functions.auth.login import handler

        event = {
            "body": None
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "Email is required" in body["error"]

    @patch("functions.auth.login.DatabaseSession")
    def test_login_user_not_found(self, mock_db_class):
        """Test login with non-existent user returns 404."""
        from functions.auth.login import handler

        # Setup mock to return None (user not found)
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = None
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "body": json.dumps({"email": "nonexistent@example.com"})
        }

        response = handler(event, {})

        assert response["statusCode"] == 404
        body = json.loads(response["body"])
        assert "User not found" in body["error"]

    @patch("functions.auth.login.DatabaseSession")
    def test_login_exception(self, mock_db_class):
        """Test login handles exceptions gracefully."""
        from functions.auth.login import handler

        # Setup mock to raise exception
        mock_db_class.return_value.__enter__ = MagicMock(side_effect=Exception("DB Error"))

        event = {
            "body": json.dumps({"email": "test@example.com"})
        }

        response = handler(event, {})

        assert response["statusCode"] == 500
        body = json.loads(response["body"])
        assert "error" in body

    @patch("functions.auth.login.DatabaseSession")
    def test_login_returns_all_user_fields(self, mock_db_class):
        """Test login response contains all required user fields."""
        from functions.auth.login import handler

        mock_user = create_mock_user(
            user_id=TEST_USER_ID,
            email="test@example.com",
            name="Test User",
            role_value="crm"
        )
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_user
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "body": json.dumps({"email": "test@example.com"})
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert "id" in body
        assert "email" in body
        assert "name" in body
        assert "role" in body
        assert "created_at" in body
        assert "updated_at" in body


class TestUsersHandler:
    """Tests for the users list handler."""

    @patch("functions.auth.users.DatabaseSession")
    def test_list_users_success(self, mock_db_class):
        """Test successful listing of all users."""
        from functions.auth.users import handler

        mock_users = [
            create_mock_user(user_id="1", email="user1@example.com", name="User 1"),
            create_mock_user(user_id="2", email="user2@example.com", name="User 2"),
        ]
        mock_session = MagicMock()
        mock_session.query.return_value.order_by.return_value.all.return_value = mock_users
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {}

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert "users" in body
        assert len(body["users"]) == 2

    @patch("functions.auth.users.DatabaseSession")
    def test_list_users_with_role_filter(self, mock_db_class):
        """Test filtering users by role."""
        from functions.auth.users import handler

        mock_cco_user = create_mock_user(role_value="cco", email="cco@example.com")
        mock_session = MagicMock()
        # Setup the chain for role filtering
        mock_query = MagicMock()
        mock_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value.all.return_value = [mock_cco_user]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "queryStringParameters": {"roles": "cco"}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert "users" in body

    @patch("functions.auth.users.DatabaseSession")
    def test_list_users_multiple_role_filter(self, mock_db_class):
        """Test filtering users by multiple roles."""
        from functions.auth.users import handler

        mock_users = [
            create_mock_user(role_value="cco", email="cco@example.com"),
            create_mock_user(role_value="sales_lead", email="sales@example.com"),
        ]
        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value.all.return_value = mock_users
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "queryStringParameters": {"roles": "cco,sales_lead"}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert "users" in body

    @patch("functions.auth.users.DatabaseSession")
    def test_list_users_invalid_role_ignored(self, mock_db_class):
        """Test that invalid roles are ignored in filter."""
        from functions.auth.users import handler

        mock_users = []
        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_session.query.return_value = mock_query
        mock_query.order_by.return_value.all.return_value = mock_users
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "queryStringParameters": {"roles": "invalid_role"}
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    @patch("functions.auth.users.DatabaseSession")
    def test_list_users_no_query_params(self, mock_db_class):
        """Test listing users without query parameters."""
        from functions.auth.users import handler

        mock_users = [create_mock_user()]
        mock_session = MagicMock()
        mock_session.query.return_value.order_by.return_value.all.return_value = mock_users
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "queryStringParameters": None
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    @patch("functions.auth.users.DatabaseSession")
    def test_list_users_exception(self, mock_db_class):
        """Test users handler handles exceptions gracefully."""
        from functions.auth.users import handler

        mock_db_class.return_value.__enter__ = MagicMock(side_effect=Exception("DB Error"))

        event = {}

        response = handler(event, {})

        assert response["statusCode"] == 500
        body = json.loads(response["body"])
        assert "error" in body

    @patch("functions.auth.users.DatabaseSession")
    def test_list_users_empty_result(self, mock_db_class):
        """Test listing users when no users exist."""
        from functions.auth.users import handler

        mock_session = MagicMock()
        mock_session.query.return_value.order_by.return_value.all.return_value = []
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {}

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert body["users"] == []
