"""Unit tests for change status handler."""
import json
import pytest
from unittest.mock import patch, MagicMock
from tests.conftest import (
    create_mock_user,
    create_mock_rate_card_version,
    TEST_USER_ID,
    TEST_APPROVER_ID,
    TEST_VERSION_ID
)


class TestChangeStatusHandler:
    """Tests for the change status handler."""

    # === DRAFT → PENDING_APPROVAL Tests ===

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_submit_for_approval_success(self, mock_db_class):
        """Test successful submission for approval."""
        from functions.rate_cards.change_status import handler

        mock_user = create_mock_user(role_value="crm")
        mock_approver = create_mock_user(
            user_id=TEST_APPROVER_ID,
            role_value="cco"
        )
        mock_version = create_mock_rate_card_version(
            status_value="draft",
            draft_version=1
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,     # Get user
            mock_version,  # Get version
            mock_approver  # Get approver
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,
                "status": "pending_approval",
                "submitted_to": TEST_APPROVER_ID
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_submit_for_approval_missing_submitted_to(self, mock_db_class):
        """Test submit for approval without submitted_to returns 400."""
        from functions.rate_cards.change_status import handler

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
                "status": "pending_approval"
                # Missing submitted_to
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "submitted_to is required" in body["error"]

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_submit_for_approval_non_editor(self, mock_db_class):
        """Test submit for approval by non-editor returns 403."""
        from functions.rate_cards.change_status import handler

        mock_user = create_mock_user(role_value="cco")  # Not an editor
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
                "status": "pending_approval",
                "submitted_to": TEST_APPROVER_ID
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 403

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_submit_for_approval_invalid_approver(self, mock_db_class):
        """Test submit for approval with invalid approver returns 400."""
        from functions.rate_cards.change_status import handler

        mock_user = create_mock_user(role_value="crm")
        mock_non_approver = create_mock_user(
            user_id=TEST_APPROVER_ID,
            role_value="bu_head"  # Cannot approve
        )
        mock_version = create_mock_rate_card_version(
            status_value="draft",
            draft_version=1
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            mock_version,
            mock_non_approver
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,
                "status": "pending_approval",
                "submitted_to": TEST_APPROVER_ID
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    # === PENDING_APPROVAL → APPROVED Tests ===

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_approve_success(self, mock_db_class):
        """Test successful approval."""
        from functions.rate_cards.change_status import handler

        mock_approver = create_mock_user(
            user_id=TEST_APPROVER_ID,
            role_value="cco"
        )
        mock_version = create_mock_rate_card_version(
            status_value="pending_approval",
            draft_version=1
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_approver,
            mock_version
        ]
        # Mock the update for deactivating other versions
        mock_session.query.return_value.filter.return_value.update = MagicMock()
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_APPROVER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,
                "status": "approved"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_approve_by_non_approver(self, mock_db_class):
        """Test approval by non-approver returns 403."""
        from functions.rate_cards.change_status import handler

        mock_user = create_mock_user(role_value="crm")  # Cannot approve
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
            "body": json.dumps({
                "draft_version": 1,
                "status": "approved"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 403

    # === PENDING_APPROVAL → REJECTED Tests ===

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_reject_success(self, mock_db_class):
        """Test successful rejection."""
        from functions.rate_cards.change_status import handler

        mock_approver = create_mock_user(
            user_id=TEST_APPROVER_ID,
            role_value="cco"
        )
        mock_version = create_mock_rate_card_version(
            status_value="pending_approval",
            draft_version=1
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_approver,
            mock_version
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_APPROVER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,
                "status": "rejected",
                "rejection_reason": "Pricing is too high"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_reject_missing_reason(self, mock_db_class):
        """Test rejection without reason returns 400."""
        from functions.rate_cards.change_status import handler

        mock_approver = create_mock_user(
            user_id=TEST_APPROVER_ID,
            role_value="cco"
        )
        mock_version = create_mock_rate_card_version(
            status_value="pending_approval",
            draft_version=1
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_approver,
            mock_version
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_APPROVER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,
                "status": "rejected"
                # Missing rejection_reason
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "rejection_reason is required" in body["error"]

    # === PENDING_APPROVAL → DRAFT (Withdraw) Tests ===

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_withdraw_success(self, mock_db_class):
        """Test successful withdrawal."""
        from functions.rate_cards.change_status import handler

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
            "body": json.dumps({
                "draft_version": 1,
                "status": "draft"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    # === REJECTED → DRAFT (Re-edit) Tests ===

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_reedit_rejected_success(self, mock_db_class):
        """Test successful re-edit of rejected version."""
        from functions.rate_cards.change_status import handler

        mock_user = create_mock_user(role_value="crm")
        mock_version = create_mock_rate_card_version(
            status_value="rejected",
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
                "status": "draft"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 200

    # === APPROVED → Any (Locked) Tests ===

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_change_approved_status(self, mock_db_class):
        """Test changing approved status returns 400."""
        from functions.rate_cards.change_status import handler

        mock_user = create_mock_user(role_value="crm")
        mock_version = create_mock_rate_card_version(
            status_value="approved",  # Cannot change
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
                "status": "draft"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "approved version" in body["error"]

    # === Invalid Transition Tests ===

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_invalid_transition_draft_to_approved(self, mock_db_class):
        """Test invalid transition from draft to approved returns 400."""
        from functions.rate_cards.change_status import handler

        mock_user = create_mock_user(role_value="cco")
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
            "headers": {"X-User-Id": TEST_APPROVER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,
                "status": "approved"  # Invalid: draft cannot go directly to approved
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "Invalid transition" in body["error"]

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_invalid_transition_rejected_to_approved(self, mock_db_class):
        """Test invalid transition from rejected to approved returns 400."""
        from functions.rate_cards.change_status import handler

        mock_user = create_mock_user(role_value="cco")
        mock_version = create_mock_rate_card_version(
            status_value="rejected",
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
            "headers": {"X-User-Id": TEST_APPROVER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,
                "status": "approved"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    # === Concurrency Control Tests ===

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_concurrency_conflict(self, mock_db_class):
        """Test version mismatch returns 409."""
        from functions.rate_cards.change_status import handler

        mock_user = create_mock_user(role_value="crm")
        mock_version = create_mock_rate_card_version(
            status_value="draft",
            draft_version=5  # Version is 5, but request says 3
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
                "draft_version": 3,  # Mismatch
                "status": "pending_approval",
                "submitted_to": TEST_APPROVER_ID
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 409
        body = json.loads(response["body"])
        assert "modified by another user" in body["error"]

    # === No Change Tests ===

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_same_status_no_change(self, mock_db_class):
        """Test changing to same status returns 200 with no change."""
        from functions.rate_cards.change_status import handler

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
                "status": "draft"  # Same as current
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert "unchanged" in body["message"]

    # === General Tests ===

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_missing_user_header(self, mock_db_class):
        """Test change status without user header returns 401."""
        from functions.rate_cards.change_status import handler

        event = {
            "headers": {},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({"draft_version": 1, "status": "approved"})
        }

        response = handler(event, {})

        assert response["statusCode"] == 401

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_missing_version_id(self, mock_db_class):
        """Test change status without version ID returns 400."""
        from functions.rate_cards.change_status import handler

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {},
            "body": json.dumps({"draft_version": 1, "status": "approved"})
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_version_not_found(self, mock_db_class):
        """Test change status for non-existent version returns 404."""
        from functions.rate_cards.change_status import handler

        mock_user = create_mock_user(role_value="crm")
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_user,
            None  # Version not found
        ]
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": "nonexistent-id"},
            "body": json.dumps({"draft_version": 1, "status": "approved"})
        }

        response = handler(event, {})

        assert response["statusCode"] == 404

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_invalid_json(self, mock_db_class):
        """Test change status with invalid JSON returns 400."""
        from functions.rate_cards.change_status import handler

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": "invalid json"
        }

        response = handler(event, {})

        assert response["statusCode"] == 400

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_exception_handling(self, mock_db_class):
        """Test change status handles exceptions gracefully."""
        from functions.rate_cards.change_status import handler

        mock_db_class.return_value.__enter__ = MagicMock(side_effect=Exception("DB Error"))

        event = {
            "headers": {"X-User-Id": TEST_USER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({"draft_version": 1, "status": "approved"})
        }

        response = handler(event, {})

        assert response["statusCode"] == 500

    @patch("functions.rate_cards.change_status.DatabaseSession")
    def test_sales_lead_can_approve(self, mock_db_class):
        """Test Sales Lead can approve rate cards."""
        from functions.rate_cards.change_status import handler

        mock_approver = create_mock_user(
            user_id=TEST_APPROVER_ID,
            role_value="sales_lead"
        )
        mock_version = create_mock_rate_card_version(
            status_value="pending_approval",
            draft_version=1
        )

        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.side_effect = [
            mock_approver,
            mock_version
        ]
        mock_session.query.return_value.filter.return_value.update = MagicMock()
        mock_db_class.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_db_class.return_value.__exit__ = MagicMock(return_value=False)

        event = {
            "headers": {"X-User-Id": TEST_APPROVER_ID},
            "pathParameters": {"version_id": TEST_VERSION_ID},
            "body": json.dumps({
                "draft_version": 1,
                "status": "approved"
            })
        }

        response = handler(event, {})

        assert response["statusCode"] == 200
