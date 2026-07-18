"""
Tests for Reconciliation Service.
Covers: Approved sales (final payout), rejected sales (negative adjustment),
        and the full assignment example scenario.
"""
import pytest
from services.advance_payout_service import advance_payout_service
from services.reconciliation_service import reconciliation_service
from repositories.user_repository import UserRepository
from utils.enums import SaleStatus
from utils.exceptions import SaleNotFoundError, InvalidSaleStatusError, PayoutException


class TestReconciliation:

    def test_approved_sale_final_payout(self, db, sample_user, sample_sales):
        """Approved sale: final payout = earning - advance_paid."""
        advance_payout_service.process_advance_payouts(db)

        result = reconciliation_service.reconcile_sale(
            db, sample_sales[0].sale_id, SaleStatus.APPROVED.value
        )

        assert result["final_payout"] == 36.0  # 40 - 4
        assert result["status"] == "approved"

    def test_rejected_sale_negative_adjustment(self, db, sample_user, sample_sales):
        """Rejected sale: adjustment = -advance_paid."""
        advance_payout_service.process_advance_payouts(db)

        result = reconciliation_service.reconcile_sale(
            db, sample_sales[0].sale_id, SaleStatus.REJECTED.value
        )

        assert result["adjustment"] == -4.0
        assert result["status"] == "rejected"

    def test_full_assignment_example(self, db, sample_user, sample_sales):
        """
        Full example from the assignment:
        3 sales × ₹40, advance = ₹12 (₹4 each)
        After reconciliation: 1 rejected, 2 approved
        Final payout = -4 + 36 + 36 = ₹68
        Total wallet = 12 (advance) - 4 (rejected) + 36 + 36 = ₹80
        """
        # Step 1: Process advance payouts
        advance_payout_service.process_advance_payouts(db)

        user = UserRepository.get_by_id(db, sample_user.user_id)
        assert user.wallet_balance == 12.0
        assert user.withdrawable_balance == 12.0

        # Step 2: Reject sale 1
        reconciliation_service.reconcile_sale(
            db, sample_sales[0].sale_id, SaleStatus.REJECTED.value
        )

        # Step 3: Approve sale 2
        reconciliation_service.reconcile_sale(
            db, sample_sales[1].sale_id, SaleStatus.APPROVED.value
        )

        # Step 4: Approve sale 3
        reconciliation_service.reconcile_sale(
            db, sample_sales[2].sale_id, SaleStatus.APPROVED.value
        )

        # Verify final balance
        db.expire_all()
        user = UserRepository.get_by_id(db, sample_user.user_id)
        # 12 (advance) + (-4 rejected) + 36 (approved) + 36 (approved) = 80
        assert user.wallet_balance == 80.0
        assert user.withdrawable_balance == 80.0

    def test_reconcile_already_reconciled_sale(self, db, sample_user, sample_sales):
        """Should raise error if sale is already reconciled."""
        advance_payout_service.process_advance_payouts(db)

        reconciliation_service.reconcile_sale(
            db, sample_sales[0].sale_id, SaleStatus.APPROVED.value
        )

        with pytest.raises(PayoutException, match="Invalid sale status"):
            reconciliation_service.reconcile_sale(
                db, sample_sales[0].sale_id, SaleStatus.APPROVED.value
            )

    def test_reconcile_nonexistent_sale(self, db):
        """Should raise SaleNotFoundError for invalid sale ID."""
        with pytest.raises(SaleNotFoundError):
            reconciliation_service.reconcile_sale(
                db, "nonexistent-id", SaleStatus.APPROVED.value
            )

    def test_sale_marked_reconciled_after_processing(self, db, sample_user, sample_sales):
        """Sale should have reconciled=True after reconciliation."""
        advance_payout_service.process_advance_payouts(db)

        reconciliation_service.reconcile_sale(
            db, sample_sales[0].sale_id, SaleStatus.APPROVED.value
        )

        db.expire_all()
        db.refresh(sample_sales[0])
        assert sample_sales[0].reconciled is True
        assert sample_sales[0].status == SaleStatus.APPROVED.value
