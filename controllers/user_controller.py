from sqlalchemy.orm import Session
from schemas.user_schema import CreateUserRequest
from repositories.user_repository import UserRepository

class UserController:
    @staticmethod
    def create_user(db: Session, request: CreateUserRequest) -> dict:
        user = UserRepository.create(db, request.name)
        db.commit()
        return {
            "user_id": user.user_id,
            "name": user.name,
            "wallet_balance": user.wallet_balance,
            "withdrawable_balance": user.withdrawable_balance,
            "created_at": user.created_at
        }
        
    @staticmethod
    def get_users(db: Session) -> list:
        return UserRepository.get_all(db)

user_controller = UserController()
