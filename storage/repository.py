from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import TypeVar, Generic, Protocol, runtime_checkable

from config import TRANSACTION_FILE, BUDGET_FILE
from models import Transaction, Budget, Category

logger = logging.getLogger(__name__)

T = TypeVar("T")

@runtime_checkable
class Serializable(Protocol[T]):
    def to_dict(self) -> dict: ...

    @classmethod
    def from_dict(cls, data:dict) -> T: ...


class JsonRepository(Generic[T]):
    def __init__(self, file_path:Path, model_class:type[T])-> None :
        self._file_path = file_path
        self._model_class = model_class

    def _read_all(self) -> list[dict]:
        if not self._file_path.exists():
            return []
        
        try:
            with self._file_path.open("r", encoding="utf-8") as f:
                return json.load(f)
            
        except (json.JSONDecodeError, OSError) as exc:
            logger.error("Failed to read %s: %s", self._file_path, exc)
            return []

    
    def _write_all(self, records:list[dict]) -> None:
        try:
            with self._file_path.open("w", encoding="utf-8") as f:
                json.dump(records, f, indent=2, ensure_ascii=False)
        except OSError as exc:
            logger.error("Failed to write to %s: %s", self._file_path, exc)
            raise
    

    def find_all(self) -> list[T]:
        return [
            self._model_class.from_dict(record)
            for record in self._read_all()
        ]

    def find_by_id(self, record_id) -> T | None:
        return next(
            (record for record in self.find_all() if record.id == record_id),
        None
        )

    def save(self, entity:T) -> T:
        records = self._read_all()
        existing = next(
            (i for i, r in enumerate(records) if r["id"] == entity.id),
            None
        )
        if existing is not None:
            records[existing] = entity.to_dict()
        else:
            records.append(entity.to_dict())
        self._write_all(records)
        return entity 

    def delete(self, record_id:str) -> bool:
        records = self.find_all()
        filtered = [r for r in records if r.id != record_id]
        
        if len(filtered) == len(records):
            return False

        filtered_dicts = [record.to_dict() for record in filtered]
        self._write_all(filtered_dicts)
        return True

    def count(self) -> int:
       return len(self._read_all())


class TransactionRepository(JsonRepository[Transaction]):
    def __init__(self):
        super().__init__(TRANSACTION_FILE, Transaction)

    def find_by_category(self, category:str) -> list[Transaction]:
        return [
            t for t in self.find_all() 
            if t.category.value == category
        ]

    def find_by_month(self, year:int, month:int) -> list[Transaction]:
        return [
            t for t in self.find_all() 
            if t.date.year == year and t.date.month == month
        ]

    def find_above_amount(self, amount:float) -> list[Transaction]:
        return [
            t for t in self.find_all() 
            if t.amount > amount
        ]
        
    def get_totals(self) -> tuple[float,float]:
        total_income  = sum(t.amount for t in self.find_all() if t.is_income())
        total_expense = sum(t.amount for t in self.find_all() if t.is_expense())

        return(total_income, total_expense)



class BudgetRepository(JsonRepository[Budget]):
    def __init__(self):
        super().__init__(BUDGET_FILE, Budget)
    
    def find_by_category(self, category:Category) -> Budget | None:
        return next(

            (b for b in self.find_all()
            if b.category == category),
            None
        )
        



    
            


        
        
    

    





