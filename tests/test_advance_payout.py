"""
Tests for Advance Payout Service.
Covers: 10% advance calculation, idempotency, and user balance updates.
"""
from services.advance_payout_service import advance_payout_service
from repositories.user_repository import UserRepository


class TestAdvancePayout:

    def test_advance_payout_calculates_10_percent(self, db, sample_user, sample_sales):
        """Advance payout should be 10% of each sale's earning."""
        result = advance_payout_service.process_advance_payouts(db)

        assert result["total_sales_processed"] == 3
        assert result["total_advance_paid"] == 12.0  # 10% of (40+40+40)
        assert len(result["details"]) == 3

        for detail in result["details"]:
            assert detail["advance_paid"] == 4.0  # 10% of 40

    def test_advance_payout_updates_user_balance(self, db, sample_user, sample_sales):
        """User's wallet and withdrawable balance should increase by total advance."""
        advance_payout_service.process_advance_payouts(db)

        user = UserRepository.get_by_id(db, sample_user.user_id)
        assert user.wallet_balance == 12.0
        assert user.withdrawable_balance == 12.0

    def test_advance_payout_marks_sales_as_transferred(self, db, sample_user, sample_sales):
        """Sales should be marked as advance_transferred after processing."""
        advance_payout_service.process_advance_payouts(db)

        db.expire_all()
        for sale in sample_sales:
            db.refresh(sale)
            assert sale.advance_transferred is True
            assert sale.advance_paid == 4.0

    def test_advance_payout_idempotency(self, db, sample_user, sample_sales):
        """Running advance payout twice should NOT duplicate payments."""
        result1 = advance_payout_service.process_advance_payouts(db)
        assert result1["total_sales_processed"] == 3

        result2 = advance_payout_service.process_advance_payouts(db)
        assert result2["total_sales_processed"] == 0
        assert result2["total_advance_paid"] == 0.0

        # Balance should still be 12, not 24
        user = UserRepository.get_by_id(db, sample_user.user_id)
        assert user.wallet_balance == 12.0
        assert user.withdrawable_balance == 12.0

    def test_advance_payout_no_pending_sales(self, db, sample_user):
        """Should handle case where no pending sales exist."""
        result = advance_payout_service.process_advance_payouts(db)
        assert result["total_sales_processed"] == 0
        assert result["total_advance_paid"] == 0.0

    def test_advance_payout_for_specific_user(self, db, sample_user, sample_sales):
        """Should process advance payouts only for the specified user."""
        result = advance_payout_service.process_advance_payouts_for_user(
            db, sample_user.user_id
        )
        assert result["total_sales_processed"] == 3
        assert result["total_advance_paid"] == 12.0
