from sqlalchemy.orm import Session
from services.recovery_service import recovery_service

class RecoveryController:
    @staticmethod
    def recover_failed_payouts(db: Session) -> dict:
        return recovery_service.recover_failed_payouts(db)

    @staticmethod
    def recover_for_user(db: Session, user_id: str) -> dict:
        return recovery_service.recover_failed_payouts_for_user(db, user_id)

recovery_controller = RecoveryController()
