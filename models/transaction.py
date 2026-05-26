from dataclasses import dataclass, field
from enum import Enum
from decimal import Decimal
from datetime import datetime
import uuid

class Category(Enum):
    FOOD = "food"
    SALARY = "salary"
    GIFT = "gift"
    ENTERTAINMENT = "entertainment"
    FUEL = "fuel"
    ELECTRICITY = "electricity"
    EDUCATION = "education"
    DATA = "data"
    CABLES = "cables"
    SAVINGS = "savings"
    HEALTH = "health"
    TRANSPORT = "transport"
    OTHERS = "others"

class TransactionType(Enum):
    INCOME = "income"
    EXPENSE = "expense"

@dataclass
class Transaction:
    amount : Decimal
    category : Category
    transaction_type : TransactionType
    description: str
    date : datetime = field(default_factory = datetime.now)
    id : str  = field(default_factory = lambda : str(uuid.uuid4()))
    tags : list[str] = field(default_factory = list)
    note : str = ""

    def is_expense(self) -> bool :
        return self.transaction_type == TransactionType.EXPENSE

    def is_income(self) -> bool :
        return self.transaction_type == TransactionType.INCOME 

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "amount": str(self.amount),
            "category": self.category.value,
            "transaction_type": self.transaction_type.value,
            "description" : self.description,
            "date" : self.date.isoformat(),
            "tags" : self.tags,
            "note" : self.note

        }
        
    @classmethod
    def from_dict(cls, data) -> "Transaction":
        return cls(

            id = data["id"],
            amount = Decimal(data["amount"]),
            category = Category(data["category"]),
            transaction_type = TransactionType(data["transaction_type"]),
            description = data["description"],
            date = datetime.fromisoformat(data["date"]),
            tags = data.get("tags", []),
            note = data["note"]

        )

