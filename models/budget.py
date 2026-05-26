from dataclasses import dataclass, field
from .transaction import Category
from decimal import Decimal
from uuid import uuid4

@dataclass
class Budget:
    category : Category
    monthly_limit : Decimal
    id : str = field(default_factory = lambda: str(uuid4()))


    def is_exceeded(self, spent) -> bool:
        return spent > self.monthly_limit

    def is_remaining(self,spent) -> float:
        return self.monthly_limit - spent

    def utilisation_pct(self, spent):
        if spent != 0:
            return (spent / self.monthly_limit) * 100
        return 0.0

    def to_dict(self) -> dict:
        return{

            "id" : self. id,
            "category" : self.category.value,
            "monthly_limit" : self.monthly_limit,

        }
    @classmethod
    def from_dict(cls, data: dict) -> "Budget" :
        return cls(
            id = data["id"],
            category = Category(data["category"]),
            monthly_limit = data["monthly_limit"]
        )
        

