from dataclasses import dataclass, field
from .transactions import Category
from decimal import Decimal

@dataclass
class Budget:
    category : Category
    monthly_limit : Decimal
    id : str = field(default_factory = lambda: str(__import__(uuid).uuid4()))


    def is_exceeded(self, spent) -> bool:
        return spent > self.monthly_limit

    def is_remaining(self,spent) -> bool:
        return self.monthly_limit - spent

    def utilisation_pct(self, spent):
        if spent != 0:
            return (spent / self.monthly_limit) * 100
        return 0.0

    def to_dict(self) -> dict:
        return{

            "id" : self. id,
            "category" : self.category,
            "monthly_limit" : self.monthly_limit,

        }

    def from_dict(cls, data: dict) -> "Budget" :
        return cls(
            id = data["id"],
            category = data["category"],
            monthly_limit = data["monthly_limit"]
        )
        

