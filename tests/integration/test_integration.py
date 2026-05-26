from __future__ import annotations

import pytest
from pathlib import Path
from datetime import datetime

from models import Transaction, Budget, Category, TransactionType
from storage.repository import TransactionRepository, BudgetRepository
from services.transaction_service import TransactionService
from services.budget_service import BudgetService

# --------------------------------------------------------------------------- #
# Fixtures — real files in a temp directory
# --------------------------------------------------------------------------- #

@pytest.fixture
def tmp_transaction_repo(tmp_path:Path) -> TransactionRepository:
    repo = TransactionRepository.__new__(TransactionRepository)
    repo._file_path = tmp_path / "transactions.json"
    repo._model_class = Transaction
    return repo

@pytest.fixture
def tmp_budget_repo(tmp_path:Path) -> BudgetRepository:
    repo = BudgetRepository.__new__(BudgetRepository)
    repo._file_path = tmp_path / "budgets.json"
    repo._model_class = Budget
    return repo

@pytest.fixture
def integrated_services(tmp_transaction_repo, tmp_budget_repo) -> tuple[transaction_service, budget_service]:
    transaction_service= TransactionService(repo=tmp_transaction_repo)
    budget_service=      BudgetService(
        transaction_service=transaction_service, budget_repo=tmp_budget_repo)
    return transaction_service, budget_service


class TestTransactionIntegration:
    def test_add_and_retrieve_transaction(self, tmp_transaction_repo):

        #Act
        transaction_service = TransactionService(repo=tmp_transaction_repo)

        #Arrange
        saved = transaction_service.add_transaction(
            amount=             5000,
            category=           Category.FOOD,
            transaction_type=   TransactionType.EXPENSE,
            description=        "suya at V.I"
        )
        all_transactions = transaction_service.get_all()

        #Assert
        assert len(all_transactions)  == 1
        assert all_transactions[0].id == saved.id
        assert all_transactions[0].amount == 5000
        assert all_transactions[0].category == Category.FOOD


    def test_transaction_persists_across_service_instances(self, tmp_transaction_repo):
        #Arrange
        transaction_service= TransactionService(repo=tmp_transaction_repo)

        #Act
        saved = transaction_service.add_transaction(
            amount=             10000,
            category=           Category.TRANSPORT,
            transaction_type=   TransactionType.EXPENSE,
            description=        "Uber to V.I"
        )

        transaction_service_one = TransactionService(repo=tmp_transaction_repo)
        all_transactions= transaction_service_one.get_all()

        #Assert
        assert len(all_transactions) == 1
        assert all_transactions[0].id == saved.id
        assert all_transactions[0].description == "Uber to V.I"


    def test_delete_remove_transaction_permanently(self, tmp_transaction_repo):
        #Arrange
        transaction_service = TransactionService(repo=tmp_transaction_repo)

        #Act
        saved = transaction_service.add_transaction(
            amount=             2000,
            category=           Category.DATA,
            transaction_type=   TransactionType.EXPENSE,
            description=        "MTN 30gb Subscription"
        )

        deleted = transaction_service.delete_transaction(saved.id)

        #Assert
        assert deleted is True
        assert transaction_service.get_all() == []



class TestBudgetIntegration:
    def test_budget_status_reflect_real_spending(self, integrated_services):

        #Arrange
        transaction_service, budget_service = integrated_services
        
        #Act
        budget_service.set_budget(category=Category.FOOD, monthly_limit=30000)
        transaction_service.add_transaction(
            amount = 20000,
            category = Category.FOOD,
            transaction_type = TransactionType.EXPENSE,
            description = "Groceries"
        )

        now = datetime.now()
        budget_status = budget_service.get_budget_status(Category.FOOD, now.year, now.month)

        #Assert
        assert budget_status is not None
        assert budget_status.spent == 20000
        assert budget_status.remaining == 10000
        assert budget_status.is_exceeded is False
        
    def test_exceeded_budget_flagged_correctly(self, integrated_services):
        #Arrange
        transaction_service, budget_service = integrated_services
        
        #Act
        budget_service.set_budget(category=Category.FOOD, monthly_limit=10000)
        transaction_service.add_transaction(
            amount = 20000,
            category = Category.FOOD,
            transaction_type = TransactionType.EXPENSE,
            description = "Fruits"
        )

        now = datetime.now()
        budget_status = budget_service.get_budget_status(Category.FOOD, now.year, now.month)

        #Assert
        assert budget_status.is_exceeded is True

class TestSearchIntegration:
    def test_query_matches_description_in_transactions(self, integrated_services):

        #Arrange
        transaction_service, budget_service = integrated_services

        #Act
        transaction_one = transaction_service.add_transaction(
            amount=           1_000,
            category=         Category.FOOD,
            transaction_type= TransactionType.EXPENSE,
            description = "rice and beans"
        )
        transaction_two = transaction_service.add_transaction(
            amount=           2_000,
            category=         Category.FOOD,
            transaction_type= TransactionType.EXPENSE,
            description = "rice and soup"
        )
        transaction_three = transaction_service.add_transaction(
            amount=           5_000,
            category=         Category.FOOD,
            transaction_type= TransactionType.EXPENSE,
            description = "suya and beer"
        )

        results = transaction_service.search("rice")

        #Assert
        description = {t.description for t in results}

        assert "rice and beans" in description
        assert "rice and soup"in description
        assert "suya and beer" not in description








