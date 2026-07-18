from enum import Enum

class SaleStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class PayoutType(str, Enum):
    ADVANCE = "advance"
    FINAL = "final"
    ADJUSTMENT = "adjustment"

class PayoutStatus(str, Enum):
    COMPLETED = "completed"
    PENDING = "pending"
    FAILED = "failed"

class WithdrawalStatus(str, Enum):
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
    RECOVERED = "recovered"
