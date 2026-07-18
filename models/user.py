import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, DateTime
from sqlalchemy.orm import relationship
from database.db import Base

class User(Base):
    __tablename__ = "users"

    user_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    wallet_balance = Column(Float, default=0.0)
    withdrawable_balance = Column(Float, default=0.0)
    last_withdrawal_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    sales = relationship("Sale", back_populates="user")
    payouts = relationship("Payout", back_populates="user")
    withdrawals = relationship("Withdrawal", back_populates="user")
