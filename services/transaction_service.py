from __future__ import annotations

import logging
from typing import NamedTuple
from decimal import Decimal, ROUND_HALF_UP

from models import Transaction, Category, TransactionType
from storage.repository import TransactionRepository

logger = logging.getLogger(__name__)

class MonthlySummary(NamedTuple):
    year:          int
    month:         int
    total_income:  float
    total_expense: float
    net:           float
    count:         int


class CategoryBreakdown(NamedTuple):
    category:   Category
    total:      float
    count:      int
    percentage: float


class TransactionService:
    def __init__(self, repo:TransactionRepository):
        self._repo = repo

    def add_transaction(self, 
        amount:           Decimal,
        category:         Category,
        transaction_type: TransactionType,
        description:      str,
        tags:             list[str] | None = None,
        note:             str | None       = None,) -> Transaction:

        if amount <= 0:
            raise ValueError(f"Amount must be postive, got {amount}")

        if not description.strip():
            raise ValueError("Description can not be empty")
        
        transaction = Transaction(
            amount           = Decimal(str(amount)).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP),
            category         = category,
            transaction_type = transaction_type,
            description      = description.strip(),                             
            tags             = tags or [],
            note             = note,

        )
        saved = self._repo.save(transaction)
        logger.info("Added transaction %s: %s %s", saved.id, saved.category.value, saved.amount)
        return saved

    def delete_transaction(self, transaction_id:str) -> bool:
        """delete record by id, True if deleted, False it not"""
        deleted = self._repo.delete(transaction_id)
        if not deleted:
            logger.warning("Transaction %s not found for deletion", transaction_id)

        logger.info("%s Succefully Deleted", transaction_id)
        return deleted

    def get_all(self) -> list[Transaction]:
        return self._repo.find_all()

    def get_by_category(self, category:Category) -> list[Transaction]:
        return self._repo.find_by_category(category.value)

    def get_by_month(self, year:int, month:int) -> list[Transaction]:
        return self._repo.find_by_month(year, month)

    def get_monthly_summary(self, year:int, month:int) -> MonthlySummary:
        transactions  = self._repo.find_by_month(year, month)

        total_income  = sum(record.amount for record in transactions if record.is_income())
        total_expense = sum(record.amount for record in transactions if record.is_expense())

        return MonthlySummary(
            year          = year,
            month         = month,
            total_income  = round(total_income, 2),
            total_expense = round(total_expense, 2),
            net           = round(total_income - total_expense, 2),
            count         = len(transactions),
        )

    def category_breakdown(self, year:int, month:int) -> list[CategoryBreakdown]:
        transactions  = self._repo.find_by_month(year, month)
        expenses_only = [t for t in transactions if t.is_expense()]
        grand_sum     = sum(expense.amount for expense in expenses_only)

        if grand_sum == 0:
            return []

        breakdown = []

        for category in Category:
            category_transactions = [t for t in expenses_only if t.category == category]
            if not category_transactions:
                continue
            total = sum(t.amount for t in category_transactions) or 1.0

            breakdown.append(CategoryBreakdown(
                category   = category,
                total      = round(total, 2),
                count      = len(category_transactions),
                percentage = round((total / grand_sum) * 100, 2 ),

            ))
        
        return sorted(breakdown, key=lambda b: b.total, reverse=True)

    
    def search(self, query:str) -> list[Transaction]:
        if not query:
            return []

        q = query.lower().strip()
        return [
            t for t in self._repo.find_all()
            if q in (t.description or "").strip()
            or q in (t.note or "").lower()
            or any(q in tag.lower() for tag in getattr(t,'tags', []))
        ]


    def get_largest_expense(self, year: int, month: int) -> Transaction | None:
        transactions  = self._repo.find_by_month(year, month)
        expenses_only = [t for t in transactions if t.is_expense()]

        return max(expenses_only, key=lambda p: p.amount, default=None)
        

  

        

            


