from sqlalchemy.orm import Session
from repositories.sale_repository import SaleRepository
from repositories.payout_repository import PayoutRepository
from repositories.user_repository import UserRepository
from utils.enums import PayoutType, PayoutStatus
from services.payout_calculator import PayoutCalculator

class AdvancePayoutService:
    def process_advance_payouts(self, db: Session) -> dict:
        sales = SaleRepository.get_pending_unadvanced(db)
        return self._process_sales(db, sales)

    def process_advance_payouts_for_user(self, db: Session, user_id: str) -> dict:
        sales = SaleRepository.get_pending_unadvanced_by_user(db, user_id)
        return self._process_sales(db, sales)

    def _process_sales(self, db: Session, sales) -> dict:
        total_sales_processed = 0
        total_advance_paid = 0.0
        details = []

        user_sales = {}
        for sale in sales:
            if sale.user_id not in user_sales:
                user_sales[sale.user_id] = []
            user_sales[sale.user_id].append(sale)

        for user_id, u_sales in user_sales.items():
            for sale in u_sales:
                advance = PayoutCalculator.calculate_advance(sale.earning)
                
                PayoutRepository.create(
                    db,
                    user_id=user_id,
                    sale_id=sale.sale_id,
                    amount=advance,
                    payout_type=PayoutType.ADVANCE.value,
                    payout_status=PayoutStatus.COMPLETED.value
                )

                SaleRepository.mark_advance_transferred(db, sale.sale_id, advance)
                UserRepository.update_balance(db, user_id, wallet_delta=advance, withdrawable_delta=advance)
                
                total_sales_processed += 1
                total_advance_paid += advance
                details.append({
                    "sale_id": sale.sale_id,
                    "advance_paid": advance
                })

        db.commit()

        return {
            "total_sales_processed": total_sales_processed,
            "total_advance_paid": round(total_advance_paid, 2),
            "details": details
        }

advance_payout_service = AdvancePayoutService()
