import uuid
from sqlalchemy import Column, String, Date, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.database import Base

class Trip(Base):
    __tablename__ = 'trips'

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    user_id = Column(
        String,
        nullable=False,
        comment="Trip name",
    )

    name = Column(
        String(100),
        nullable=False, 
        comment="Trip name"
    )

    start_date = Column(
        Date,
        nullable=False,
        comment="Trip start date",
    )

    end_date = Column(
        Date,
        nullable=False,
        comment="Trip end date",
    )

    cover_image_url = Column(
        String,
        nullable=True,
        comment="Cover image URL",
    )

    is_public = Column(
        Boolean,
        nullable=False,
        default=False,
        comment="Whether trip is public",
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )