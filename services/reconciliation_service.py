from sqlalchemy.orm import Session
from repositories.sale_repository import SaleRepository
from repositories.payout_repository import PayoutRepository
from repositories.user_repository import UserRepository
from utils.enums import SaleStatus, PayoutType, PayoutStatus
from utils.exceptions import SaleNotFoundError, InvalidSaleStatusError, PayoutException
from services.payout_calculator import PayoutCalculator

class ReconciliationService:
    def reconcile_sale(self, db: Session, sale_id: str, new_status: str) -> dict:
        sale = SaleRepository.get_by_id(db, sale_id)
        if not sale:
            raise SaleNotFoundError()
        
        if sale.status != SaleStatus.PENDING.value:
            raise InvalidSaleStatusError()
            
        if sale.reconciled:
            raise PayoutException("Sale is already reconciled")
            
        if new_status == SaleStatus.APPROVED.value:
            final_payout = PayoutCalculator.calculate_final_payout(sale.earning, sale.advance_paid)
            
            PayoutRepository.create(
                db,
                user_id=sale.user_id,
                sale_id=sale.sale_id,
                amount=final_payout,
                payout_type=PayoutType.FINAL.value,
                payout_status=PayoutStatus.COMPLETED.value
            )
            
            UserRepository.update_balance(db, sale.user_id, wallet_delta=final_payout, withdrawable_delta=final_payout)
            result = {"sale_id": sale.sale_id, "final_payout": final_payout, "status": new_status}
            
        elif new_status == SaleStatus.REJECTED.value:
            adjustment = PayoutCalculator.calculate_rejected_adjustment(sale.advance_paid)
            
            if adjustment != 0:
                PayoutRepository.create(
                    db,
                    user_id=sale.user_id,
                    sale_id=sale.sale_id,
                    amount=adjustment,
                    payout_type=PayoutType.ADJUSTMENT.value,
                    payout_status=PayoutStatus.COMPLETED.value
                )
                UserRepository.update_balance(db, sale.user_id, wallet_delta=adjustment, withdrawable_delta=adjustment)
            
            result = {"sale_id": sale.sale_id, "adjustment": adjustment, "status": new_status}
        else:
            raise InvalidSaleStatusError("New status must be approved or rejected")
            
        SaleRepository.update_status(db, sale.sale_id, new_status, reconciled=True)
        db.commit()
        return result

reconciliation_service = ReconciliationService()
