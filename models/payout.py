import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database.db import Base
from utils.enums import PayoutStatus

class Payout(Base):
    __tablename__ = "payouts"

    payout_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.user_id"), nullable=False)
    sale_id = Column(String, ForeignKey("sales.sale_id"), nullable=False)
    amount = Column(Float, nullable=False)
    payout_type = Column(String, nullable=False)
    payout_status = Column(String, default=PayoutStatus.COMPLETED.value)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="payouts")
    sale = relationship("Sale", back_populates="payouts")
