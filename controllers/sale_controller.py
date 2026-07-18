from sqlalchemy.orm import Session
from schemas.sale_schema import CreateSaleRequest
from repositories.sale_repository import SaleRepository
from repositories.user_repository import UserRepository
from services.reconciliation_service import reconciliation_service
from utils.exceptions import UserNotFoundError
from utils.enums import SaleStatus

class SaleController:
    @staticmethod
    def create_sale(db: Session, request: CreateSaleRequest) -> dict:
        user = UserRepository.get_by_id(db, request.user_id)
        if not user:
            raise UserNotFoundError()
        
        sale = SaleRepository.create(db, request.user_id, request.brand, request.earning)
        db.commit()
        return {
            "sale_id": sale.sale_id,
            "user_id": sale.user_id,
            "brand": sale.brand,
            "earning": sale.earning,
            "status": sale.status
        }
        
    @staticmethod
    def get_sales(db: Session, user_id: str = None) -> list:
        return SaleRepository.get_all(db, user_id)

    @staticmethod
    def approve_sale(db: Session, sale_id: str) -> dict:
        return reconciliation_service.reconcile_sale(db, sale_id, SaleStatus.APPROVED.value)
        
    @staticmethod
    def reject_sale(db: Session, sale_id: str) -> dict:
        return reconciliation_service.reconcile_sale(db, sale_id, SaleStatus.REJECTED.value)

sale_controller = SaleController()
