from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserRegister(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    kind: str = "expense"


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    kind: str


class TransactionCreate(BaseModel):
    amount: float = Field(gt=0)
    category_id: int | None = None
    note: str = Field(default="", max_length=500)


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    amount: float
    note: str
    created_at: datetime
    category: CategoryOut | None = None


class MonthlyOut(BaseModel):
    month: str
    amount: float


class SummaryOut(BaseModel):
    total_expenses: float
    total_income: float
    balance: float
    by_category: dict[str, float]
    monthly: list[MonthlyOut]