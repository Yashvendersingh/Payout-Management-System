from sqlalchemy.orm import Session
from schemas.withdrawal_schema import CreateWithdrawalRequest
from services.withdrawal_service import withdrawal_service

class WithdrawalController:
    @staticmethod
    def request_withdrawal(db: Session, request: CreateWithdrawalRequest) -> dict:
        return withdrawal_service.request_withdrawal(db, request.user_id, request.amount)

withdrawal_controller = WithdrawalController()
