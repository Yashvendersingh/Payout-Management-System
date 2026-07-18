from pydantic import BaseModel, ConfigDict
from datetime import datetime

class PayoutResponse(BaseModel):
    payout_id: str
    user_id: str
    sale_id: str
    amount: float
    payout_type: str
    payout_status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
