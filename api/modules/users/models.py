import uuid

from sqlalchemy import TIMESTAMP, CheckConstraint, Column, Index, Text, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import validates

from models.base import Base


class User(Base):
    __tablename__ = "auth_users"
    __table_args__ = (
        CheckConstraint(
            "role IN ('admin', 'qa', 'supervisor', 'operator')",
            name="ck_auth_users_role",
        ),
        Index("uq_auth_users_email_lower", func.lower("email"), unique=True),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(Text, nullable=False)
    name = Column(Text, nullable=True)
    role = Column(Text, nullable=False)
    created_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=text("now()")
    )
    updated_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=text("now()")
    )

    @validates("email")
    def _normalize_email(self, key, value):
        return value.lower() if value else value
