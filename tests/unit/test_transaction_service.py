from __future__ import annotations

import pytest
from datetime import datetime
from unittest.mock import MagicMock, call
from decimal import Decimal, ROUND_HALF_UP

from models import Transaction, Category, TransactionType
from services.transaction_service import TransactionService, MonthlySummary
from tests.conftest import make_transaction

# --------------------------------------------------------------------------- #
# add_transaction
# --------------------------------------------------------------------------- #

class TestAddTransactionValidation:
    @pytest.mark.parametrize(
            "amount, description, expected_matches", [ 
            (-100,   "launch",    "Amount must be postive, got -100" ),
            (0,      "Lunch",     "Amount must be postive, got 0"),
            (-0.01,  "Lunch",     "Amount must be postive, got -0.01"),
            (5000,   "   ",       "Description can not be empty"),
            (5000,   "",          "Description can not be empty"),
    ]
        )

    def test_invalid_input_raises_value_error(
        self, transaction_service, amount, description, expected_matches):

        #Act + Assert
        with pytest.raises(ValueError, match=expected_matches):
            transaction_service.add_transaction(
                amount = amount,
                category = Category.FOOD,
                transaction_type = TransactionType.EXPENSE,
                description = description,
            )

    
    def test_valid_transaction_is_saved(self, transaction_service, mock_transaction_repo):
        mock_transaction_repo.save.return_value = make_transaction(amount=5000)

        result = transaction_service.add_transaction(
            amount=           5000,
            category=         Category.FOOD,
            transaction_type= TransactionType.EXPENSE,
            description=      "Lunch",
        )

        mock_transaction_repo.save.assert_called_once()
        assert result.amount == 5000

    
    def test_amount_is_rounded_up_to_two_decimal_places(self, transaction_service, mock_transaction_repo):

        expected_amount = Decimal(str(50.007)).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)

        #Arrange
        mock_transaction_repo.save.return_value = make_transaction(
            amount = expected_amount,
            category = Category.FOOD,
            transaction_type =TransactionType.EXPENSE,
            description = "amount is rounded",
        )

        #Act
        result = transaction_service.add_transaction(
            amount = 50.007,
            category = Category.FOOD,
            transaction_type =TransactionType.EXPENSE,
            description = "amount is rounded"
        )
        
        #Assert
        assert result.amount == Decimal("50.01")

    def test_amount_is_rounded_down_to_two_decimal_places(self, transaction_service, mock_transaction_repo):

        expected_amount = Decimal(str(50.004)).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)

        #Arrange
        mock_transaction_repo.save.return_value = make_transaction(
            amount = expected_amount,
            category = Category.FOOD,
            transaction_type =TransactionType.EXPENSE,
            description = "amount is rounded",
        )

        #Act
        result  = transaction_service.add_transaction(
            amount = 50.004,
            category = Category.FOOD,
            transaction_type =TransactionType.EXPENSE,
            description = "amount is rounded"
        )
        
        #Assert
        assert result.amount == Decimal("50.00")

    def test_amount_is_rounded_half_up_to_one_decimal_places(self, transaction_service, mock_transaction_repo):

        #Arrange
        mock_transaction_repo.save.return_value = make_transaction(
            amount = Decimal(str(50.05)).quantize(Decimal("0.1"),rounding=ROUND_HALF_UP),
            category = Category.FOOD,
            transaction_type =TransactionType.EXPENSE,
            description = "amount is rounded",
        )

        #Act
        result  = transaction_service.add_transaction(
            amount = 50.05,
            category = Category.FOOD,
            transaction_type =TransactionType.EXPENSE,
            description = "amount is rounded"
        )

        #Assert
        assert result.amount == Decimal("50.1")


# --------------------------------------------------------------------------- #
# get_monthly_summary
# --------------------------------------------------------------------------- #

class TestGetMonthlySummary:
    
    def test_monthly_summary_calculates_correctly(
        self, transaction_service, mock_transaction_repo, sample_transactions):

        mock_transaction_repo.find_by_month.return_value = sample_transactions
        
        summary = transaction_service.get_monthly_summary(2026,10)

        assert summary.total_income == 150000
        assert summary.total_expense == 18000
        assert summary.net == 132000
        assert summary.count == 4

    def test_empty_month_returns_zero_summary(
        self, transaction_service, mock_transaction_repo):

        mock_transaction_repo.find_by_month.return_value = []
        summary = transaction_service.get_monthly_summary(2026, 10)

        assert summary.total_income  == 0.0
        assert summary.total_expense == 0.0
        assert summary.net           == 0.0
        assert summary.count         == 0

    def test_summary_calls_repo_with_correct_args(
        self,transaction_service, mock_transaction_repo):

        mock_transaction_repo.find_by_month.return_value = []
        transaction_service.get_monthly_summary(2026, 10)
        mock_transaction_repo.find_by_month.assert_called_once_with(2026, 10)



# --------------------------------------------------------------------------- #
# search
# --------------------------------------------------------------------------- #

class TestSearch:
    def test_search_matches_description(self, transaction_service, mock_transaction_repo):

        t = make_transaction(description="chicken republic")
        mock_transaction_repo.find_all.return_value = [t]

        #Act
        results = transaction_service.search("chicken")

        #Assert
        assert len(results) == 1

    def test_search_is_case_insensitive(self, transaction_service, mock_transaction_repo):

        #Arrange
        t = make_transaction(description="chicken republic")
        mock_transaction_repo.find_all.return_value = [t]

        #Act
        results = transaction_service.search("CHICKen")

        #Assert
        assert len(results) == 1

    def test_search_returns_empty_on_no_match(self,transaction_service, mock_transaction_repo):
        #Arrange
        t = make_transaction(description="chicken republic")
        mock_transaction_repo.find_all.return_value = [t]

        #Act
        results = transaction_service.search("rice")

        #Assert
        assert results == []
        
    def test_search_matches_tags(self, transaction_service, mock_transaction_repo):
        #Arrange
        t = make_transaction(description="nigeria soup", tags=["chicken", "protein"])
        mock_transaction_repo.find_all.return_value = [t]
        
        #Act
        results = transaction_service.search("chicken")
        
        #Assert
        assert len(results) == 1


class TestSearchParametrized:

    @pytest.mark.parametrize("query, description, tags, note, expected_count", [
        ("rice", "rice at V.I restaurant", ["beans","meat"], "meat", 1),
        ("beans","food at V.I restaurant", [ "beans","meat"],"meat", 1),
        ("meat", "food at V.I restaurant", ["rice", "beans"],"meat", 1),
        ("FOOD", "food at V.I restaurant", ["rice", "beans","meat"], "meat", 1),
        ("macaroni", "food at V.I restaurant", ["rice", "beans","meat"],"meat", 0),
        ], ids=[

            "query found in description",
            "query found in tags",
            "query found in note",
            "query is case insensitive",
            "query not found",

        ])

    def test_search_various_inputs(
        self,
        transaction_service,
        mock_transaction_repo,
        query,
        description,
        tags,
        note,
        expected_count,
        ):

        #Arrange
        mock_transaction_repo.find_all.return_value = [
            make_transaction(
            description = description,
            tags=tags,
            note=note
        )
        ]
        
        #Act
        result = transaction_service.search(query)

        #Assert
        assert len(result) == expected_count



        




# ------------------------------------------------------------------------------------ #
# Delete
# ------------------------------------------------------------------------------------ #

class TestDeleteTransaction:

    def test_deleting_existing_transaction_returns_true(
        self, transaction_service, mock_transaction_repo
    ):
        # Arrange
        mock_transaction_repo.delete.return_value = True

        # Act
        result = transaction_service.delete_transaction("abc123")

        # Assert
        assert result is True

    def test_deleting_nonexistent_transaction_returns_false(
        self, transaction_service, mock_transaction_repo
    ):
        # Arrange
        mock_transaction_repo.delete.return_value = False

        # Act
        result = transaction_service.delete_transaction("abc123")

        # Assert
        assert result is False

    def test_repo_called_with_correct_id(
        self, transaction_service, mock_transaction_repo
    ):
        # Arrange
        mock_transaction_repo.delete.return_value = True

        # Act
        transaction_service.delete_transaction("abc123")

        # Assert
        mock_transaction_repo.delete.assert_called_once_with("abc123")

    def test_repo_called_even_when_deletion_fails(
        self, transaction_service, mock_transaction_repo
    ):
        # Arrange
        mock_transaction_repo.delete.return_value = False

        # Act
        result = transaction_service.delete_transaction("abc123")

        # Assert
        mock_transaction_repo.delete.assert_called_once_with("abc123")
        assert result is False






    


