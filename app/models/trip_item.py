import uuid
from sqlalchemy import Column, String, Text, Date, DateTime, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.database import Base

class TripItem(Base):
  __tablename__ = 'trip_items'

  id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

  # 關聯 Trip
  trip_id = Column(
    UUID(as_uuid=True),
    ForeignKey('trips.id', ondelete="CASCADE"),
    nullable=False,
    index=True,
  )

  # 行程日期（用來分組）
  date = Column(Date, nullable=False, index=True)

  # 同天排序
  sort_order = Column(Integer, nullable=False)

  # 類型
  type = Column(String(50), nullable=False)

  # 標題
  title = Column(String(255), nullable=False)

  # 備註
  notes = Column(Text, nullable=True)

  location = Column(String(255), nullable=True)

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