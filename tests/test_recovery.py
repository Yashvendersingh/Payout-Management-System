"""
Tests for Recovery Service.
Covers: Failed payout recovery, cancelled payout recovery,
        balance restoration, and idempotency.
"""
from services.advance_payout_service import advance_payout_service
from services.withdrawal_service import withdrawal_service
from services.recovery_service import recovery_service
from repositories.user_repository import UserRepository
from repositories.withdrawal_repository import WithdrawalRepository
from utils.enums import WithdrawalStatus


class TestRecovery:

    def test_recover_failed_withdrawal(self, db, sample_user, sample_sales):
        """Failed withdrawal should be recovered and balance restored."""
        advance_payout_service.process_advance_payouts(db)

        # Make a withdrawal
        result = withdrawal_service.request_withdrawal(
            db, sample_user.user_id, 10.0
        )

        user = UserRepository.get_by_id(db, sample_user.user_id)
        assert user.withdrawable_balance == 2.0  # 12 - 10

        # Mark withdrawal as failed
        WithdrawalRepository.update_status(
            db, result["withdrawal_id"], WithdrawalStatus.FAILED.value
        )
        db.commit()

        # Run recovery
        recovery_result = recovery_service.recover_failed_payouts(db)

        assert recovery_result["recovered_count"] == 1
        assert recovery_result["total_recovered_amount"] == 10.0

        # Balance should be restored
        db.expire_all()
        user = UserRepository.get_by_id(db, sample_user.user_id)
        assert user.withdrawable_balance == 12.0  # 2 + 10

    def test_recover_cancelled_withdrawal(self, db, sample_user, sample_sales):
        """Cancelled withdrawal should also be recovered."""
        advance_payout_service.process_advance_payouts(db)

        result = withdrawal_service.request_withdrawal(
            db, sample_user.user_id, 5.0
        )

        WithdrawalRepository.update_status(
            db, result["withdrawal_id"], WithdrawalStatus.CANCELLED.value
        )
        db.commit()

        recovery_result = recovery_service.recover_failed_payouts(db)
        assert recovery_result["recovered_count"] == 1

        db.expire_all()
        user = UserRepository.get_by_id(db, sample_user.user_id)
        assert user.withdrawable_balance == 12.0  # 7 + 5

    def test_recover_rejected_withdrawal(self, db, sample_user, sample_sales):
        """Rejected withdrawal should also be recovered."""
        advance_payout_service.process_advance_payouts(db)

        result = withdrawal_service.request_withdrawal(
            db, sample_user.user_id, 8.0
        )

        WithdrawalRepository.update_status(
            db, result["withdrawal_id"], WithdrawalStatus.REJECTED.value
        )
        db.commit()

        recovery_result = recovery_service.recover_failed_payouts(db)
        assert recovery_result["recovered_count"] == 1

        db.expire_all()
        user = UserRepository.get_by_id(db, sample_user.user_id)
        assert user.withdrawable_balance == 12.0  # 4 + 8

    def test_no_failed_withdrawals_to_recover(self, db, sample_user):
        """Should handle case where no failed withdrawals exist."""
        result = recovery_service.recover_failed_payouts(db)
        assert result["recovered_count"] == 0
        assert result["total_recovered_amount"] == 0.0

    def test_recovered_withdrawal_not_recovered_again(self, db, sample_user, sample_sales):
        """Already recovered withdrawals should not be recovered again."""
        advance_payout_service.process_advance_payouts(db)

        result = withdrawal_service.request_withdrawal(
            db, sample_user.user_id, 5.0
        )

        WithdrawalRepository.update_status(
            db, result["withdrawal_id"], WithdrawalStatus.FAILED.value
        )
        db.commit()

        # First recovery
        recovery_result1 = recovery_service.recover_failed_payouts(db)
        assert recovery_result1["recovered_count"] == 1

        # Second recovery — should find nothing
        recovery_result2 = recovery_service.recover_failed_payouts(db)
        assert recovery_result2["recovered_count"] == 0

        # Balance should not be double-credited
        db.expire_all()
        user = UserRepository.get_by_id(db, sample_user.user_id)
        assert user.withdrawable_balance == 12.0

    def test_recover_for_specific_user(self, db, sample_user, sample_sales):
        """Should recover failed payouts for a specific user only."""
        advance_payout_service.process_advance_payouts(db)

        result = withdrawal_service.request_withdrawal(
            db, sample_user.user_id, 3.0
        )

        WithdrawalRepository.update_status(
            db, result["withdrawal_id"], WithdrawalStatus.FAILED.value
        )
        db.commit()

        recovery_result = recovery_service.recover_failed_payouts_for_user(
            db, sample_user.user_id
        )
        assert recovery_result["recovered_count"] == 1
        assert recovery_result["total_recovered_amount"] == 3.0
