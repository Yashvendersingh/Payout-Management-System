from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class CreateSaleRequest(BaseModel):
    user_id: str
    brand: str
    earning: float = Field(gt=0)

class SaleResponse(BaseModel):
    sale_id: str
    user_id: str
    brand: str
    earning: float
    status: str
    advance_paid: float
    advance_transferred: bool
    reconciled: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
