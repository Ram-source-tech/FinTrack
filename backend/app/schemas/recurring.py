from datetime import date
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field


class RecurringInput(BaseModel):
    account_id: int = Field(gt=0)
    category_id: int = Field(gt=0)
    payment_method_id: int | None = Field(default=None, gt=0)
    transaction_type: Literal["income", "expense"]
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    description: str = Field(min_length=2, max_length=500)
    frequency: Literal["weekly", "monthly", "yearly"]
    start_date: date
    next_due_date: date
    end_date: date | None = None
