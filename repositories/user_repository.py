from sqlalchemy.orm import Session
from models.user import User
from typing import List, Optional
from datetime import datetime

class UserRepository:
    @staticmethod
    def create(db: Session, name: str) -> User:
        user = User(name=name)
        db.add(user)
        db.flush()
        db.refresh(user)
        return user

    @staticmethod
    def get_by_id(db: Session, user_id: str) -> Optional[User]:
        return db.query(User).filter(User.user_id == user_id).first()

    @staticmethod
    def get_all(db: Session) -> List[User]:
        return db.query(User).all()

    @staticmethod
    def update_balance(db: Session, user_id: str, wallet_delta: float, withdrawable_delta: float):
        user = db.query(User).filter(User.user_id == user_id).first()
        if user:
            user.wallet_balance += wallet_delta
            user.withdrawable_balance += withdrawable_delta
            db.flush()

    @staticmethod
    def update_last_withdrawal(db: Session, user_id: str, timestamp: datetime):
        user = db.query(User).filter(User.user_id == user_id).first()
        if user:
            user.last_withdrawal_at = timestamp
            db.flush()
