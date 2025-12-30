from sqlalchemy import Column, String, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
import uuid
import enum

from common.models.base import Base, TimestampMixin


class UserRole(enum.Enum):
    CRM = "crm"                    # Can edit rate cards
    CCO = "cco"                    # Can approve rate cards
    SALES_LEAD = "sales_lead"     # Can approve rate cards
    BU_HEAD = "bu_head"           # View only
    FINANCE = "finance"           # View only
    PM = "pm"                      # No access
    TL = "tl"                      # No access


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), nullable=False, unique=True)
    name = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False)

    def to_dict(self):
        return {
            "id": str(self.id),
            "email": self.email,
            "name": self.name,
            "role": self.role.value,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    def can_edit(self) -> bool:
        return self.role == UserRole.CRM

    def can_approve(self) -> bool:
        return self.role in (UserRole.CCO, UserRole.SALES_LEAD)

    def can_view(self) -> bool:
        return self.role in (UserRole.CRM, UserRole.CCO, UserRole.SALES_LEAD, UserRole.BU_HEAD, UserRole.FINANCE)
