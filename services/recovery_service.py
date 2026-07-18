from sqlalchemy.orm import Session
from repositories.withdrawal_repository import WithdrawalRepository
from repositories.user_repository import UserRepository
from utils.enums import WithdrawalStatus

class RecoveryService:
    def recover_failed_payouts(self, db: Session) -> dict:
        withdrawals = WithdrawalRepository.get_failed(db)
        return self._process_recovery(db, withdrawals)

    def recover_failed_payouts_for_user(self, db: Session, user_id: str) -> dict:
        withdrawals = WithdrawalRepository.get_failed_by_user(db, user_id)
        return self._process_recovery(db, withdrawals)

    def _process_recovery(self, db: Session, withdrawals) -> dict:
        total_recovered_amount = 0.0
        recovered_count = 0
        details = []

        for withdrawal in withdrawals:
            amount = withdrawal.amount
            user_id = withdrawal.user_id
            
            UserRepository.update_balance(db, user_id, wallet_delta=0.0, withdrawable_delta=amount)
            WithdrawalRepository.update_status(db, withdrawal.withdrawal_id, WithdrawalStatus.RECOVERED.value)
            
            total_recovered_amount += amount
            recovered_count += 1
            details.append({
                "withdrawal_id": withdrawal.withdrawal_id,
                "amount": amount
            })

        db.commit()

        return {
            "recovered_count": recovered_count,
            "total_recovered_amount": total_recovered_amount,
            "details": details
        }

recovery_service = RecoveryService()
