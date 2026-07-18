class PayoutException(Exception):
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class InsufficientBalanceError(PayoutException):
    def __init__(self, message: str = "Insufficient balance"):
        super().__init__(message, status_code=400)

class DuplicatePayoutError(PayoutException):
    def __init__(self, message: str = "Duplicate payout"):
        super().__init__(message, status_code=400)

class WithdrawalCooldownError(PayoutException):
    def __init__(self, message: str = "Withdrawal on cooldown"):
        super().__init__(message, status_code=400)

class InvalidSaleStatusError(PayoutException):
    def __init__(self, message: str = "Invalid sale status"):
        super().__init__(message, status_code=400)

class SaleNotFoundError(PayoutException):
    def __init__(self, message: str = "Sale not found"):
        super().__init__(message, status_code=404)

class UserNotFoundError(PayoutException):
    def __init__(self, message: str = "User not found"):
        super().__init__(message, status_code=404)
