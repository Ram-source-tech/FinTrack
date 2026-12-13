from pydantic import BaseModel, Field


class CategoryInput(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    category_type: str = Field(pattern="^(income|expense)$")
    icon: str = Field(default="circle-dollar-sign", max_length=50)
    color: str = Field(default="#64748b", pattern="^#[0-9A-Fa-f]{6}$")
