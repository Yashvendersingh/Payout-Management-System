from sqlalchemy.orm import Session
from models.withdrawal import Withdrawal
from typing import List
from utils.enums import WithdrawalStatus

class WithdrawalRepository:
    @staticmethod
    def create(db: Session, user_id: str, amount: float) -> Withdrawal:
        withdrawal = Withdrawal(user_id=user_id, amount=amount)
        db.add(withdrawal)
        db.flush()
        db.refresh(withdrawal)
        return withdrawal

    @staticmethod
    def get_by_user(db: Session, user_id: str) -> List[Withdrawal]:
        return db.query(Withdrawal).filter(Withdrawal.user_id == user_id).all()

    @staticmethod
    def get_failed(db: Session) -> List[Withdrawal]:
        return db.query(Withdrawal).filter(
            Withdrawal.status.in_([
                WithdrawalStatus.FAILED.value,
                WithdrawalStatus.CANCELLED.value,
                WithdrawalStatus.REJECTED.value
            ])
        ).all()

    @staticmethod
    def get_failed_by_user(db: Session, user_id: str) -> List[Withdrawal]:
        return db.query(Withdrawal).filter(
            Withdrawal.user_id == user_id,
            Withdrawal.status.in_([
                WithdrawalStatus.FAILED.value,
                WithdrawalStatus.CANCELLED.value,
                WithdrawalStatus.REJECTED.value
            ])
        ).all()

    @staticmethod
    def update_status(db: Session, withdrawal_id: str, status: str):
        withdrawal = db.query(Withdrawal).filter(Withdrawal.withdrawal_id == withdrawal_id).first()
        if withdrawal:
            withdrawal.status = status
            db.flush()
