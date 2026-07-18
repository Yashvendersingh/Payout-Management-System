from sqlalchemy.orm import Session
from repositories.user_repository import UserRepository
from utils.exceptions import UserNotFoundError

class WalletController:
    @staticmethod
    def get_wallet(db: Session, user_id: str) -> dict:
        user = UserRepository.get_by_id(db, user_id)
        if not user:
            raise UserNotFoundError()
        return {
            "user_id": user.user_id,
            "wallet_balance": user.wallet_balance,
            "withdrawable_balance": user.withdrawable_balance,
            "last_withdrawal_at": user.last_withdrawal_at
        }

wallet_controller = WalletController()
