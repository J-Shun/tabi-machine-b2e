import uuid
from sqlalchemy import Column, DateTime, String
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base

class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Line User ID
    user_id = Column(String,  nullable=False, index=True)

    # refresh token hash
    token_hash = Column(String, nullable=False, unique=True)

    # expiration datetime
    expires_at = Column(DateTime, nullable=False)

    # token 是否撤銷
    revoked_at = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime, 
        default=func.now(),
        nullable=False
    )