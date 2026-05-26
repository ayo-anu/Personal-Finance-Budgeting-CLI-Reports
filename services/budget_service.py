from __future__ import annotations

import logging
from datetime import datetime
from typing import NamedTuple


from models import Budget, Category
from storage.repository import BudgetRepository
from services.transaction_service import TransactionService

logger = logging.getLogger(__name__)

class BudgetStatus(NamedTuple):
    budget:             Budget
    spent:              float
    remaining:          float
    utilisation_pct:    float
    is_exceeded:        bool
    is_warning:         bool


class BudgetService:

    WARNING_THRESHOLD: float = 80.0


    def __init__(self, transaction_service:TransactionService, budget_repo:BudgetRepository) -> None:

        self._transaction_service = transaction_service
        self._budget_repo         = budget_repo

    def set_budget(self, monthly_limit:float, category:Category) -> Budget:
        if monthly_limit <= 0:
            raise ValueError(f"Monthly limit must be positive, got {monthly_limit}")
            
        existing = self._budget_repo.find_by_category(category)
        if existing:
            existing.monthly_limit = monthly_limit
            saved = self._budget_repo.save(existing)
            logger.info("Updated budget for %s to %.2f", category.value, monthly_limit)
            return saved

        budget = Budget(category = category, monthly_limit = monthly_limit)
        saved = self._budget_repo.save(budget)
        logger.info("Created budget for %s: %.2f", category.value, monthly_limit)
        return saved

    def delete(self, category:Category) -> bool:
        existing = self._budget_repo.find_by_category(category)
        if not existing:
            return False
        return self._budget_repo.delete(existing.id)
     
    def get_budget_status(self, category:Category, year:int, month:int) -> Budget|None:
        budget = self._budget_repo.find_by_category(category)
        if not budget:
            return None
            
        spent = self._get_category_spent(category, year, month)

        return BudgetStatus(
            budget = budget,
            spent = round(spent, 2),
            remaining = round(budget.is_remaining(spent)),
            utilisation_pct = round(budget.utilisation_pct(spent),2),
            is_exceeded = budget.is_exceeded(spent),
            is_warning = budget.utilisation_pct(spent) >= self.WARNING_THRESHOLD,

        )

    def get_all_statuses(self, year:int, month:int) -> list[BudgetStatus]:
        budgets = self._budget_repo.find_all()

        return[
            status for budget in budgets
            if (status := self.get_budget_status(budget.category, year, month)) is not None
        ]

    def get_exceeded_budgets(self, year:int, month:int) -> list[BudgetStatus]:
        statuses = self.get_all_statuses(year, month)

        return[
            status for status in statuses
            if status.is_exceeded
        ]

    def get_warning_budgets(self, year:int, month:int) -> list[BudgetStatus]:
        return[
            status for status in self.get_all_statuses(year, month)
            if status.is_warning and not status.is_exceeded
        ]

    

    def _get_category_spent(self, category:Category, year:int, month:int) -> float:
        transactions = self._transaction_service.get_by_month(year, month)
        return sum(t.amount for t in transactions if t.is_expense() and t.category == category)

    def get_total_budgeted(self) -> float:
        return sum(
            budget.monthly_limit for budget in self._budget_repo.find_all()  
        )

    def all_healthy_budgets(self, year: int, month: int) -> bool:
        return all(not status.is_exceeded 
            for status in self.get_all_statuses(year, month)
        )


        
    





