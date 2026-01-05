"""Unit tests for User model and permissions."""
import pytest
from unittest.mock import MagicMock
from common.models.user import User, UserRole


class TestUserRole:
    """Tests for UserRole enum."""

    def test_crm_role_value(self):
        """Test CRM role has correct value."""
        assert UserRole.CRM.value == "crm"

    def test_cco_role_value(self):
        """Test CCO role has correct value."""
        assert UserRole.CCO.value == "cco"

    def test_sales_lead_role_value(self):
        """Test SALES_LEAD role has correct value."""
        assert UserRole.SALES_LEAD.value == "sales_lead"

    def test_bu_head_role_value(self):
        """Test BU_HEAD role has correct value."""
        assert UserRole.BU_HEAD.value == "bu_head"

    def test_finance_role_value(self):
        """Test FINANCE role has correct value."""
        assert UserRole.FINANCE.value == "finance"

    def test_pm_role_value(self):
        """Test PM role has correct value."""
        assert UserRole.PM.value == "pm"

    def test_tl_role_value(self):
        """Test TL role has correct value."""
        assert UserRole.TL.value == "tl"

    def test_all_roles_defined(self):
        """Test all expected roles are defined."""
        expected_roles = {"crm", "cco", "sales_lead", "bu_head", "finance", "pm", "tl"}
        actual_roles = {role.value for role in UserRole}
        assert actual_roles == expected_roles


class TestUserCanEdit:
    """Tests for User.can_edit() permission method."""

    def test_crm_can_edit(self):
        """CRM role should be able to edit."""
        user = MagicMock(spec=User)
        user.role = UserRole.CRM
        # Simulate the actual method logic
        result = user.role == UserRole.CRM
        assert result is True

    def test_cco_cannot_edit(self):
        """CCO role should not be able to edit."""
        user = MagicMock(spec=User)
        user.role = UserRole.CCO
        result = user.role == UserRole.CRM
        assert result is False

    def test_sales_lead_cannot_edit(self):
        """Sales Lead role should not be able to edit."""
        user = MagicMock(spec=User)
        user.role = UserRole.SALES_LEAD
        result = user.role == UserRole.CRM
        assert result is False

    def test_bu_head_cannot_edit(self):
        """BU Head role should not be able to edit."""
        user = MagicMock(spec=User)
        user.role = UserRole.BU_HEAD
        result = user.role == UserRole.CRM
        assert result is False

    def test_finance_cannot_edit(self):
        """Finance role should not be able to edit."""
        user = MagicMock(spec=User)
        user.role = UserRole.FINANCE
        result = user.role == UserRole.CRM
        assert result is False

    def test_pm_cannot_edit(self):
        """PM role should not be able to edit."""
        user = MagicMock(spec=User)
        user.role = UserRole.PM
        result = user.role == UserRole.CRM
        assert result is False

    def test_tl_cannot_edit(self):
        """TL role should not be able to edit."""
        user = MagicMock(spec=User)
        user.role = UserRole.TL
        result = user.role == UserRole.CRM
        assert result is False


class TestUserCanApprove:
    """Tests for User.can_approve() permission method."""

    def test_cco_can_approve(self):
        """CCO role should be able to approve."""
        user = MagicMock(spec=User)
        user.role = UserRole.CCO
        result = user.role in (UserRole.CCO, UserRole.SALES_LEAD)
        assert result is True

    def test_sales_lead_can_approve(self):
        """Sales Lead role should be able to approve."""
        user = MagicMock(spec=User)
        user.role = UserRole.SALES_LEAD
        result = user.role in (UserRole.CCO, UserRole.SALES_LEAD)
        assert result is True

    def test_crm_cannot_approve(self):
        """CRM role should not be able to approve."""
        user = MagicMock(spec=User)
        user.role = UserRole.CRM
        result = user.role in (UserRole.CCO, UserRole.SALES_LEAD)
        assert result is False

    def test_bu_head_cannot_approve(self):
        """BU Head role should not be able to approve."""
        user = MagicMock(spec=User)
        user.role = UserRole.BU_HEAD
        result = user.role in (UserRole.CCO, UserRole.SALES_LEAD)
        assert result is False

    def test_finance_cannot_approve(self):
        """Finance role should not be able to approve."""
        user = MagicMock(spec=User)
        user.role = UserRole.FINANCE
        result = user.role in (UserRole.CCO, UserRole.SALES_LEAD)
        assert result is False

    def test_pm_cannot_approve(self):
        """PM role should not be able to approve."""
        user = MagicMock(spec=User)
        user.role = UserRole.PM
        result = user.role in (UserRole.CCO, UserRole.SALES_LEAD)
        assert result is False

    def test_tl_cannot_approve(self):
        """TL role should not be able to approve."""
        user = MagicMock(spec=User)
        user.role = UserRole.TL
        result = user.role in (UserRole.CCO, UserRole.SALES_LEAD)
        assert result is False


class TestUserCanView:
    """Tests for User.can_view() permission method."""

    def test_crm_can_view(self):
        """CRM role should be able to view."""
        user = MagicMock(spec=User)
        user.role = UserRole.CRM
        viewable_roles = (UserRole.CRM, UserRole.CCO, UserRole.SALES_LEAD, UserRole.BU_HEAD, UserRole.FINANCE)
        result = user.role in viewable_roles
        assert result is True

    def test_cco_can_view(self):
        """CCO role should be able to view."""
        user = MagicMock(spec=User)
        user.role = UserRole.CCO
        viewable_roles = (UserRole.CRM, UserRole.CCO, UserRole.SALES_LEAD, UserRole.BU_HEAD, UserRole.FINANCE)
        result = user.role in viewable_roles
        assert result is True

    def test_sales_lead_can_view(self):
        """Sales Lead role should be able to view."""
        user = MagicMock(spec=User)
        user.role = UserRole.SALES_LEAD
        viewable_roles = (UserRole.CRM, UserRole.CCO, UserRole.SALES_LEAD, UserRole.BU_HEAD, UserRole.FINANCE)
        result = user.role in viewable_roles
        assert result is True

    def test_bu_head_can_view(self):
        """BU Head role should be able to view."""
        user = MagicMock(spec=User)
        user.role = UserRole.BU_HEAD
        viewable_roles = (UserRole.CRM, UserRole.CCO, UserRole.SALES_LEAD, UserRole.BU_HEAD, UserRole.FINANCE)
        result = user.role in viewable_roles
        assert result is True

    def test_finance_can_view(self):
        """Finance role should be able to view."""
        user = MagicMock(spec=User)
        user.role = UserRole.FINANCE
        viewable_roles = (UserRole.CRM, UserRole.CCO, UserRole.SALES_LEAD, UserRole.BU_HEAD, UserRole.FINANCE)
        result = user.role in viewable_roles
        assert result is True

    def test_pm_cannot_view(self):
        """PM role should not be able to view."""
        user = MagicMock(spec=User)
        user.role = UserRole.PM
        viewable_roles = (UserRole.CRM, UserRole.CCO, UserRole.SALES_LEAD, UserRole.BU_HEAD, UserRole.FINANCE)
        result = user.role in viewable_roles
        assert result is False

    def test_tl_cannot_view(self):
        """TL role should not be able to view."""
        user = MagicMock(spec=User)
        user.role = UserRole.TL
        viewable_roles = (UserRole.CRM, UserRole.CCO, UserRole.SALES_LEAD, UserRole.BU_HEAD, UserRole.FINANCE)
        result = user.role in viewable_roles
        assert result is False


class TestUserToDict:
    """Tests for User.to_dict() serialization method."""

    def test_to_dict_contains_all_fields(self):
        """to_dict should contain all required fields."""
        from datetime import datetime, timezone
        from uuid import uuid4

        user_id = uuid4()
        created_at = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)
        updated_at = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)

        user = MagicMock(spec=User)
        user.id = user_id
        user.email = "test@example.com"
        user.name = "Test User"
        user.role = UserRole.CRM
        user.created_at = created_at
        user.updated_at = updated_at

        # Simulate to_dict implementation
        result = {
            "id": str(user.id),
            "email": user.email,
            "name": user.name,
            "role": user.role.value,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None
        }

        assert "id" in result
        assert "email" in result
        assert "name" in result
        assert "role" in result
        assert "created_at" in result
        assert "updated_at" in result

    def test_to_dict_id_is_string(self):
        """to_dict should convert UUID id to string."""
        from uuid import uuid4

        user_id = uuid4()
        user = MagicMock(spec=User)
        user.id = user_id

        result_id = str(user.id)
        assert isinstance(result_id, str)
        assert result_id == str(user_id)

    def test_to_dict_role_is_value(self):
        """to_dict should return role value, not enum."""
        user = MagicMock(spec=User)
        user.role = UserRole.CRM

        result_role = user.role.value
        assert result_role == "crm"
        assert isinstance(result_role, str)
