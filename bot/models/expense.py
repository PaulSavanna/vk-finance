from dataclasses import dataclass
from datetime import date


@dataclass
class Category:
    id: int | None = None
    user_id: int = 0
    name: str = ""
    emoji: str = "📦"
    budget: float = 0


@dataclass
class Expense:
    id: int | None = None
    user_id: int = 0
    category_id: int = 0
    amount: float = 0
    description: str = ""
    expense_date: date | None = None
