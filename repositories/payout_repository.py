from sqlalchemy.orm import Session
from models.payout import Payout
from typing import List
from utils.enums import PayoutStatus

class PayoutRepository:
    @staticmethod
    def create(db: Session, user_id: str, sale_id: str, amount: float, payout_type: str, payout_status: str = PayoutStatus.COMPLETED.value) -> Payout:
        payout = Payout(
            user_id=user_id,
            sale_id=sale_id,
            amount=amount,
            payout_type=payout_type,
            payout_status=payout_status
        )
        db.add(payout)
        db.flush()
        db.refresh(payout)
        return payout

    @staticmethod
    def get_by_user(db: Session, user_id: str) -> List[Payout]:
        return db.query(Payout).filter(Payout.user_id == user_id).all()

    @staticmethod
    def get_by_sale(db: Session, sale_id: str) -> List[Payout]:
        return db.query(Payout).filter(Payout.sale_id == sale_id).all()
