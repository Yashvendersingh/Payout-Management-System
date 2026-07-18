"""
Tests for Withdrawal Service.
Covers: Successful withdrawal, 24-hour cooldown, insufficient balance, user not found.
"""
import pytest
from datetime import datetime, timezone, timedelta
from services.advance_payout_service import advance_payout_service
from services.withdrawal_service import withdrawal_service
from repositories.user_repository import UserRepository
from utils.exceptions import (
    UserNotFoundError,
    WithdrawalCooldownError,
    InsufficientBalanceError,
)


class TestWithdrawal:

    def test_successful_withdrawal(self, db, sample_user, sample_sales):
        """User should be able to withdraw available balance."""
        advance_payout_service.process_advance_payouts(db)

        result = withdrawal_service.request_withdrawal(
            db, sample_user.user_id, 10.0
        )

        assert result["amount"] == 10.0
        assert result["status"] == "pending"

        user = UserRepository.get_by_id(db, sample_user.user_id)
        assert user.withdrawable_balance == 2.0  # 12 - 10

    def test_withdrawal_cooldown_24_hours(self, db, sample_user, sample_sales):
        """Should reject withdrawal within 24 hours of the last one."""
        advance_payout_service.process_advance_payouts(db)

        # First withdrawal succeeds
        withdrawal_service.request_withdrawal(db, sample_user.user_id, 1.0)

        # Second withdrawal within 24 hours should fail
        with pytest.raises(WithdrawalCooldownError):
            withdrawal_service.request_withdrawal(db, sample_user.user_id, 1.0)

    def test_withdrawal_after_24_hours(self, db, sample_user, sample_sales):
        """Should allow withdrawal after 24-hour cooldown expires."""
        advance_payout_service.process_advance_payouts(db)

        # First withdrawal
        withdrawal_service.request_withdrawal(db, sample_user.user_id, 1.0)

        # Manually set last_withdrawal_at to 25 hours ago
        user = UserRepository.get_by_id(db, sample_user.user_id)
        user.last_withdrawal_at = datetime.now(timezone.utc) - timedelta(hours=25)
        db.commit()

        # Second withdrawal should succeed
        result = withdrawal_service.request_withdrawal(db, sample_user.user_id, 1.0)
        assert result["amount"] == 1.0

    def test_insufficient_balance(self, db, sample_user, sample_sales):
        """Should reject withdrawal exceeding available balance."""
        advance_payout_service.process_advance_payouts(db)

        with pytest.raises(InsufficientBalanceError):
            withdrawal_service.request_withdrawal(
                db, sample_user.user_id, 100.0  # Only 12 available
            )

    def test_zero_balance_withdrawal(self, db, sample_user):
        """Should reject withdrawal when balance is zero."""
        with pytest.raises(InsufficientBalanceError):
            withdrawal_service.request_withdrawal(db, sample_user.user_id, 1.0)

    def test_user_not_found(self, db):
        """Should raise UserNotFoundError for invalid user ID."""
        with pytest.raises(UserNotFoundError):
            withdrawal_service.request_withdrawal(db, "nonexistent-id", 10.0)

    def test_withdrawal_updates_last_withdrawal_at(self, db, sample_user, sample_sales):
        """User's last_withdrawal_at should be updated after withdrawal."""
        advance_payout_service.process_advance_payouts(db)

        assert sample_user.last_withdrawal_at is None

        withdrawal_service.request_withdrawal(db, sample_user.user_id, 1.0)

        db.expire_all()
        user = UserRepository.get_by_id(db, sample_user.user_id)
        assert user.last_withdrawal_at is not None
