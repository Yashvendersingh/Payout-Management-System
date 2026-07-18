from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

class CreateUserRequest(BaseModel):
    name: str

class UserResponse(BaseModel):
    user_id: str
    name: str
    wallet_balance: float
    withdrawable_balance: float
    last_withdrawal_at: Optional[datetime]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
