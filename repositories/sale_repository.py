from sqlalchemy.orm import Session
from models.sale import Sale
from typing import List, Optional
from utils.enums import SaleStatus

class SaleRepository:
    @staticmethod
    def create(db: Session, user_id: str, brand: str, earning: float) -> Sale:
        sale = Sale(user_id=user_id, brand=brand, earning=earning)
        db.add(sale)
        db.flush()
        db.refresh(sale)
        return sale

    @staticmethod
    def get_by_id(db: Session, sale_id: str) -> Optional[Sale]:
        return db.query(Sale).filter(Sale.sale_id == sale_id).first()

    @staticmethod
    def get_all(db: Session, user_id: Optional[str] = None) -> List[Sale]:
        query = db.query(Sale)
        if user_id:
            query = query.filter(Sale.user_id == user_id)
        return query.all()

    @staticmethod
    def get_pending_unadvanced(db: Session) -> List[Sale]:
        return db.query(Sale).filter(
            Sale.status == SaleStatus.PENDING.value,
            Sale.advance_transferred == False
        ).all()

    @staticmethod
    def get_pending_unadvanced_by_user(db: Session, user_id: str) -> List[Sale]:
        return db.query(Sale).filter(
            Sale.user_id == user_id,
            Sale.status == SaleStatus.PENDING.value,
            Sale.advance_transferred == False
        ).all()

    @staticmethod
    def mark_advance_transferred(db: Session, sale_id: str, advance_amount: float):
        sale = db.query(Sale).filter(Sale.sale_id == sale_id).first()
        if sale:
            sale.advance_transferred = True
            sale.advance_paid = advance_amount
            db.flush()

    @staticmethod
    def update_status(db: Session, sale_id: str, status: str, reconciled: bool = True):
        sale = db.query(Sale).filter(Sale.sale_id == sale_id).first()
        if sale:
            sale.status = status
            sale.reconciled = reconciled
            db.flush()
