from datetime import date
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class TransactionInput(BaseModel):
    account_id: int = Field(gt=0)
    category_id: int = Field(gt=0)
    payment_method_id: int | None = Field(default=None, gt=0)
    transaction_type: Literal["income", "expense"]
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    transaction_date: date
    description: str = Field(min_length=2, max_length=500)
    reference_code: str | None = Field(default=None, max_length=80)


class TransactionOut(BaseModel):
    id: int
    account_id: int
    category_id: int
    payment_method_id: int | None
    transaction_type: str
    amount: Decimal
    transaction_date: date
    description: str
    reference_code: str | None = None
    category_name: str
    account_name: str
    payment_method_name: str | None = None
    model_config = ConfigDict(from_attributes=True)
