from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Enum as SQLEnum, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
import enum

from common.models.base import Base, TimestampMixin


class VersionStatus(enum.Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"


class PricingModel(enum.Enum):
    PER_ASSET = "per_asset"
    PER_SEAT = "per_seat"


class CodeType(enum.Enum):
    HSN = "hsn"  # Harmonized System of Nomenclature (goods)
    SAC = "sac"  # Services Accounting Code (services)


class RateCard(Base, TimestampMixin):
    """Rate card catalog - holds identity only, versions hold all content."""
    __tablename__ = "rate_cards"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, unique=True)

    # Relationships
    versions = relationship("RateCardVersion", back_populates="rate_card", order_by="RateCardVersion.version.desc()")

    def to_dict(self, include_versions=False):
        data = {
            "id": str(self.id),
            "name": self.name,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
        if include_versions:
            data["versions"] = [v.to_dict() for v in self.versions]
        return data

    @property
    def active_version(self):
        """Get the currently active version."""
        for v in self.versions:
            if v.is_active:
                return v
        return None

    @property
    def latest_version(self):
        """Get the latest version (highest version number)."""
        return self.versions[0] if self.versions else None


class RateCardVersion(Base, TimestampMixin):
    """Versioned rate card content with approval workflow."""
    __tablename__ = "rate_card_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rate_card_id = Column(UUID(as_uuid=True), ForeignKey("rate_cards.id"), nullable=False)
    version = Column(Integer, nullable=False, default=1)

    status = Column(SQLEnum(VersionStatus), nullable=False, default=VersionStatus.DRAFT)
    is_active = Column(Boolean, nullable=False, default=False)
    draft_version = Column(Integer, nullable=False, default=1)  # For optimistic concurrency control

    # Content fields (moved from RateCard for versioning)
    code_type = Column(SQLEnum(CodeType), nullable=False)
    code = Column(String(50), nullable=False)

    pricing_model = Column(SQLEnum(PricingModel), nullable=False)
    pricing_config = Column(JSONB, nullable=False, default=dict)

    currency = Column(String(3), nullable=False, default="USD")
    description = Column(String(1000))

    # Audit fields
    created_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    modified_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)  # Last editor (for drafts)
    submitted_to_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)  # Selected approver (CCO/Sales Lead)
    submitted_at = Column(DateTime(timezone=True), nullable=True)
    approved_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)  # Who actually approved/rejected
    approved_at = Column(DateTime(timezone=True), nullable=True)
    rejection_reason = Column(String(1000), nullable=True)

    # Relationships
    rate_card = relationship("RateCard", back_populates="versions")
    created_by = relationship("User", foreign_keys=[created_by_id])
    modified_by = relationship("User", foreign_keys=[modified_by_id])
    submitted_to = relationship("User", foreign_keys=[submitted_to_id])
    approved_by = relationship("User", foreign_keys=[approved_by_id])

    def to_dict(self):
        return {
            "id": str(self.id),
            "rate_card_id": str(self.rate_card_id),
            "version": self.version,
            "status": self.status.value,
            "is_active": self.is_active,
            "draft_version": self.draft_version,
            "code_type": self.code_type.value,
            "code": self.code,
            "pricing_model": self.pricing_model.value,
            "pricing_config": self.pricing_config,
            "currency": self.currency,
            "description": self.description,
            "created_by_id": str(self.created_by_id),
            "modified_by_id": str(self.modified_by_id) if self.modified_by_id else None,
            "submitted_to_id": str(self.submitted_to_id) if self.submitted_to_id else None,
            "submitted_at": self.submitted_at.isoformat() if self.submitted_at else None,
            "approved_by_id": str(self.approved_by_id) if self.approved_by_id else None,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "rejection_reason": self.rejection_reason,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
