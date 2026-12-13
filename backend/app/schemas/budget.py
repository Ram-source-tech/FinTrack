from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field


class BudgetInput(BaseModel):
    category_id: int | None = Field(default=None, gt=0)
    period_start: date
    period_end: date
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    alert_threshold: Decimal = Field(default=Decimal("80.00"), gt=0, le=100)
    notes: str | None = Field(default=None, max_length=255)


class GoalInput(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    target_amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    saved_amount: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=12, decimal_places=2)
    target_date: date | None = None
    status: str = Field(default="active", pattern="^(active|completed|paused|cancelled)$")
    notes: str | None = Field(default=None, max_length=500)
