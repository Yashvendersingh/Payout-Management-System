from sqlalchemy.orm import Session
from services.advance_payout_service import advance_payout_service

class PayoutController:
    @staticmethod
    def process_advance_payouts(db: Session) -> dict:
        return advance_payout_service.process_advance_payouts(db)

    @staticmethod
    def process_advance_payouts_for_user(db: Session, user_id: str) -> dict:
        return advance_payout_service.process_advance_payouts_for_user(db, user_id)

payout_controller = PayoutController()
