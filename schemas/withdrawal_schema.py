from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class CreateWithdrawalRequest(BaseModel):
    user_id: str
    amount: float = Field(gt=0)

class WithdrawalResponse(BaseModel):
    withdrawal_id: str
    user_id: str
    amount: float
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
