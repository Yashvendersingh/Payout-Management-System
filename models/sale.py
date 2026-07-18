import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database.db import Base
from utils.enums import SaleStatus

class Sale(Base):
    __tablename__ = "sales"

    sale_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.user_id"), nullable=False)
    brand = Column(String, nullable=False)
    earning = Column(Float, nullable=False)
    status = Column(String, default=SaleStatus.PENDING.value)
    advance_paid = Column(Float, default=0.0)
    advance_transferred = Column(Boolean, default=False)
    reconciled = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="sales")
    payouts = relationship("Payout", back_populates="sale")
