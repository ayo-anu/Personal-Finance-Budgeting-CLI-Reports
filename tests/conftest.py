from __future__ import annotations

import pytest
from pathlib import Path
from unittest.mock import MagicMock

from models import Budget, Transaction, TransactionType, Category
from services.budget_service import BudgetService
from services.transaction_service import TransactionService
from storage.repository import TransactionRepository, BudgetRepository


def make_transaction(
    amount: float = 5000.0,
    category: category = Category.FOOD,
    transaction_type: transaction_type = TransactionType.EXPENSE,
    description: str = "Testing Transaction",
    **kwargs,
    ) -> Transaction:
    return Transaction(
        amount= amount,
        category= category,
        transaction_type= transaction_type,
        description= description,
        **kwargs,
    )

def make_budget(
    category: category = Category.FOOD,
    monthly_limit: float = 30000.0
    ) -> Budget:
    return Budget(
        category = category,
        monthly_limit = monthly_limit
    )



@pytest.fixture
def mock_transaction_repo():
    return MagicMock(spec=TransactionRepository)

@pytest.fixture
def mock_budget_repo():
    return MagicMock(spec=BudgetRepository)

@pytest.fixture
def transaction_service(mock_transaction_repo) ->TransactionService:
    return TransactionService(repo=mock_transaction_repo)

@pytest.fixture
def budget_service(mock_transaction_service, mock_budget_repo) -> BudgetService:
    return BudgetService(transaction_service=transaction_service, budget_repo=budget_repo)

@pytest.fixture
def sample_transactions() -> list[Transaction]:
    return [
        make_transaction(amount=5000,  category=Category.FOOD,      transaction_type=TransactionType.EXPENSE),
        make_transaction(amount=3000,  category=Category.TRANSPORT,  transaction_type=TransactionType.EXPENSE),
        make_transaction(amount=150000, category=Category.DATA,    transaction_type=TransactionType.INCOME),
        make_transaction(amount=10000, category=Category.HEALTH,     transaction_type=TransactionType.EXPENSE),
    ]



