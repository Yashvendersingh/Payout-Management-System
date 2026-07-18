from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta
from repositories.user_repository import UserRepository
from repositories.withdrawal_repository import WithdrawalRepository
from utils.exceptions import UserNotFoundError, WithdrawalCooldownError, InsufficientBalanceError

class WithdrawalService:
    def request_withdrawal(self, db: Session, user_id: str, amount: float) -> dict:
        user = UserRepository.get_by_id(db, user_id)
        if not user:
            raise UserNotFoundError()
            
        utcnow = datetime.now(timezone.utc)
        if user.last_withdrawal_at and (utcnow.replace(tzinfo=None) - user.last_withdrawal_at.replace(tzinfo=None)) < timedelta(hours=24):
            raise WithdrawalCooldownError()
            
        if amount > user.withdrawable_balance:
            raise InsufficientBalanceError()
            
        UserRepository.update_balance(db, user_id, wallet_delta=0.0, withdrawable_delta=-amount)
        withdrawal = WithdrawalRepository.create(db, user_id, amount)
        UserRepository.update_last_withdrawal(db, user_id, utcnow)
        
        db.commit()
        
        return {
            "withdrawal_id": withdrawal.withdrawal_id,
            "user_id": user_id,
            "amount": amount,
            "status": withdrawal.status
        }

withdrawal_service = WithdrawalService()
